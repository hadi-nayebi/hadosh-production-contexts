# UPDF-APPLY-U01-3 producer report (row 7172)

Change (JSON only): root `system/scenes/section-zero-b001-035.final.json` cues
`screen-diagram` 21.78978944332276 → 22.36, `screen-step` 22.349533333333333 → 22.92.
Blob 0bb29870e012 → bdf1d9c08e61. The b7 CRT group clock was already removed/folded by
row 7174 (crt-text group in b001-005.json has no `clock`; b7-crt-diagram key 22.356489443,
b7-crt-step key 22.916233333), so the remaining +0.57 mismatch was the two root cues only.
TARGET-FILE CORRECTION: row target_file b006-010.json holds neither the cues nor any
b7-crt-* node (its cues are say-numbers-b007/say-four-b010); cues live in the root
final.json, b7-crt-* nodes in b001-005.json. Only final.json changed/enqueued
(enqueueing b006-010 = no-op). playbook_defects=1, same defect class as row 7174.

Checks (measured):
- Identity render 20.3–23.9 s: frames 609–717 @30 fps, 109 frames, 1280×720 PNG, cold,
  render_slot heavy, venv-capture python. Before (pristine) vs after (edited) 109/109
  md5-equal; list md5 c58ee8cf0730d349bffe66ec65b72c82 both, 51 distinct frames.
  Evidence: plans/jobs/UPDF-APPLY-U01-3/before.txt, after1.txt, render.log.
- Offsets (plans/jobs/UPDF-APPLY-U01-3/offsets.py, offsets.txt PASS; offsets-before.txt):
  cue screen-diagram −0.5702 → +0.0000, screen-step −0.5705 → +0.0000 (≤0.02);
  b7-crt-* offset rows 0 of 2 (key offsets −0.0035/−0.0038, no ancestor clocks);
  cue-name occurrences in final+b001-005+b006-010 = 2 (definitions only, 0 references,
  so the cue edit cannot move the picture).
- Validator --no-smooth: sorted output identical to pristine (41 lines; 1 old ERROR
  missing B044_ravi.wav, 0 new errors/warnings). validator-7172-root*.txt.
- Enqueue: stage_writer once, queue `1797133168903-UPDF-APPLY-U01-3`, --base-from
  pristine; spool/new blob bdf1d9c08e61de2191e39fb0db2a337ef1155f0d != base
  0bb29870e01223a7d9fabdbd684c3ea7f2a382be = staging rem at enqueue. 0 GitHub calls;
  live branch untouched.
- Base: 7172-root/7172-root-pristine copied from 7170-root (b001-005 37b5c68 = rem,
  b006-010 cf40f63 = rem) with final.json replaced in both from 7178-root
  (0bb2987 = rem); diff root vs pristine = the two cue lines only.
