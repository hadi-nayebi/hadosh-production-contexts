# ATOM-B049-1 — B049 camera: one locked camera inside the void, no move (one key)
- What: B049 compartment (system/scenes/section-zero/b046-050.json, muse/sz-next) gets a camera
  track holding one fixed pose inside the void for the whole beat; no camera move inside B049.
- Source: plans/context/B049.md:39 — camera inside the void, fixed, single pale-green dot at frame
  centre, faint radial haze, nothing else (checked); B049.md:179 — neither edge has a camera move,
  origin C stays registered across B048→B049→B050, all motion object-side (tile growth, dissolve);
  B049.md:201-204 — decided: no pan/tilt/dolly/turn/orbit, apparent approach is photo-layer scale.
- Transcript src: plans/context/units/unit-05/TRANSCRIPT_LOCKED.md:48 (locked B049 line, B049.md:16).
- Exact change (b046-050.json only; never b036-040.json; staging via stage_writer.py enqueue,
  --base-from pristine copy, hash-check spool≠base; never live):
  B049 compartment picture node camera track = one static pose key anchored beat-local ["@B049", 0],
  pose inherited unchanged at B049 entry (origin registered at frame centre), hold/no interpolation
  across the beat; remove any camera-move key intersecting B049. Key `why`/`src` cites
  plans/context/B049.md:39 + :179 and units/unit-05/TRANSCRIPT_LOCKED.md:48. Beat-local timing
  only, cross-beat anchors ["@Bxxx", offset]; no absolute film second anywhere in the compartment.
  If an identical cited static key already exists, record no-op evidence (key + hash), add no duplicate.
- Not in this atom: dot/photo tile growth, tint, dissolve/halo, arrows, pulses, audio/pace.
- Verify (ATOM-B049-1-V): tools/validate_compartments.py + tools/validate_scene.py 0 errors;
  grep/readback: one static key at ["@B049", 0], no move key in B049, no absolute film second;
  390 px still at B049 mid-beat (system/capture/review.py --scale); identity render if picture changed.
