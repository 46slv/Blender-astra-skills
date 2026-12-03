# Batch execution — Blender Code Mode

Use this reference to run a coherent Python operation and collect its measured result.
Use [code authoring](codemode.md) to choose the API and [modeling router](modeling_router.md)
to choose the representation. Research and script drafting require no Blender process.

## Contents

- [Case contract](#case-contract)
- [Choose the execution path](#choose-the-execution-path)
- [Read results and recover a wait](#read-results-and-recover-a-wait)
- [Evidence and limits](#evidence-and-limits)

## Case contract

```python
def run(bpy, scene, out, check):
    # Modify only the intended scene/owned data, then measure the result.
    check("scene identity", bpy.context.scene.name, scene.name)
    report = out / "measurement.txt"
    report.write_text("Replace this example with useful readback.", encoding="utf-8")
    return [report]
```

Keep substantive work in `run`. The runner checks the active file and optional scene
before executing any case top-level code. `bpy` is the actual Blender module, `scene`
is the bound active scene and `out` is an absolute `pathlib.Path` to a new directory.
The case runs on Blender's main thread. It is trusted Python, not a sandbox or a
transaction; failures may leave partial edits. Keep one writer for the scene.

`check(label, actual, expected)` performs equality, records detached JSON values and
stops at the first mismatch. Convert vectors/RNA values into plain numbers/lists.
For floating-point tolerance, record a rounded measurement or check a tolerance
predicate; select the precision from the model's units and purpose. Do not compare
only a setter's return value when the evaluated result is the thing being claimed.
A caught check failure still prevents `pass`. At least one check is required.

Return a list/tuple of artifact paths, or `[]` for a measured inspection with no files.
Relative artifact paths resolve under `out`. Artifacts must be nonempty files inside
that directory, including after symlink resolution. Runner result/dispatch/log files
are reserved. Each accepted artifact gets an absolute path, byte size and SHA-256.
The original case's path/hash are recorded, and changed source is rejected before
execution; imported dependencies are not frozen by that hash.

Keep the bound file loaded throughout a case. Load a different file in a separate
authorized operation and inspect it before a new case. Reuse the existing `gn.py`
for node sockets and version-sensitive modifier inputs. Keep source objects,
parameters and modifier controls. Save a separate candidate; do not overwrite an
input file for convenience. `save_as_mainfile(copy=True)` can save a candidate while
retaining the active source path, but does not pack external dependencies by itself.

The [GN box example](../examples/codemode_box.py) builds semantic dimensions, measures
evaluated mesh bounds, changes width, reacquires evaluated geometry and measures
again, then saves a copy. It preserves other scene content. It is a new unexecuted
Blender example, not a certified asset or a visual acceptance fixture.

## Choose the execution path

Use paths on the computer that actually runs Blender. A cloud Skill's local path
does not automatically exist on the user's PC. Place this bundle on that runtime
or use an established channel that can access it. Installation of this Skill alone
does not create a Blender connection. Follow project/host coordination rules for
live work, including existing host slots where that environment uses them.

### Existing session

First inspect the intended session/file as described in [runtime.md](runtime.md).
Use the bundled matching `session.py`; the runner reuses its single outstanding
request queue, with no second bridge or background service.

```sh
python /skill/scripts/run.py /task/case.py \
  --session /task/live --expect-file /task/source.blend \
  --scene Scene --out /task/runs/new-run
```

For an observed unsaved scene use `--expect-file=`. `--scene` optionally checks the
active scene name and never selects a different scene. The default wait is 30 seconds;
`--timeout 120` changes the wait only. It does not cancel or retry the case.
The case's stdout/stderr goes to `case-output.log`; host stdout contains the JSON result.

### Existing in-process bpy channel

An existing MCP/console can call the same runner once without another transport:

```python
import bpy, runpy
exit_code = runpy.run_path("/skill/scripts/run.py")["main"](
    ["/task/case.py", "--out", "/task/runs/new-run",
     "--expect-file", bpy.data.filepath, "--scene", bpy.context.scene.name], app=bpy)
```

Resolve the intended target before this call; using its current path alone is not
permission to edit an arbitrary open scene. Do not invoke `sys.exit` in a GUI channel.

### Explicit background run

When scene execution is authorized and a new isolated process is appropriate:

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 2 \
  --python /skill/scripts/run.py -- /skill/examples/codemode_box.py \
  --expect-file= --scene Scene --out /task/runs/new-box
```

For an existing `.blend`, place its path before `--python` and set `--expect-file`
to that same observed absolute path. Arguments execute in order. Autoexec suppression
does not sandbox the explicitly supplied case. The runner neither starts a process
itself nor attaches to, closes or restarts arbitrary Blender windows.

## Read results and recover a wait

```sh
python /skill/scripts/run.py --result --out /task/runs/new-run
```

This is read-only: it follows the original request ID in `dispatch.json` and checks
the existing session receipt. It never creates a request. Preserve the session and
run directories while an outcome is unresolved. Do not reuse an output directory.

| Verdict | Host Python exit | Meaning |
|---|---:|---|
| `pass` | 0 | Recorded checks passed; returned artifacts were verified |
| `fail` | 1 | A check/assertion failed; earlier scene changes may remain |
| `blocked` | 2 | Binding, case execution, artifact or transport failed; inspect the recorded reason |
| `unknown` | 3 | Completion is not known; inspect/wait on this same request |

The worker alone writes `result.json` after dispatch. Caller timeout cannot overwrite
its final result. A session transport error cannot be hidden by a case-level pass.
For a direct background CLI run, Blender uses the supplied `--python-exit-code 2`
for a raised non-pass result; read `result.json` or the read-only command to distinguish
check failure from blocked execution. No automatic case replay or rollback occurs.

## Evidence and limits

The pattern follows the user's existing `davinci-codemode`: one local case,
API readback, fresh output, artifact hashes and a JSON verdict. It reuses this
project's Blender queue instead of porting Resolve's process startup/recovery.

Primary documentation checked **2026-12-04 JST**:

- [Blender 5.2 CLI](https://docs.blender.org/manual/id/5.2/advanced/command_line/arguments.html):
  explicit scripts, autoexec, argument order and Python exception exit codes.
- [Save operators](https://docs.blender.org/api/latest/bpy.ops.wm.html): `copy=True`
  preserves the active file; `relative_remap` addresses relative paths.
- [Blender 5.2 dependency graph](https://docs.blender.org/api/5.2/bpy.types.Depsgraph.html):
  evaluated-object `to_mesh()` includes modifiers; its temporary mesh must be cleared.

Retrieved primary-source excerpts; direct full-page retrieval was unavailable.
These references explain API behavior, not execution of this new case. Pure Python
checks cover runner reporting/identity/artifact/queue behavior. The new Blender
case, real session integration, render quality and host-version compatibility still
need an authorized Blender run. Historical production evidence for other bundled
helpers does not establish those new results.
