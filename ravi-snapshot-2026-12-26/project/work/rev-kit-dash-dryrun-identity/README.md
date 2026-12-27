# REV-KIT-DASH-DRYRUN-IDENTITY — verdict: right way

Reviewed 2026-12-26 ~16:14–16:19 EST. Builder evidence
`work/kit-dash-dryrun-identity/README.md`; judged by rerunning the real
commands, not the builder's logs.

## Critical list coverage

- **Real product / claim matches build.** From PROJ
  `~/workspace/projects/section-zero-blender`:
  `python3 kit/dryrun_build.py unit5-build/spec` → PASS, every layer ok
  including `L6c_grid` and `L2c_arrows` (`u5-dryrun.log` beside this file).
  Before the fix the same run failed L6c_grid on FakeMatrix.Identity
  (builder `u5-dryrun-before.log`).
- **Only the fake changed.** The three additions sit in
  `kit/dryrun_build.py` (`FakeMatrix.Identity` ~line 172,
  `FakeVar.type` ~line 283, `FakeModifiers.__getitem__` ~line 685), each
  commented with the job id and the Blender contract it mirrors. No dash
  math, ruler parenting or spec change is in this job's surface;
  `kit/grid_asset.py` mtime predates the job window. (No git repo in the
  projects tree, so this is by code read + mtime, named limit below.)
- **Fake neither false-passes nor over-refuses.** Reviewer probe
  (`probe_rev.py`, `probe_rev.log`, PASS) with unseen shapes the builder's
  probe does not contain: Identity(2**31), Identity(3.5), Identity(b'4'),
  Identity((4,)) refused by name; modifiers['screen dash'] and
  ['Screen dash '] KeyError by name, [99] IndexError, [1.0] and slice
  TypeError by name; var.type 'loc_diff', 'LOC_DIFF ', 'LOC-DIFF',
  b'LOC_DIFF' refused by name; TRANSFORMS carries one target.
- **Grid layer judged, never skipped.** Known-bad specs on a temp copy of
  the live Unit 5 spec (live spec untouched): hub with trailing space,
  `z_axis: 1` (int, not bool), `size: "big"` — each dry run exits 1 with
  a named GAP on the grid/arrow layer (`probe_rev.log`).
- **Enumeration census.** Claimed set = `FakeVar._TARGETS`
  {SINGLE_PROP, TRANSFORMS, ROTATION_DIFF, LOC_DIFF} — Blender's complete
  driver-variable enum. Census of `kit/*.py` spellings (`census.log`):
  only those four occur, count outside claimed set 0. Unseen plants above
  refused by name.
- **Regressions.** Rerun by reviewer under cpulock:
  `kit/test_arrow_layer.py` PASS 176/176 (`test_arrow_layer.log`),
  `work/kit-multi-hub/probe_multi.py` PASS 69/69 (`probe_multi.log`).
  Frozen Units 1–4 IDENTICAL for this change alone: builder
  `compare-own.log` (own-change removed vs applied, same live kit);
  accepted, since the change only adds fake methods no frozen spec path
  previously reached — and the two suites above reran green on the live kit.
- **Nothing new in front of Blender/delivery.** The fix removes a dry-run
  false failure; it adds no gate. Heavy reruns were under
  `render-slot/cpulock --job REV-KIT-DASH-DRYRUN-IDENTITY`.

## Findings

No MUST-FIX.

ARCHIVE (1, disposition dropped, row in ops/review-archive.jsonl):
`FakeModifiers[-1]` returns the last modifier (Python list semantics)
where Blender's bpy_prop_collection behaviour is unverified. No consumer:
grep `modifiers[-` over kit + unit builds = 0 hits, and the only live
lookup is by name ('Screen dash'). a/b/c absent today; dropped rather
than guessed at Blender semantics without a session.

Named limits accepted from builder: dry-run `--selftest` timed out under
CPU contention (PASS lines only) and is not part of this proof;
`U5-SPEC-EXTRACT` unholds only when `U5-ARROW-3D` also lands.

## Verdict

**right way.** Both jobs closed done; method_verdict copied by jobsdb
from this review's `reviews` field. Build overrun (~28 vs est 15) cause
already recorded on the job by the builder.
