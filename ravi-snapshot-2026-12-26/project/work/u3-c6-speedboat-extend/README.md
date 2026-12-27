# U3-C6-SPEEDBOAT-EXTEND — measured, declared, one compare defect found

Probe: from PROJ `python3 work/u3-c6-speedboat-extend/probe.py` (log beside it).
Dry run: from PROJ `python3 kit/dryrun_build.py unit3-build/spec --range 3462-4084` PASS rc 0
(`dryrun-c6.log`).

## What v6 does (dump `unit3-build/dump/v6`, Shaft | speedboat basis Z)
- Settled basis Z 0.709000 (= spec length) through f3703; deviates f3706–3846 (140 frames
  beyond 1e-3), peak 0.846422 at f3739–3746 (ratio 1.1938), dips to 0.6853 (frac 0.9666)
  around f3829, back to 0.709000 by f3849 and held to f4084.
- It is a heading+length episode, not a length-only one: shaft axis turns from the story
  angle −61.0° to −37.6° (f3800) and returns to −61.0° by f3849. Axis deviation from the
  story angle exceeds compare's 1e-3 tolerance on 142 drawn C6 frames, max 0.3079.
- Class census, all 12 boats drawn in C6: speedboat is the only boat whose basis Z or axis
  deviates; the other 11 sit at frac 1.0000, axis deviation 0.0000, all 623 drawn frames.

## Declaration already in spec (no spec edit needed, none made)
- `spec/anim.json`: Vector | speedboat rotation_euler[2] keys f3704–3849 (first/last
  −1.064651 rad = story angle), Length | speedboat scale[0] and Head | speedboat
  location[0] identical keys f3704–3849, settled 0.613069 = length − head_len
  (0.709000 − 0.095931, static overlap factor 0.627 included), peak 0.731897.
- Compare's drawn_fraction judges it: spec-key fraction vs v6 basisZ/length worst error
  7.78e-08 at f3820 (tolerance 1e-3). Known-bad static length 0.709 would err
  |1 − 1.1938| × 0.709 = 0.137 at peak — fails by name, as required.
- `kit/arrow_layer.anim_problems` explicitly allows this episode shape; C6 dry run PASS.
- Story order: nothing new appears; the arrow turns and lengthens in place, tail at hub,
  and returns to its story heading/length. No leader, no Z element involved.

## Defect found: compare assumes story angle on every frame (proposal, shared file)
`unit3-build/compare_gen_u3.py` boat_shaft_fail checks `shaft_axis` against the story
angle, and boat_head_fail checks `head_axis` against the story angle and
`base_at_shaft_end` against `tail + story_axis × drawn`. A correct GEN build of this
episode therefore FAILs compare unexplained on ~142 frames (axis deviation up to 0.3079
vs 1e-3 tolerance) even though drawn_fraction passes. compare_gen_u3.py is a pinned
input for c01–c03 and the re-pin job owns that flow, so per brief this is a proposal,
not an edit. Follow-up job `U3-COMPARE-EPISODE-AXIS` registered with this exact change:

- boat_shaft_fail: `shaft_axis` vs v6 shaft axis (Vm basis Z normalised) instead of the
  story axis; keep a story-angle check only where v6 itself sits on the story angle
  (outside episodes the two are identical, census above).
- boat_head_fail: `head_axis` vs v6 shaft axis; `base_at_shaft_end` vs
  `tail + GEN shaft axis × drawn`.
- Known-bads: GEN heading frozen at story angle through f3704–3849 must FAIL by name
  (axis deviation vs v6 up to 0.3079); head detached from shaft end must still FAIL.
- After the edit: re-pin every chunk pin (script SHA changes) before any delivery.

## Limits
- Spec-key fraction checked at key frames; between keys both sides interpolate the same
  authored curves, judged for real at C6 GEN compare.
- No Blender session run (U3-GEN-C4 owns the queue); GEN-side proof is the C6 build +
  compare, which needs the axis fix above first.
