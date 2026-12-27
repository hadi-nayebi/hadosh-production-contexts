# Unit 3 GEN — right-way fix patterns (U3-ATTACH-RESEARCH)

Written Dec 25, 2026 ~14:58 EST by research worker. Code/reading only, no Blender.
Sources read: `unit3-build/INVENTORY-GEN.md` (Dec 24 faults §), `origin-grid/stability/FRAME-AUDIT.md`
rows 5/6/7a/7b + X2–X4, `origin-grid/stability/WORLD-AUDIT.md` Unit 3 rows 1–8,
`unit3-ravi-v3/work/project/opening/maproom.py:193,237–239`,
`origin-grid/stability/atomic/c1_u3_true_map_xy.py:45–46,128–210`, `kit/arrows.py` (standard
constants, `upgrade_rodcone_head`, `needs_upgrade`), `kit/labels.py:391–440` (`leader_line`,
`animate_leader`), `kit/grid_asset.py` (shadow-off precedent), section_zero_standards (world-space
rule Hadi Dec 24 15:18).

Frame numbers below are v6 PRE-RETIME (inventory caveat): re-read every window from the fresh
`U3-DUMP` before writing spec keys. Each pattern lists: fault → cause → right way (cited) →
spec drop-in → intended-difference entry → proof the compare/gate must judge.

Professional basis (applies to all rows): Blender Manual — *Hook Modifier*
(docs.blender.org/manual/en/latest/modeling/modifiers/deform/hooks.html), *Stretch To constraint*
(…/animation/constraints/tracking/stretch_to.html), *Damped Track* (…/tracking/damped_track.html),
*Child Of / parenting* (…/relationship/child_of.html), *Object Properties › Visibility › Ray
Visibility* (…/scene_layout/object/properties/visibility.html, Cycles `visible_shadow`). Rigging
practice (rig = relationships, not baked per-frame values): an attached element is driven by its
target, so moving the target can never leave it behind. Same principle as Unit 2 GEN camera rig
(Bezier rails + Damped Track, right way 06:17 Dec 25).

---

## P1 — EARLIER/RECENT history-axis heads: size and seat on the tray
- **Fault** (FRAME-AUDIT rows 5/6, f≈600–620): `Arrowhead.001` (RECENT; EARLIER same) cone base
  0.24 u, length 0.268, on a 0.014 rod (17×); centre z 0.107 vs tray 0.086 → ~0.10 u of cone
  below the tray ("umbrella"/teardrop).
- **Cause**: `arrows-and-gaps/tools/apply_arrows.py:22–23` ran `upgrade_rodcone_head` (×2) on
  every `Arrowhead*`, including B023 heads already at standard; scaled about the cone axis with no
  lift. `kit/arrows.needs_upgrade()` exists to skip these but was not called.
- **Right way**: build the head once from the kit standard (`arrows.head_dims(shaft_d, length)`:
  length = 8.5 × shaft diameter, base = 0.80 × length, ≤35% of arrow length), as a real cone
  (`arrow_3d`), tip at the axis end. Seat = geometry rule, not a nudge: the cone's lowest point
  (axis z − base_r) ≥ tray top z. Since the axis rod lies on the tray, lift the whole arrow
  (rod + head) so its axis is at `tray_z + base_r` — the rod rides at the same height, so the
  head never needs a separate offset. Never run a blanket upgrade; `needs_upgrade` gates any
  conversion.
- **Spec drop-in**: `arrows: [{id: "B023 EARLIER", shaft_d: 0.014, start, end, z_axis:
  "tray_z + base_r", head: "standard"}, {id: "B023 RECENT", …}]` — head numbers computed by the
  builder from `head_dims`, not written as literals.
- **Numbers (to confirm from dump)**: shaft 0.014 → head 0.119 long × 0.095 base (r 0.048);
  axis z = 0.086 + 0.048 = 0.134. Versus today 0.268 × 0.24.
- **Intended difference**: `axis-head-size-lift` — EARLIER/RECENT head mesh dims + axis z; mapped
  span f≈560–end of history axis life; compare judges GEN head dims == head_dims() and min-z ≥ tray.
- **Proof**: per frame, cone min z − tray z ≥ 0 (tolerance 1e-4) and head length/shaft = 8.5±2%.
  Known-bad: today's v6 head must FAIL both.

## P2 — Boat arrowheads: no dip below tray
- **Fault** (X2, FRAME-AUDIT row 5/6 note): boat heads 0.124 across (r 0.062), centre z 0.124;
  measured dip 0.024 u below the tray surface. Re-derive the exact tray z from the dump (the
  stated 0.086 would give 0 dip, so the local tray/plane z under the boats differs from the
  history-axis tray value).
- **Right way**: same seat rule as P1 for every map arrow: arrow axis z = tray_z + head base_r
  (0.086 + 0.062 = 0.148), rod rides at that height. One rule in the builder (`seat_on(surface)`),
  applied per arrow from its own head radius — not a per-unit constant.
