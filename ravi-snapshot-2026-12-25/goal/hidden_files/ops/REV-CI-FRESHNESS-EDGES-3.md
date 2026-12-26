# REV-CI-FRESHNESS-EDGES-3 — review of CI-FRESHNESS-EDGES-3 (kit/ci.py)

Reviewer: REV-CI-FRESHNESS-EDGES-3, Dec 25, 2026 04:06–04:08 EST. No Blender, no ffmpeg,
no full suite (Unit 1 render running); every test alone under `render-slot/cpu.lock`, nice 15.
Builder probe rerun: `work/ci-scratch/ci-freshness-edges-3/probe.py` 22/22 PASS.
Prior reviewer probe rerun: `work/ci-scratch/rev-ci-freshness-edges-2/probe.py` 13/13 PASS
(was 9/13 pre-fix). This reviewer's probe:
`work/ci-scratch/rev-ci-freshness-edges-3/probe.py` 15/16 PASS; the one miss is outside the
docstring's stated boundary (below).

## Verdict

| Job | Verdict | Status |
|---|---|---|
| CI-FRESHNESS-EDGES-3 | **right way** | done |
| CI-FRESHNESS-EDGES-2 | **shortcut (superseded)** | superseded by CI-FRESHNESS-EDGES-3 |
| CI-FRESHNESS-EDGES | **shortcut (superseded)** | superseded by CI-FRESHNESS-EDGES-3 |

All four holes REV-CI-FRESHNESS-EDGES-2 named are closed, measured: argv option-like entries
split at the FIRST `=` (`--opt=a=b.py` → `a=b.py`, `--opt=dir=1/helper.py` →
`dir=1/helper.py`), bare entries are paths as written (missing `x=y.py` MISSING under its own
key, bare `=helper.py` as written); `__import__` literal `level` (5th positional and
`level=`) resolves relative to the script's package, literal fromlist entries (tuple/list,
positional and `fromlist=`, dotted entries) hash as submodules, empty name with level > 0
hashes the anchor package (and its fromlist submodules at level 2); aliases bound by
`from importlib import import_module as X` / `from builtins import __import__ as X` are
tracked file-wide, including with anchors and levels; package-first resolution hashes
`both/__init__.py` over a same-name `both.py`, matching CPython. The module docstring now
states a finite boundary — exactly the hashed spellings, with computed
names/anchors/levels/fromlist entries (concatenation, f-strings, starred args,
`**kwargs`-supplied parameters), assignment aliases, getattr lookups, computed paths and
non-Python inputs named out of scope, and "a spelling outside it is out of scope until this
paragraph is widened with its proof". That is what terminates the spelling hunt the last
three reviews ran: claimed scope and proven scope now match.

## Professional practice (independent research)

- Python docs: `importlib.import_module(name, package=None)` — a relative name resolves
  against the package anchor (`import_module('..mod', 'pkg.subpkg')` imports `pkg.mod`);
  parent packages are automatically imported, so their `__init__.py` files are executed
  inputs (https://docs.python.org/release/3.10.0/library/importlib.html). `__import__`'s
  positive `level` is its relative spelling and a literal fromlist names submodules to
  import — the redo hashes exactly those literal forms and names computed ones out of scope.
- argparse: `--opt=value` splits at the first `=`; the rest, further `=` included, is the
  value, while a positional (bare) entry is never split
  (https://www.pythontutorials.net/blog/equals-sign-in-python-s-argument/). The redo's argv
  rule is that semantics exactly.
- Bazel-style input hashing: an action key is a content hash over the command and every
  declared input; an input the enumeration misses is a key that cannot change when the
  input does (https://calculator-toolbox.com/apps/learn/bazel/incremental/). Enumerating
  every spelling inside a stated boundary, and stating the boundary, is the professional
  form of that principle for a static extractor.

## Evidence (measured)

- Builder probe 22/22: level positional/keyword, fromlist tuple/list/dotted, empty-name
  level 1 and 2, both aliases, argv first-`=`/bare-missing, boundary negatives
  (assignment alias, getattr, computed level, `**kwargs` all not guessed), known-bad
  pre-fix copy misses, editing the `--opt=a=b.py` target trips freshness.
- Prior reviewer probe 13/13 (9/13 on the reviewed code): the exact cases that made
  EDGES-2 a shortcut now pass.
- This reviewer's probe 15/16, corners inside the boundary: alias with anchor
  `im('.sub','pkg')`, alias `imp(...)` at level 2, attribute `importlib.__import__` with
  fromlist, `fromlist=`/`level=` kwargs, empty name level 2 with fromlist,
  `import_module('..sub')` and `import_module('.sub')` with no anchor,
  `import_module('.', 'pkg.deep')`, package-first, namespace parent, boundary negatives.
- Live: discovery `[]`, 30 checks, 85 freshness keys (unchanged, no live instance of any
  edge), no .py argv entries in CHECKS, `--require` rc=1 refusing the stale FAIL record —
  fail-closed. Post-render green `python3 kit/ci.py`, then `--require`, still owed before
  the Unit 2 dump.

## Flag (no verdict change)

- Glued short option `-ohelper.py` hashes a MISSING `-ohelper.py` key, not `helper.py`
  (reviewer probe, measured). It is outside the docstring's enumerated argv spellings
  (bare path as written, or option-like split at the first `=`), and no live CHECKS entry
  uses it, so it is not a defect under the stated boundary. If a check ever passes a .py
  input glued to a short option, the docstring paragraph must be widened with its proof
  first, per its own rule — not silently relied on.

## Register

- REV-CI-FRESHNESS-EDGES-3 done with per-job `review_verdicts`: CI-FRESHNESS-EDGES-3
  right way (done), CI-FRESHNESS-EDGES-2 and CI-FRESHNESS-EDGES shortcut (superseded).
