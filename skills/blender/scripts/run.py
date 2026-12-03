"""Run one trusted Blender case; report measured checks and artifact hashes.

Host Python: run.py CASE --session DIR --expect-file FILE --out NEW_DIR
Read only:   run.py --result --out DIR
Inside bpy: main([...], app=bpy), or Blender --python run.py -- CASE_ARGS.
"""
import argparse
import contextlib
from datetime import datetime, timezone
import hashlib
import io
import json
import math
import os
from pathlib import Path
import sys
import time
import traceback
import uuid


SCRIPTS = Path(__file__).resolve().parent
EXIT_CODES = {"pass": 0, "fail": 1, "blocked": 2, "unknown": 3}
RESERVED = {"result.json", "result.tmp", "dispatch.json", "dispatch.tmp", "case-output.log"}


def write_json(path, value):
    text = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)
    temp = path.with_suffix(".tmp")
    temp.write_text(text, encoding="utf-8")
    temp.replace(path)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(value, message):
    if not value:
        raise RuntimeError(message)


def normalized_file(path):
    return os.path.normcase(str(Path(path).resolve())) if path else ""


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def execute_case(out, app):
    """In Blender's main thread. Only the worker writes result.json after dispatch."""
    out = Path(out).resolve()
    path = out / "result.json"
    result = read_json(path)
    require(result["status"] == "queued", "case already started; inspect its result, never replay")
    started = time.monotonic()

    def save():
        write_json(path, result)

    def check(label, actual, expected):
        # Store detached JSON values, not mutable lists or bpy/RNA handles.
        entry = json.loads(json.dumps(dict(label=str(label), actual=actual, expected=expected,
                                          passed=bool(actual == expected)), allow_nan=False))
        result["checks"].append(entry)
        save()
        if not entry["passed"]:
            raise AssertionError(str(label))
        return True

    result.update(status="running", stage="bind")
    save()
    try:
        scene = app.context.scene
        require(normalized_file(app.data.filepath) == result["expected_file"],
                "active file differs from --expect-file; inspect before running")
        require(scene is not None, "no active scene")
        require(result["expected_scene"] is None or scene.name == result["expected_scene"],
                "active scene differs from --scene; inspect before running")
        result.update(version=app.app.version_string, file_before=app.data.filepath, scene=scene.name)
        case = Path(result["case"])
        source = case.read_bytes()
        require(hashlib.sha256(source).hexdigest() == result["case_sha256"],
                "case changed after dispatch; prepare a new run after inspection")
        result.update(stage="case")
        save()
        old_path = sys.path[:]
        try:
            sys.path[:0] = [str(SCRIPTS), str(case.parent)]
            with (out / "case-output.log").open("w", encoding="utf-8") as log:
                with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
                    namespace = {"__name__": "__blender_case__", "__file__": str(case)}
                    exec(compile(source, str(case), "exec"), namespace)
                    run = namespace.get("run")
                    require(callable(run), "case must define run(bpy, scene, out, check)")
                    artifacts = run(app, scene, out, check)
                    require(result["checks"], "case supplied no measured checks")
                    if not all(item["passed"] for item in result["checks"]):
                        raise AssertionError("case caught a failed check; failure is retained")
                    require(isinstance(artifacts, (list, tuple)), "return a list of artifact paths; [] is allowed")
                    result.update(stage="artifacts")
                    save()
                    for artifact in artifacts:
                        target = Path(artifact)
                        target = (target if target.is_absolute() else out / target).resolve(strict=True)
                        require(out in target.parents and target.is_file(), "artifact must be a file under out")
                        require(target not in {out / name for name in RESERVED}, "runner files are not artifacts")
                        size = target.stat().st_size
                        require(size > 0, "artifact is empty: " + str(target))
                        result["artifacts"].append(dict(path=str(target), bytes=size, sha256=sha256(target)))
        finally:
            sys.path[:] = old_path
        result.update(status="pass", stage="complete")
    except AssertionError as error:
        result.update(status="fail", reason=str(error), traceback=traceback.format_exc())
    except BaseException as error:
        # Includes SystemExit: a case must never close a persistent GUI via this wrapper.
        result.update(status="blocked", reason=str(error), traceback=traceback.format_exc())
    result.update(finished_utc=datetime.now(timezone.utc).isoformat(),
                  seconds=time.monotonic() - started, file_after=app.data.filepath)
    save()
    return result


