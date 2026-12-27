# U3-REBIND-C03-BEAD

Chunk c03 (1303-2188) rebuilt/re-dumped/compared/re-pinned/redrawn/re-recorded
honestly on the reviewed bead fix (U3-BEAD-ON-ARROW). No manifest or pin
hand-edited; delivered C5 files untouched.

## Before (stale proof, stale-before.log)
- Pin script unit3-build/compare_gen_u3.py stale; pin inputs arrows.json and
  intended-differences.json stale.
- Manifest input u3_props.blend 22a5d50d... vs live a81f68da... stale.

## Steps
- Dry run from PROJ `python3 kit/dryrun_build.py unit3-build/spec --range 1303-2188`
  PASS (dry-c03.log, cpulock wait 94.1 s).
- Blender session (session.sh, blender.lock queued behind c01/c02 drafts and
  c04/c05 sessions): build 1303-2188 rc 0, new blend
  b78eda1b11c772b114454ec4a7cec4222209383777ad8726fdf4c8b15e6d637b;
  dump gen 1273-2218 rc 0, keys 1607, not_evaluated 0 (session.log,
  build-c03.log, dump-c03.log).
- Compare from PROJ `python3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c03 --gen gen --ref v6 --out work/u3-rebind-c03-bead/compare-c03.json`
  PASS fails 0 frames 1273-2218, matrix 720054, presence 805046, colour
  726302, head_geometry/boat_arrow 3124, camera worst 0.0122 px; no bead
  judged (undrawn in this range) (compare-c03.log).
- Re-pin from PROJ `python3 draft/pin_compare.py u3 unit3-build/compare_gen_u3.py unit3-build/dump-gen-c03 gen v6 U3-COMPARE --by U3-REBIND-C03-BEAD --chunk c03 --write`
  honest PASS frames [1273, 2218], 5 inputs (pin-c03.log).
- Draft redrawn 296 frames step3/40%/samples1, problems 0, manifest_problems
  [] (draft-c03.log; first retry loop expired SLOT BUSY behind c04/c05,
  second loop attempt 9 rc 0).
- Recorded beside draft, all PASS bound to blend b78eda1b...:
  draft-frames (render_chunk.sh), every-frame-compare (film_gate, no caller
  command, record-compare.log), unit-gate G0/G8/G9/G10/G11/FONT OVERALL PASS
  (record-gate.log, gate-c03.json).

## Hostile
- pin_compare with proof job WRONG-LABEL refused by name rc 4, pin unchanged
  (pin-hostile.log).
- Stale-before proof shows the old pin/manifest would refuse joined delivery
  (script/input/library SHA mismatch), never hand-edited.

## Verify (verify.log)
Manifest blend/inputs all fresh; pin script + 5 inputs fresh, pinned_by
U3-REBIND-C03-BEAD; three checks PASS blend match; 296 draft frames; dump
header sha == blend.

## Limits
Bead geometry judged in c06 only (undrawn here). Joined delivery waits on
remaining rebinds/reviews (DAILY-U3-C6). Slot/cpuklock queue dominated wall
time (~06:21-07:14 EST vs est 15 min work).
