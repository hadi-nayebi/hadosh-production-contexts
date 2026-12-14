# ATOM-B047-1 — B047 camera: static hold, no move (one key)
- What: B047 compartment (system/scenes/section-zero/b046-050.json, muse/sz-next) gets a camera track
  holding one static pose for the whole beat; no camera move inside B047.
- Source: plans/context/B047.md:31 — static picture, camera still, bracket '[ size, history, speed, ? ]'
  bottom-left (checked, cut frames cited there); B047.md PROPOSED also: '?' stays, no camera move.
- Transcript src: plans/context/units/unit-04/TRANSCRIPT_LOCKED.md:20 (locked B047 line, via B047.md UNIT anchor).
- Exact change (b046-050.json only; never b036-040.json; staging via stage_writer.py enqueue,
  --base-from pristine copy, hash-check spool≠base; never live):
  B047 compartment picture node camera track = one static pose key anchored beat-local ["@B047", 0],
  pose inherited unchanged at B047 entry, hold/no interpolation across the beat; remove any
  camera-move key intersecting B047. Key `why`/`src` cites plans/context/B047.md:31 +
  units/unit-04/TRANSCRIPT_LOCKED.md:20. No absolute film second anywhere in the compartment.
  If an identical cited static key already exists, record no-op evidence (key + hash), add no duplicate.
- Not in this atom: flower/houseboat/cutter picture, bracket text, axis strokes, pulses, audio/pace.
- Verify (ATOM-B047-1-V): tools/validate_compartments.py + tools/validate_scene.py 0 errors;
  grep/readback: one static key at ["@B047", 0], no move key in B047, no absolute film second;
  390 px still at B047 mid-beat (system/capture/review.py --scale); identity render if picture bytes changed.