def inspect_result(out):
    """Read a run and its original transport receipt; never submit or alter the run."""
    result = read_json(out / "result.json")
    dispatch_path = out / "dispatch.json"
    if dispatch_path.exists():
        dispatch = read_json(dispatch_path)
        receipt = Path(dispatch["session_dir"]) / (dispatch["request_id"] + ".json")
        transport = read_json(receipt) if receipt.exists() else dispatch.get("transport", {"status": "unknown"})
        result.update(request_id=dispatch["request_id"], session_dir=dispatch["session_dir"], transport=transport)
        if transport["status"] == "error":
            result.update(case_status=result["status"], status="blocked",
                          reason="session transport failed; inspect receipt and any partial scene changes")
        elif transport["status"] != "ok":
            result.update(case_status=result["status"], status="unknown",
                          reason="request may still be running; read this same run again, do not resubmit")
        elif result["status"] not in EXIT_CODES:
            result.update(case_status=result["status"], status="blocked",
                          reason="transport ended without a completed case result")
    elif result["status"] not in EXIT_CODES:
        result.update(case_status=result["status"], status="unknown",
                      reason="case has not completed; inspect the existing process and log before recovery")
    return result


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path, nargs="?")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--result", action="store_true", help="read an existing run without executing anything")
    parser.add_argument("--session", type=Path, help="existing session.py session on this same filesystem")
    parser.add_argument("--expect-file", help="observed absolute .blend path; empty string for unsaved factory scene")
    parser.add_argument("--scene", help="expected active scene name; does not switch scenes")
    parser.add_argument("--timeout", type=float, default=30, help="session wait, not cancellation (seconds)")
    args = parser.parse_args(argv)
    if args.result:
        if args.case or args.session or args.expect_file is not None or args.scene:
            parser.error("--result accepts only --out")
    elif args.case is None or args.expect_file is None:
        parser.error("execution requires CASE and --expect-file (use an empty string for unsaved)")
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be positive and finite")
    return args


def main(argv=None, *, app=None):
    args = arguments(argv)
    out = args.out.resolve()
    try:
        if args.result:
            result = inspect_result(out)
        else:
            require((app is not None) != (args.session is not None),
                    "use --session from host Python, or call inside Blender; this runner does not start Blender")
            case = args.case.resolve(strict=True)
            require(case.is_file(), "case is not a file")
            source_hash = sha256(case)
            out.mkdir(parents=True, exist_ok=False)
            result = dict(status="queued", stage="prepare", case=str(case), case_sha256=source_hash,
                          out=str(out), expected_file=normalized_file(args.expect_file), expected_scene=args.scene,
                          started_utc=datetime.now(timezone.utc).isoformat(),
                          route="session" if args.session else "in-process", checks=[], artifacts=[])
            write_json(out / "result.json", result)
            if app is not None:
                result = execute_case(out, app)
            else:
                # Reuse the existing queue. Pin the request ID before submitting so a lost
                # caller can recover by --result even if its wait never returns.
                request_id = uuid.uuid4().hex
                dispatch = dict(session_dir=str(args.session.resolve()), request_id=request_id)
                write_json(out / "dispatch.json", dispatch)
                wrapper = ("import runpy\n"
                           f"runpy.run_path({str(Path(__file__).resolve())!r})['execute_case']({str(out)!r}, bpy)\n")
                old_path = sys.path[:]
                try:
                    sys.path.insert(0, str(SCRIPTS))
                    import session
                    with contextlib.redirect_stdout(io.StringIO()):
                        transport = session.submit(args.session, wrapper, expected=args.expect_file,
                                                   timeout=args.timeout, request_id=request_id)
                except Exception as error:
                    transport = dict(status="error", reason=str(error), traceback=traceback.format_exc())
                finally:
                    sys.path[:] = old_path
                # Never overwrite the worker's result when a caller times out.
                dispatch["transport"] = transport
                write_json(out / "dispatch.json", dispatch)
                result = inspect_result(out)
    except Exception as error:
        result = dict(status="blocked", stage="prepare_or_read", reason=str(error), out=str(out))
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    return EXIT_CODES[result["status"]]


if __name__ == "__main__":
    if "--" in sys.argv:
        import bpy
        code = main(sys.argv[sys.argv.index("--") + 1:], app=bpy)
        if code:
            # Blender's --python-exit-code governs process exit; the JSON keeps the verdict.
            raise RuntimeError("Blender case did not pass; inspect result.json")
    else:
        sys.exit(main())
