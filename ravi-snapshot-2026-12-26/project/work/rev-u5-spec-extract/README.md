# REV-U5-SPEC-EXTRACT — right way (Dec 26, 2026, ~15:19–15:30 EST)

Verdict: **right way**. No must-fix. `U5-SPEC-EXTRACT` is **not closed done**:
the loader does not pass yet (dry run rc=1 on the two named gaps below), so it
stays `running` for the props/camera jobs, exactly as its worker left it.
Evidence: `probe_rev.py` + `probe.log` (my own probe against the v7 dump
arrays, not the builder's log), `dryrun.log` (my own dry run), this folder.

## Critical list, covered with my own evidence

- **Census 754, one layer each.** build-objects 754 unique; kept 145 +
  kit_arrow 81 + not_drawn 525 + tag leaders 2 = 753, plus `Camera •
  continuous`. Drawn re-derived from arrays (present × world scale > 1e-3 ×
  alpha > 0.01): every not_drawn object drawn 0 frames; every kept object
  drawn ≥ 22 frames; the 2 dropped leaders were drawn (82 / 131 f) and are
  dropped by the story-order leader rule (F8), named.
- **F1 rotation measured.** Axis rod families at one frame (36/20/26 rods):
  singular values [0.198, 0, 0] etc. — exact lines; max |dot| between axes
  8.65e-07; meeting point O = (3.792702, 2.224241, 1.026972) matches
  `sets.hubs["Hub | local"]`; speed-axis tilt 55.816° from world up; rotation
  proper (det 1.000000), Z row = speed direction. Z = SPEED = world up in GEN.
- **Refit error.** Sampled 12 kept objects × drawn GEN frames (70 points),
  evaluated the spec's own Bézier keys and compared with the dump rotated
  about O (GEN→v7 from retime edits, F5 −5 f for the speed family): worst
  2.37e-05 u, inside the asserted 2.5×tol bound (5e-5). Plant: one location
  key +0.01 → probe FAILs (worst 2.97e-03). Named limit: sample, not every
  channel; the full every-frame compare belongs to the GEN build.
- **Absence = hide keys, never scale 0.** No kept object has all three scale
  components < 1e-3 on a frame its hide runs call visible (axis rods are
  legitimately ~1.4e-4 in two components, long in the third). Hide objects =
  kept set exactly; always_visible empty.
- **F5 / story order.** Speed-axis family (26 kept) first visible GEN 393 =
  "speed"; `z_story_frame` 393; Grid • local 1 (217–953) `z_axis: false`,
  other 4 windows true. No Z before the story introduces it.
- **Grid windows overlap across hubs, never same hub.** 4 overlaps, each
  24 f, all cross-hub (local1/distant1, local2/distant1, local2/distant2,
  local3/distant2). FAR = O − 1.023·d4 exact (dist 1.023000).
- **F1–F15 mapping honest.** intended-differences: applied F1, F5, F13, F14;
  applied-in-spec F2, F3, F4, F8; declared with owners F6/F9/F10
  (U5-ARROW-3D, scheduled), F11 (U5-CAM-RIG, running), F12
  (U5-PHOTO-REEXPOSE — was **not in the register**; registered by this review,
  scheduled, depends on Unit 4 GEN capture), F15 (U5-AUDIO, done); F7 partly
  (U5-PROPS-LIB, running). TODO-FILL.tsv rows all name an owner job.
- **Dry run fails only on the two named gaps** (my run, `dryrun.log`):
  L2_assets GAP `u5_props.blend` missing (U5-PROPS-LIB) with L4/L4b cascades;
  L6_camera ERROR rig TODO string (U5-CAM-RIG) with L6c cascade. L0, L1, L2c
  (hub/grid plan), L3, L5, L5b, L6b, L6d, L7 ok. Nothing else refused.
- **Spelling/shape census.** The extractor's kit-arrow family enumeration
  (Arc/Shaft/Head/Arrow base/Pin/Nucleus/Glow run/Common run/Mean, matched by
  `n.startswith(KIT_ARROW)`): census of all 754 build names — 0 names match a
  prefix while their family is outside the set, so no drawn library object is
  misclassified today. Unseen-shape plant: `Mean`/`Pin` prefixes would swallow
  a future `Meaning • …`/`Pinterest` object — accepted as archive (below),
  live census clean.

## Archive (2, dispositioned same hour)

1. Proof/README counts include the 2 dropped tag leaders: proof fit
   510 animated / 5026 keys / 1548 static vs loaded spec 502 / 4974 / 1528
   (+8 ch, +52 keys, +20 static = the leaders, fit before the F8 drop).
   Nothing consumes the proof counts. Dropped with reason.
2. `n.startswith(KIT_ARROW)` unanchored prefix match in extract_spec_u5.py
   classification: live census 0 false matches; a future object named e.g.
   `Meaning • x` would be classified kit_arrow. Lesson folded into
   worker_build rule 2's census line (family-anchored match).

## Named limits carried, not passed

- Z-on computer grids (4/5 windows) unproven in Blender: proof failed
  15:18 on Z rulers, KIT-MULTI-HUB-ZFIX running. Spec shape unchanged.
- Arrows not in the loaded spec (U5-ARROW-3D): a C1 build today has no
  arrows; `U5-C1-DRAFT` hold updated by this review to name
  U5-ARROW-3D + U5-PROPS-LIB + U5-CAM-RIG + photo 02 capture.
- Tag growth plan written, multiplier keys not merged (refit v7 tag motion
  loads); grid pulses none — both named in the builder README, review call
  stands: pulses are a look decision for the draft, not a spec defect.
- Camera roll: framing matches v7 until U5-CAM-RIG applies world-Z-up
  tracking (named limit 7 in builder README).
