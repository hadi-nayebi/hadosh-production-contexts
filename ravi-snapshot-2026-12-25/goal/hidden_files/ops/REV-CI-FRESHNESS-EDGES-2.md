# REV-CI-FRESHNESS-EDGES-2 — review of CI-FRESHNESS-EDGES-2 (kit/ci.py)

Reviewer: REV-CI-FRESHNESS-EDGES-2, Dec 25, 2026 04:03–04:06 EST. No Blender, no ffmpeg,
no full suite (Unit 1 render running); every test alone under `render-slot/cpu.lock`, nice 15.
Builder probe rerun: `work/ci-scratch/ci-freshness-edges-2/probe.py` ALL PASS 8/8.
Prior reviewer probe rerun: `work/ci-scratch/rev-ci-freshness-edges/probe.py` all PASS.
This reviewer's probe: `work/ci-scratch/rev-ci-freshness-edges-2/probe.py` 9/13 PASS.

## Verdict

| Job | Verdict | Status |
|---|---|---|
| CI-FRESHNESS-EDGES-2 | **shortcut** | code-done; redo CI-FRESHNESS-EDGES-3 registered |
| CI-FRESHNESS-EDGES | **shortcut** | code-done; not superseded until a redo is right way |

The two holes REV-CI-FRESHNESS-EDGES named are closed (keyword `name=` for both
functions, anchors positional/`package=`/`..` climb, plain `--opt=file.py` hashing the
real file, `--gone=` MISSING under its real key, bare existing `a=b.py` itself — builder
probe 8/8 and prior reviewer probe both rerun PASS). But the `--opt=` fix splits on the
LAST `=` (`rsplit`), and two more literal spellings of the claimed dynamic-import scope
are missed, all measured on fakes. Same defect class as the last two reviews: claimed
scope wider than proven scope. No live instance (no `=`-bearing .py argv in CHECKS, no
`import_module as` alias, no `__import__` level/fromlist in kit/ops; only live dynamic
import is `__import__('os')`), so nothing on disk is unvouched and the gate stays
fail-closed on the stale FAIL record (live: discovery `[]`, 30 checks, 85 keys,
`--require` refuses).

## Professional practice (independent research)

- Python docs: `importlib.import_module(name, package=None)` — relative names resolve
  against the package anchor (`import_module('..mod', 'pkg.subpkg')` imports `pkg.mod`);
  `__import__(name, globals, locals, fromlist, level)` — a positive `level` is the
  relative-import spelling for `__import__`, and a non-empty `fromlist` names submodules
  to import (https://docs.python.org/release/3.10.0/library/importlib.html).
- argparse: `--opt=value` splits at the FIRST `=`; the rest, including any further `=`,
  is the value (https://docs.python.org/release/3.13.0/library/argparse.html).
- Bazel-style input hashing: the freshness key is only as complete as its input
  enumeration; every spelling that names an executed input must enumerate it, or the
  stated scope must exclude that spelling explicitly.

## Evidence (measured, reviewer probe 9/13)

Closed: `import_module(name='.sub', package='pkg')`, `import_module('.sub', package='pkg')`,
`__import__(name='kwhelper')`, absolute `name=` with anchor ignored, `--opt=helper.py`,
`-o=helper.py`, bare existing `a=b.py`, `--gone=nope.py` real key. Live discovery `[]`,
30 checks, 85 keys, `--require` fail-closed.

Missed, inside the docstring's claimed scope ("literal importlib.import_module/__import__
module names in positional or name= keyword spelling, with a literal package anchor for
relative names", "every .py file named in a check's argv beyond argv[1] (bare or as an
--opt=file.py value)"):
1. `--opt=a=b.py` hashes `b.py`, not `a=b.py`; `--opt=dir=1/helper.py` hashes
   `1/helper.py`. `rsplit('=', 1)` takes the last `=`; argparse takes the first, so the
   value is `a=b.py` / `dir=1/helper.py`. Worse than a miss when the wrong file exists:
   it looks handled, editing the real file never trips `--require`, editing the wrong
   one trips it spuriously.
2. `__import__('sub', globals(), None, (), 2)` in `pkg/deep/` hashes `pkg/deep/sub.py`;
   Python executes `pkg/sub.py` (level 2 climbs one package). The literal `level`
   (5th positional or `level=`) is ignored entirely — it is `__import__`'s relative
   spelling, the analogue of the import_module anchor the last review asked to probe.
   Level 1 passes only by accident (script dir is searched first).
3. `from importlib import import_module as im; im(name='kwhelper')` hashes nothing,
   while any receiver's `.import_module(...)` is hashed — the true alias is the one
   spelling missed. Also measured: `__import__('pkg', ..., ('sub',), 0)` hashes only
   `pkg/__init__.py`, not the fromlist submodule `pkg/sub.py`;
   `__import__('', ..., ('sub',), 1)` in `pkg/deep/` hashes nothing.

## Right way (written into worker_ops skill; redo CI-FRESHNESS-EDGES-3)

Close the whole literal-spelling class in one pass, then state the boundary in the
docstring so this stops recurring:
- argv: an option-like entry (leading `-`) splits at the FIRST `=`; a bare entry is a
  path as written (existing or MISSING under its own key), never split.
- `__import__`: literal `level` (5th positional or `level=`) resolves relative to the
  script's package (level 1 = script's package dir, each extra level climbs one);
  literal fromlist names hash as submodules of the resolved name; empty name with
  level > 0 resolves to the anchor package. Computed level/fromlist stays outside scope.
- Track `from importlib import import_module as X` aliases and hash `X(...)` calls.
- Docstring states the boundary exactly: computed names/anchors/levels, `**kwargs`,
  `getattr`, and assignment aliases (`x = import_module`) are not hashed.
Known-bad proof: this reviewer's probe FAILs 4 cases (+ fromlist/empty measured above)
on current code; redo makes them PASS with builder + prior reviewer probes still PASS.

## Register

- REV-CI-FRESHNESS-EDGES-2 done with per-job `review_verdicts`: CI-FRESHNESS-EDGES-2
  shortcut, CI-FRESHNESS-EDGES shortcut (neither superseded until a redo is right way).
- Redo CI-FRESHNESS-EDGES-3 (build/system, scheduled, est 8) + REV-CI-FRESHNESS-EDGES-3.
- Still owed after the Unit 1 render: full green `python3 kit/ci.py`, then `--require`,
  before the Unit 2 dump.
