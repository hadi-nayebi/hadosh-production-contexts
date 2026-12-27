# U5-SPEC-EXTRACT — evidence (Dec 26, 2026)

Script: `unit5-build/extract_spec_u5.py` (numpy only, no Blender). Run under
`render-slot/cpulock --job U5-SPEC-EXTRACT -- nice -n 15` (≈8–11 min at nice 15 on the shared CPU).
Outputs: `unit5-build/spec/` (loaded by kit/build_unit.py), `unit5-build/spec-hub-fill.json`,
`unit5-build/spec-pending/` (declared but NOT loaded, waiting on kit work), proof
`unit5-build/proof/u5-spec-extract.json`, logs `unit5-build/proof/logs/`.

## Method
- Inputs hash-checked: dump arrays against `v7.json files_sha256`; ref blend sha before == after.
- Drawn = evaluated present × world scale > 1e-3 × object-colour alpha > 0.01 (all 3 v7 materials mix
  transparency by Object Info alpha).
- GEN timeline: `kit/timing.remap_fn(retime.edits)` (17 inserts, 3236 → 3380); inserted frames hold the
  v7 frame before them (voice-only room tone, picture holds).
- F1 film frame measured, not typed: the three axis rod families (36/20/26 rods) are exact lines
  (line error 1.7e-8) meeting at O = (3.792702, 2.224241, 1.026972), orthogonal to 8.6e-7; v7 frame
  is tilted 55.82° from world up (matches FRAME-AUDIT-U5 55.8°). Every placement and the camera path are
  rotated rigidly about O so X=SIZE, Y=HISTORY, Z=SPEED=world up. O equals the v8b reference O.
- Channels: loc / quaternion / scale (from world matrix) and object colour, refit as exact piecewise
  polynomials (greedy breaks + `kit/sparse_keys.fit_keys`, validated by `validate_keys`); tolerances
  2e-5 u (transform) and 2e-4 (colour); bound asserted at 2.5×tol (worst seen colour 3.5e-4 =
  0.09 of an 8-bit step). Hidden frames hold the nearest drawn value (no keys spent on shrink-to-zero).
- Absence → CONSTANT hide_render runs (`u5-hide-render.json`).
- F5: the speed-axis family is shifted so it grows on "speed" (moments.json GEN 393, asserted equal to
  remap of v7 362); first local grid window (opens 217) has z_axis false, later windows true;
  sets.z_story_frame = 393.
- Hubs/grids: kit multi-hub schema as implemented in kit/arrow_layer.py (plan_hubs / plan_grids),
  read from the code because `work/kit-multi-hub/README.md` did not exist yet. One grid entry per F4
  window; the leaving grid's `leave` = F4 end + grid_asset.DEFAULT_EXIT (24 f), so grids overlap across
  hubs at each slide (never on one hub). Size = median |tip − hub| at the window middle.

## Excluded (by reason)
- not drawn in v7 (0 of 3236 frames): Wire boat, Datum X/Y, Nucleus, Foot, Keystone and others — 525 objects.
- kit-built arrow pieces (Shaft, Head, Arrow base, Pin, Arc, Common run, Glow run, Mean): 81 objects,
  spec in `spec-pending/u5-arrows-pending.json` (tip tracks per boat, dash/glow/arc declarations).
- tag leader pieces (2): F8 story-order leader rule.

## Named limits / owned gaps (also in spec/TODO-FILL.tsv)
1. `unit5-build/assets/u5_props.blend` does not exist → L2_assets and every later object layer
   cannot run. Owner **U5-PROPS-LIB** (Blender session; not launched). Includes F7 hearth world size
   and card-facing constraint.
2. Arrows: kit map arrows seat on a 2D tray at story angles; Unit 5 tips are moving 3D points from two
   hubs with a bend (F9/F10), 13 arcs from FAR (F3) and GN dashes (F6). No kit layer builds that →
   owner **U5-ARROW-3D** (new, unregistered — parent to decide). Until then the arrows are not in
   the loaded spec, so a C1 build would have no arrows.
3. Camera rig: `camera.json.rig` owned by **U5-CAM-RIG** (not launched): fit the Unit 2 dolly rig to
   `reference_path` (rotated v7 path, holds measured GEN 42–317, 380–759, 1043–1129, 1421–1683,
   1798–2048, 2157–3116), slow drift on holds and O steady on the look-back (F11).
4. Photos: F12 re-exposures owned by **U5-PHOTO-REEXPOSE** (Unit 4 GEN capture needed; C1 shows
   frames 574–576 of photo 02).
5. Tags: growth plan written (`anim.tag_growth`: grow_keys 3% dot, 16 f apex, exit shrink) but the keyed
   scale multiplier is not yet merged into the tag channels; the refit v7 tag motion is what loads.
6. Grid pulses: none (v7 drew no grid, so no pulse words in the reference) — a review call.
7. The rotation changes the picture only by camera roll: the camera path is rotated with the scene, so
   framing matches v7 until U5-CAM-RIG applies world-Z-up tracking (camera roll vs world up is 8°–77°
   in the rotated v7 path: v7 camera was not level in the new frame).

## KIT-MULTI-HUB limits (Ravi 15:02) — how this spec handles them
- Z rule: `sets.z_story_frame` = 393 (speed axis grows on "speed", F5). Grid • local 1 (217–953) opens
  before it → `z_axis: false`; the shifted speed-axis asset grows Z itself (as Unit 4). The other 4
  windows open after 393 → `z_axis: true`.
- Arrows moving between hubs: not worked around. The kit allows one hub per arrow for the whole unit;
  Unit 5 tails move from Hub | local to Hub | distant (~GEN 930, v7 ~880). The spec therefore does NOT
  load arrows: `spec-pending/u5-arrows-pending.json` carries per-boat `hub_by_frame` (owned TODO) and
  real tip tracks. Kit change registered as **U5-ARROW-3D** (scheduled 15:07, depends on KIT-MULTI-HUB +
  this job).
- 3D directions: the spec carries each boat's true 3D tip as sparse keys (`tip_keys` x/y/z in the film
  frame, from the evaluated v7 Head world position rotated about O), never a flat story angle;
  `boats_map.json` is deliberately absent. Consuming them needs the same U5-ARROW-3D kit change.

## Dry run
See `proof/logs/u5-spec-dryrun.log`. Result Dec 26 15:17 EST: L0_render, L1_sets, L2c_arrows (hub/grid
plan), L5_look, L7_sound ok; L2_assets GAP = `unit5-build/assets/u5_props.blend` missing (U5-PROPS-LIB);
L4_anim/L4b_hide cascade from L2; L6_camera ERROR = rig is the owned TODO string (U5-CAM-RIG);
L6c_grid cascades from L6_camera (grid place reads camera.data). Z-on computer grids (4 of 5 windows)
are NOT proven: real-Blender proof failed on Z rulers Dec 26 15:18, fix KIT-MULTI-HUB-ZFIX running.
