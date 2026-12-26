# REV-CI-FRESHNESS-EDGES — review of CI-FRESHNESS-EDGES (kit/ci.py)

Reviewer: REV-CI-FRESHNESS-EDGES, Dec 25, 2026 03:54–03:57 EST. No Blender, no ffmpeg, no
full suite (Unit 1 render running); every test alone under `render-slot/cpu.lock`, nice 15.
Builder probe rerun: `work/ci-scratch/ci-freshness-edges/probe.py` ALL PASS (14/14).
This reviewer's probe: `work/ci-scratch/rev-ci-freshness-edges/probe.py`.

## Verdict

| Job | Verdict | Status |
|---|---|---|
| CI-FRESHNESS-EDGES | **shortcut** | code-done; redo CI-FRESHNESS-EDGES-2 registered |

The four flagged edges are closed as far as the builder probed them (below), but two
alternate literal spellings inside the docstring's own claimed scope are missed, measured
on fakes. That is the same defect class as REV-CI-CHECKS-COMPLETE (claimed scope wider
than proven scope), unlike the REV-CI-CHECKS-COMPLETE-2 flags, which sat outside the
then-stated scope. No live instance today (only live dynamic import is `__import__('os')`
in kit/audio.py; no symlinks or `__init__.py` in the scanned trees; no `--opt=.py` argv),
so nothing on disk is currently unvouched — the redo is small and the gate stays
fail-closed on the stale FAIL record meanwhile.

## Professional practice (independent research)

- Python import system: importing `parent.one` implicitly executes `parent/__init__.py`
  and `parent/one/__init__.py`; `importlib.import_module()` / `__import__()` invoke the
  same machinery (https://docs.python.org/release/3.4.5/reference/import.html). Hashing
  parent-package `__init__.py` files and literal dynamic-import names is therefore
  hashing executed inputs, not decoration.
- Bazel-style input hashing: a cache/freshness key must include every input that can
  change the output; a missing input serves a stale green silently. The key is only as
  complete as its input enumeration — every spelling that names an input must enumerate
  it, or the claim must exclude that spelling.

## Evidence (measured)

Closed, builder probe rerun 14/14 plus this reviewer's corners:
- `import pkg.sub` / `from pkg.deep import leaf` hash `pkg/__init__.py` and
  `pkg/deep/__init__.py`; namespace package (no `__init__.py`) with regular subpackage
  hashes `ns/sub/__init__.py`. Edit-after-PASS trips for each newly hashed file.
- Positional `import_module('helper')` / `__import__('pkg.sub')` hashed; a .py argv
  entry's own import closure is hashed (`argv_helper.py` → `helper.py`); deleting an
  imported helper trips the check_fresh key-set diff; missing .py argv recorded MISSING.
- Discovery follows symlinked dirs: symlinked test flagged exactly once with two links
  to the same outside dir plus an ancestor cycle (terminates; files reached through the
  ancestor link are flagged, not silently skipped); broken symlink test file flagged,
  no crash.
- Live: discovery `[]`, 30 checks, 85 freshness keys, `--require` still refuses the
  stale FAIL record (fail-closed). Full green run still owed after the Unit 1 render.

Missed, inside the claimed scope ("literal importlib.import_module/__import__ module
names", "every .py file named in a check's argv beyond argv[1]"):
1. `importlib.import_module(name='kwhelper')` — keyword spelling of the same literal
   name — is not hashed (`_dynamic_import_name` reads `node.args[0]` only). Probe FAIL.
2. `--opt=opt_helper.py` in CHECKS argv is recorded under the bogus key
   `--opt=opt_helper.py` as MISSING — stable forever, so editing the real
   `opt_helper.py` never trips `--require`, and a PASS record would carry a permanent
   MISSING entry that compares equal to itself. Probe FAIL. Worse than a plain miss:
   it looks handled.

## Right way (written into worker_ops skill; redo CI-FRESHNESS-EDGES-2)

A literal-input extractor covers every literal spelling of the claimed form:
`_dynamic_import_name` also reads the `name=` keyword; argv .py extraction splits
`--opt=value` (and generally takes the value after the last `=` when it ends `.py`)
before resolving, so the real file is hashed and a genuinely missing one is MISSING
under its real key. Known-bad proof: this reviewer's probe FAILs both on current code;
redo must make both PASS with the builder probe still ALL PASS, or narrow the docstring
to exclude these spellings explicitly (hashing them is the right way; they are trivial).
Also probe `import_module('.sub', 'pkg')` anchor handling while there.

## Register

- REV-CI-FRESHNESS-EDGES done with per-job `review_verdicts`:
  CI-FRESHNESS-EDGES shortcut (code-done until the redo supersedes it).
- Redo CI-FRESHNESS-EDGES-2 (build/system, scheduled) + REV-CI-FRESHNESS-EDGES-2.
- Still owed after the Unit 1 render: full green `python3 kit/ci.py`, then `--require`,
  before the Unit 2 dump.
