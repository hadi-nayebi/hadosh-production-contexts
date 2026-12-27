# U3-COMPARE-HARDEN-2 evidence (redo)

Job: REV-U3-COMPARE-HARDEN shortcut, 3 must-fix exactly. Boundary: compare judge
+ re-pin/re-record; out of scope scene/draft/delivery (delivered files frozen,
untouched; no Blender).

## Known-bad first

Reviewer plants re-run on the live code before any edit (`plants-before.log`,
from PROJ `python3 work/rev-u3-compare-harden/plants.py`): sign-absent-gen
rc 0 PASS, judge-plus-presence-diff rc 0 PASS, removed-v6-int CRASH TypeError,
must-not-draw-string rc 0 PASS. `pre/compare_gen_u3.py` is the before copy.

## Changes (`unit3-build/compare_gen_u3.py` only; diff vs `pre/` confined to these)

1. Sign judged outright: every `workshop-sign-linked` object must be drawn in
   GEN on every frame of the entry span inside the GEN range at y > 3.5,
   whatever v6 does. Absent frames FAIL by name `sign-absent` (one fail per
   object, first frame + count), misplaced `sign-place`. The old in-branch
   sign-place counting is removed so frames are judged once; live judged sign
   counts are unchanged (below).
2. `judge` + `presence_difference` on one entry refuses by name in
   validate_decl (`declaration-shape`), like presence_judged +
   presence_difference. The invalid entry is excluded, so its objects fall
   back to plain judging (the plant then also FAILs matrix/presence).
3. `removed_v6` / `must_not_draw_gen` validated as lists of names in
   validate_decl (`_is_str_list`: list of non-empty unpadded strings), refused
   by name; no traceback, FAIL proof written. Valid declarations still judge
   (drawn-but-removed, removed-not-in-v6 unchanged).

## Proof

- Reviewer plants after (`plants-after.log`, same command): the three
  must-fix cases FAIL by name (sign-absent; declaration-shape + matrix +
  presence; declaration-shape; declaration-shape), every other plant line
  unchanged from before.
- Own probes (`probes.py`, `probes-after.log`, from PROJ
  `python3 work/u3-compare-harden-2/probes.py`, exit 0, PROBES ALL PASS):
  sign y boundary 3.5 exactly FAILs sign-place, 3.5001 PASSes (strict >,
  boundary direction: only strictens); sign GEN-dropped with v6 drawn and
  sign missing from GEN dump FAIL sign-absent; sign both-drawn at back PASS;
  judge + presence_difference false PASS; removed_v6/must_not_draw_gen dict,
  int-in-list, padded, empty-string, falsy 0/''/False and unhashable shapes
  each refused by name; valid drawn-but-removed / removed-not-in-v6 still
  FAIL; empty lists PASS.
- Round-1 probes stay green: from PROJ
  `python3 work/u3-compare-harden/probes.py` re-run diff-empty vs round-1
  `probes-after.log` (`probes-r1-rerun.log`).
- Re-pin honest (`repin.sh` under cpulock, `repin.log`): unit + c01-c06,
  7 honest PASS, 6 traced inputs each, pinned_by U3-COMPARE-HARDEN-2.
- Re-record (`rerecord.sh` under cpulock, `rerecord.log`): every-frame-compare
  PASS c01-c06; judged sign counts 7578/4662/8514/7380/5157/5877, identical
  to round 1, so the outright sign loop judges exactly the frames the old
  branch judged live, plus the absent case it never reached.

## Named limits (rule 12)

- Duplicate names inside removed_v6/must_not_draw_gen are not refused: the
  consumer reads them into a set, so a duplicate judges the same name once;
  no exemption is created (a/b/c absent). Dropped with reason.
- Sign span frames outside the GEN range are not judged in that chunk (the
  chunk whose range covers them judges them; live span 1-4084, chunk ranges
  tile it with overlap). Same entry-span rule as every other entry.

## Register note

Code-done transition refused by the jobsdb evidence gate, only on the copied
round-1 code_done entries (derived[0] claim number 13 not printed in round-1
probes-after.log; derived[2] claim number 7 not printed in round-1 repin.log).
Monotonicity forbids editing/removing those entries, and this job's own new
entries bind clean. Owner: SYS-CODEDONE-COPIED-RECORD-BIND. Review entry
REV-U3-COMPARE-HARDEN-2 registered scheduled in the same morning batch.