- **Spec drop-in**: `map_arrows.defaults.seat: {surface: "tray", clearance: 0.0}`.
- **Intended difference**: `boat-head-lift` +0.024 u z on boat arrows (rod + head together).
- **Proof**: min-z ≥ tray every frame for every `Arrowhead*` on the tray; known-bad v6 fails by 0.024.
- **Open for Hadi (already listed, not blocking)**: houseboat/speedboat thinner-only heads vs ×0.612
  overlap shrink — the seat rule holds either way because it reads the live base_r.

## P3 — Speedboat tether and houseboat leader attached to real endpoints
- **Fault** (row 7a, f3757–3800): `B035 | Copper line` ends at hard-coded world (0.517, −1.382);
  speedboat word moved to (1.033, −1.506) → line ends in empty tray, 0.24→0.36 u off.
  `HOUSE_LEADER_END` (c1:46) same hard-coded pattern (correct today, fragile).
- **Cause**: `c1_u3_true_map_xy.py:45 TETHER_FIX=(.417,−.802)` copied from `maproom.py:238`; the
  tether's length/yaw were re-KEYED by value (c1:153–169, 206–210) instead of following the word.
- **Right way (rigging)**: each end is an object, the line is driven by them.
  - Base empty `Tether.A` parented to the speedboat pin/boat (moves with it).
  - Target empty `Tether.B` parented to `Word | speedboat` at the word's attach point (card edge,
    in the word's local space).
  - Line = unit cylinder along +Y (kit `leader_line` mesh) parented to `Tether.A`, with a
    **Stretch To** constraint targeting `Tether.B` (Volume: NONE, keeps radius; Keep Axis per
    Blender manual) — length and direction follow both ends every frame, no keys.
  - Equivalent alternative if a curve is preferred: 2-point curve with two **Hook** modifiers to
    A and B (bevel = kit LEADER_RADIUS). Pick ONE film-wide; recommend Stretch To on the kit
    cylinder because `leader_line`/`animate_leader` already build and fade that mesh.
  - Grow-in: `animate_leader(mode='fade')` (kit/fades.py, one view layer, kit default since
    U2-LEADER-FADE) — never length keys, which would fight the constraint. If Hadi wants a draw-on
    instead of a fade, that is a separate per-asset decision (grow the base empty along the line).
- **Spec drop-in**: `leaders: [{id: "B035 Copper line", from: {obj: "<speedboat pin>", local:
  [..]}, to: {obj: "Word | speedboat", local: [..]}, radius: LEADER_RADIUS, colour: speedboat,
  shadow: false, enter: {frame, frames, mode: fade}}, {id: "Leader thread | houseboat", from:
  houseboat, to: <houseboat word>, …}, {id: "Leader thread | carrack", …}]`. Builder writes zero
  scale/rotation keys on leaders; an assert refuses any.
- **Intended difference**: `tether-live-anchor` — B035 end follows the word (f3748–3893 slide);
  houseboat leader end now constrained (expected numeric no-op where c1 values were right).
- **Proof**: per frame, distance(line end, word attach point in world) ≤ 1e-4 over the whole leader
  life; known-bad: v6 dump fails at f3757 by 0.24 u. Gate must evaluate constraints (evaluated
  depsgraph matrices — the U2 eval dump already does).

## P4 — Leader threads without double-line shadows
- **Fault** (row 7b, X3): `Leader thread | carrack` at z 0.137 (0.05 above tray) and
  `| houseboat` have `visible_shadow=True` → offset shadow reads as a second line; `B035 | Copper
  line` has it off (maproom.py:239) and reads single.
- **Right way**: a leader is a diagram annotation, not a physical object — consistent with the
  copper line and kit precedent (`grid_asset.py:563,677,719`, `origin_grid.py:599` all set
  `visible_shadow=False` on annotation geometry). Cycles: Object › Visibility › Ray Visibility ›
  Shadow off. One rule for the annotation class (all leader/tether/thread meshes), set in the
  kit builder, not per object. Keep the thread's own visibility/z unchanged.
- **Spec drop-in**: `leaders.defaults.shadow: false`; builder sets `visible_shadow=False` on every
  leader; inventory recheck asserts it for all `Leader*|Tether*|*line` annotation objects.
- **Intended difference**: `thread-shadows-off` (carrack, houseboat).
- **Proof**: dump field `visible_shadow` false for every leader; known-bad v6 carrack/houseboat true.
  Render check on the preview: no second line beside the carrack thread.

## P5 — The three camera-placed groups rebuilt in world space
WORLD-AUDIT Unit 3 lists exactly 3 VIOLATIONS (rows 2, 7, 8). Rule (Hadi Dec 24 15:18, in
section_zero_standards): location, size and orientation from scene geometry; only the camera
moves; text cards may face camera by rotation only.

