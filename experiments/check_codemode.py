"""Exercise case reporting and the real file queue without starting Blender.

python experiments/check_codemode.py [path/to/skill]
Fake bpy supplies identity metadata only; these checks do not qualify Blender APIs.
"""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import textwrap
import time
from types import SimpleNamespace
import unittest


SKILL = Path(sys.argv.pop(1)).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "skills/blender"
spec = importlib.util.spec_from_file_location("codemode_under_check", SKILL / "scripts/run.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class CaseReporting(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="blender-codemode-check-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "observed.blend"
        self.app = SimpleNamespace(
            context=SimpleNamespace(scene=SimpleNamespace(name="Observed Scene")),
            data=SimpleNamespace(filepath=str(self.source)),
            app=SimpleNamespace(version_string="fake identity; Blender not executed"))
        self.number = 0

    def call(self, arguments, app=None):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = runner.main(arguments, app=app)
        return code, json.loads(output.getvalue())

    def prepare(self, source):
        self.number += 1
        case = self.root / ("case-%d.py" % self.number)
        case.write_text(textwrap.dedent(source), encoding="utf-8")
        out = self.root / ("run-%d" % self.number)
        arguments = [str(case), "--out", str(out), "--expect-file", str(self.source)]
        return out, arguments

    def run_case(self, source, extra=()):
        out, arguments = self.prepare(source)
        code, result = self.call(arguments + list(extra), self.app)
        self.assertEqual(result, json.loads((out / "result.json").read_text(encoding="utf-8")))
        return code, result, out

    def test_readback_and_artifact_hash(self):
        code, result, out = self.run_case('''
            def run(bpy, scene, out, check):
                check("scene name", scene.name, "Observed Scene")
                path = out / "evidence.txt"
                path.write_bytes(b"measured evidence\\n")
                print("case output")
                return [path]
        ''')
        self.assertEqual((code, result["status"]), (0, "pass"))
        self.assertEqual(result["checks"], [dict(label="scene name", actual="Observed Scene",
                                               expected="Observed Scene", passed=True)])
        self.assertEqual(result["artifacts"], [dict(path=str(out / "evidence.txt"), bytes=18,
                                                  sha256=hashlib.sha256(b"measured evidence\n").hexdigest())])
        self.assertEqual((out / "case-output.log").read_text(), "case output\n")

    def test_identity_rejected_before_case_import(self):
        for extra in (["--expect-file", str(self.root / "other.blend")], ["--scene", "Other Scene"]):
            with self.subTest(extra=extra):
                marker = self.root / "case-imported"
                code, result, _ = self.run_case(f'''
                    from pathlib import Path
                    Path({str(marker)!r}).write_text("case imported")
                    def run(bpy, scene, out, check):
                        check("must not run", True, True)
                        return []
                ''', extra)
                self.assertEqual((code, result["status"]), (2, "blocked"))
                self.assertFalse(marker.exists())
                self.assertEqual(result["checks"], [])

    def test_failed_check_stops_and_cannot_be_caught_as_pass(self):
        for body in ('check("measured", 1, 2)', 'try:\n    check("measured", 1, 2)\nexcept AssertionError:\n    pass'):
            with self.subTest(body=body):
                source = "def run(bpy, scene, out, check):\n" + textwrap.indent(body, "    ") + "\n    return []\n"
                code, result, _ = self.run_case(source)
                self.assertEqual((code, result["status"]), (1, "fail"))
                self.assertFalse(result["checks"][0]["passed"])

    def test_no_checks_is_blocked(self):
        code, result, _ = self.run_case("def run(bpy, scene, out, check):\n    return []\n")
        self.assertEqual((code, result["status"]), (2, "blocked"))
        self.assertIn("no measured checks", result["reason"])

    def test_artifact_must_be_owned_and_not_runner_output(self):
        outside = self.root / "outside.txt"
        outside.write_text("existing data", encoding="utf-8")
        for artifact in (str(outside), "case-output.log", "result.json"):
            with self.subTest(artifact=artifact):
                code, result, _ = self.run_case(f'''
                    def run(bpy, scene, out, check):
                        check("scene", scene.name, "Observed Scene")
                        print("nonempty log")
                        return [{artifact!r}]
                ''')
                self.assertEqual((code, result["status"]), (2, "blocked"))
                self.assertEqual(result["artifacts"], [])
        self.assertEqual(outside.read_text(), "existing data")

    def test_existing_run_is_not_overwritten(self):
        out, arguments = self.prepare('''
            def run(bpy, scene, out, check):
                check("scene", scene.name, "Observed Scene")
                return []
        ''')
        self.assertEqual(self.call(arguments, self.app)[0], 0)
        before = {p.name: p.read_bytes() for p in out.iterdir()}
        code, result = self.call(arguments, self.app)
        self.assertEqual((code, result["status"]), (2, "blocked"))
        self.assertEqual(before, {p.name: p.read_bytes() for p in out.iterdir()})

    def queue_case(self):
        queue = self.root / "session"
        queue.mkdir()
        (queue / "session.json").write_text(json.dumps(dict(
            session="controlled-session", state="ready", heartbeat=time.time(), file=str(self.source))))
        out, arguments = self.prepare('''
            def run(bpy, scene, out, check):
                counter = out / "executions.txt"
                count = int(counter.read_text()) + 1 if counter.exists() else 1
                counter.write_text(str(count))
                check("single execution", count, 1)
                return [counter]
        ''')
        code, result = self.call(arguments + ["--session", str(queue), "--timeout", "0.001"])
        self.assertEqual((code, result["status"]), (3, "unknown"))
        dispatch = json.loads((out / "dispatch.json").read_text())
        self.assertEqual(result["request_id"], dispatch["request_id"])
        self.assertEqual(json.loads((out / "result.json").read_text())["status"], "queued")
        self.assertEqual(len(list(queue.glob("*.pending"))), 1)
        return out, queue, dispatch["request_id"]

    def consume(self, queue, request_id, status="ok"):
        pending = queue / (request_id + ".pending")
        running = pending.with_suffix(".running")
        pending.replace(running)
        request = json.loads(running.read_text())
        self.assertEqual(request["session"], "controlled-session")
        self.assertEqual(request["expected_file"], str(self.source))
        exec(compile(request["code"], "<controlled-consumer>", "exec"), {"bpy": self.app})
        (queue / (request_id + ".json")).write_text(json.dumps(dict(id=request_id, status=status)))
        running.unlink()

    def test_unknown_recovers_same_result_without_replay(self):
        out, queue, request_id = self.queue_case()
        self.assertEqual(self.call(["--result", "--out", str(out)])[0], 3)
        self.assertEqual(len(list(queue.glob("*.pending"))), 1)
        self.consume(queue, request_id)
        for _ in range(2):
            code, result = self.call(["--result", "--out", str(out)])
            self.assertEqual((code, result["status"], result["request_id"]), (0, "pass", request_id))
            self.assertEqual((out / "executions.txt").read_text(), "1")
            self.assertEqual(list(queue.glob("*.pending")), [])
        with self.assertRaisesRegex(RuntimeError, "never replay"):
            runner.execute_case(out, self.app)
        self.assertEqual((out / "executions.txt").read_text(), "1")

    def test_transport_error_is_not_hidden_by_case_pass(self):
        out, queue, request_id = self.queue_case()
        self.consume(queue, request_id, status="error")
        code, result = self.call(["--result", "--out", str(out)])
        self.assertEqual((code, result["status"], result["case_status"]), (2, "blocked", "pass"))
        self.assertEqual(result["transport"]["status"], "error")
        self.assertEqual(json.loads((out / "result.json").read_text())["status"], "pass")
        self.assertEqual((out / "executions.txt").read_text(), "1")


if __name__ == "__main__":
    unittest.main(verbosity=2)