### P5a — Map boat positions (`radial()` compensation)
- **Cause**: `maproom.py:6–15,108 radial()` inverts the 30° camera projection so arrows look equal
  from one pose; true world lengths differ.
- **Right way**: XY = data: angle·length on the tray plane, equal world length where the story says
  equal. Delete `radial()`; framing comes from the camera rig. (c1 already moved toward "true map
  XY" — take its NEW positions as the starting data, but re-derive from the story values, not c1's
  keyed deltas.)
- **Spec drop-in**: `boats_map: [{boat, angle_deg, length}]`, builder computes XY; no camera input.
- **Intended difference**: `map-true-xy` — boat/pin/arrow XY per boat; camera may need reframing
  (spec camera keys) so all boats stay in frame — check the reframe frame-by-frame in the preview.
- **Proof**: builder input contains no camera reference (AST/import check); arrows the story calls
  equal have equal world length (±1e-4) and the readout still reads from a second camera pose.

### P5b — B033 photograph print (pinned to the lens)
- **Cause**: `exposure.py:35–47` parents the print to the camera at depth 4, pixel box (160,102).
- **Right way**: print is a world object (plane with the photo texture) at a fixed world spot with
  a world size equal to its on-screen size at the hold frame (256×144 px at that shot → W×H from
  depth/focal). Placement candidates: on the tray rim or pinned on the board beside the plane.
  Viewfinder corners + flash (WORLD-AUDIT row 6) stay camera-attached — they ARE the camera.
- **WAITING ON HADI (already flagged in WORLD-AUDIT "Composition: Hadi's call")**: where the print
  lies. Recommendation: lay it on the tray rim nearest camera at the hold — same picture size at the
  hold, so the frame he saw barely changes; it then stays put when the camera moves on. Build the
  rim version as default and show it in the preview daily, per "build it, show him" lesson.

### P5c — Arrow head/shaft sizing per frame from the camera (kit/arrows.py:547–735)
- **Cause**: `perspective_factor`, `view_fit_head_length`, `MIN_SHAFT_PX`, `bake_base_cap` rescale
  each frame from the camera (pixel floors + exaggerated perspective).
- **Status**: WORLD-AUDIT marked it "Hadi's call" (Dec 23 arrow standard). Hadi then set the world-
  space rule Dec 24 15:18 ("No screen anchoring or camera-derived placement, size or rotation"),
  which settles it: world sizes. His Dec 23 intent (heads clearly readable; 3D arrows thicker toward
  camera, thinner away) is met by real perspective on a fixed world size.
- **Right way**: fixed world shaft/head per arrow from `head_dims(shaft_d, length)`; no per-frame
  scale keys; `perspective_factor`/pixel floors not called in GEN. Readability is verified, not
  forced: QA measures each head's on-screen size per frame against MIN_HEAD_PX (14×11 px) and
  flags any miss for a world-size class change (bigger world shaft), never a per-frame fix.
- **Spec drop-in**: `arrows.*.sizing: "world"`; builder refuses `sizing: camera`.
- **Intended difference**: `arrow-world-size` — all Unit 3 arrows lose per-frame scale channels.
- **Proof**: zero animated scale channels on arrow heads/shafts (except overlap-shrink episodes, see
  note); world dims constant over each arrow's life. Known-bad v6 has per-frame scale channels.
- **Note**: the overlap shrink (OVERLAP_* in arrows.py, Hadi's Unit 6 flicker fix) is a world-size
  episode decision, not camera-derived; keep it only if two heads overlap in WORLD space, else drop.

---

## Ready for the spec — order of work (all code-only until U3-DUMP)
1. Kit additions (tests in plain Python, no Blender): `seat_on(surface)` arrow rule (P1/P2),
   `leader(from, to)` builder = kit cylinder + Stretch To + shadow off + fade (P3/P4), builder
   asserts: no scale/rotation keys on leaders, no camera input to placement, `sizing: world`.
2. After U3-DUMP: read live tray z, rod diameters, word attach points, boat story values; fill the
   spec entries above; declare the 7 intended differences (`axis-head-size-lift`,
   `boat-head-lift`, `tether-live-anchor`, `thread-shadows-off`, `map-true-xy`,
   `print-world`, `arrow-world-size`) so the compare JUDGES each span instead of exempting it.
3. Known-bads for every new check = the v6 dump values quoted above (each must fail).

## Open / uncertain
- All frame windows pre-retime; z/size numbers from FRAME-AUDIT (Dec 24 measure of v6), re-confirm
  from the fresh dump.
- P5b placement is Hadi's composition call (default built, shown in preview).
- P5a may move boats enough to need a camera reframe; must be seen in the preview.
- Citations are Blender Manual pages by section path; not re-fetched in this run.
