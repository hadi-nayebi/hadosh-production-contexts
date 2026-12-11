# TOOL-3DLINE: generic 3D line / plane / anchor layer for the player (plan v1, proposal, not approved)

- stage: PLAN (generic tooling, DISPATCH §2 rule 5: its own PLAN → EXECUTE → VERIFY, integrated alone) · agent: t3d-plan
- upstream: BRIEF.md (+ ADDITION, ADDITION 2), STANDARDS.md v1.1, DISPATCH.md, observe/CHATGPT_MATCH_B036-086.md, B036-040.md v2 (§4a-14, jobs 5/11/12), B041-045.md v2 (§7, jobs 8/9), B046-050.md v1 (§ TOOL-3DLINE requirements, jobs 7/8/10/11), B051-055.md v1 (§7, jobs 6/8/9/10/12)
- code read (read-only): `pipeline/wt/system/compiler/v2/player.js` (587 lines, with `$include`), `live.js`, `system/capture/{capture2.py,review.py,scene_include.py}`, `tools/validate_scene.py`, `tools/scene_motion.py`
- ChatGPT data read **as text only** (no script run): `assets-intake/computer/world.json`, `pins.json`, `fleet.py`, `workshop_geometry.py` (projection formula), `identities.py`, `home_space.py`, `language_space.py`, `concept_map.py`
- downstream: EXECUTE jobs T1–T9 below (SHARED generic code, serialized), then each stretch's JSON-M rows that say "TOOL-3DLINE"

## 0. One-paragraph summary
Add ONE generic node type **`space3d`** to the player: a Canvas2D layer that projects JSON-defined 3D primitives (lines, polylines, arrows, dashed lines, grids, right-angle marks, polyline-set assets) through a JSON **camera** (perspective or affine, keyframed with eased tracks, look-at or orbit form). Other nodes (image sprites, label plaques, halos, image planes, clip masks) **attach** to that space by name: a sprite to a projected point (with optional depth scaling), an image to a 3D quad (CSS homography, the player already has the matrix helpers), a clip polygon to a projected outline. Plus four small generic additions the plans need: cubic-bezier / trapezoid easing names, `edgeFade` mask on any node, optional deterministic motion blur (shutter-angle sub-samples), and validator + motion-checker support. Everything Section-Zero-specific (coordinates, colours, camera poses, wire boats) is JSON data or a JSON asset, ported from ChatGPT's files by reading them as text.

## 1. Requirements matrix (which stretch needs what)
✔ = required by that plan · (✔) = optional/fallback · — = not needed. "Plan ref" = where the requirement is written.

| # | Capability | B036-040 | B041-045 | B046-050 | B051-055 | B056-086 (observe) | Plan ref |
|---|---|---|---|---|---|---|---|
| R1 | JSON **camera**, perspective, keyframed (eye/target/fov or orbit az/el/dist), one eased curve | (✔) static after settle; move is BL-SEQ | — (static shot) | ✔ B048 pan/push, B050 orbit top-down → `world.json` pose | ✔ B052 recede, B053 orbit to side view | ✔ pull-backs, zooms (B071, B083–086) | B036 §4a-14; B046 §TOOL req; B051 §7(3) |
| R2 | Camera **from data**: `world.json` basis (eye/right/up/view/f, principal point (640, 247.146)) reproduced ≤0.5 px | ✔ (`camera_b036.json` registration) | ✔ (B045 move signs) | ✔ | ✔ | ✔ | B041 D6; workshop_geometry.py formula |
| R3 | 3D **line / ray** from an origin to a tip; per-ray colour, edge (outline) colour, width, opacity track, **draw-on** track | ✔ 13 rays, speed axis | ✔ shaft re-drawn as tip moves | ✔ axes, 13 rays, dims to 35 % | ✔ 13 rays, axes, average arrow | ✔ | B036 job 12 + §4a-6b; B046 job 8; B051 jobs 6, 12 |
| R4 | **Arrowheads** (triangle / shaded cone), size in px or depth-scaled | ✔ | ✔ | ✔ | ✔ | ✔ "cones, faceted fans" | observe §How built |
| R5 | **Per-point keyframes** in world units (tip moves, z lift, movable origin with tips locked) | ✔ boats → tips | ✔ B045 Δx/Δy/Δz moves + returns | ✔ B050 z lift, 30 ms stagger | ✔ B052 origin recede | ✔ copied steps B062–B065 | B041 job 9; B046 job 11; B051 job 8 |
| R6 | **Dashed lines** (ghost marker, axis guides, dashed step) | ✔ dashed guide under the speedboat | ✔ ghost tip, axis guide | — | — | ✔ B063 dashed step, B085 link | B036 job 11; B041 job 9 |
| R7 | **Right-angle marks** (small 3D L between two axes, at a point) | ✔ "perpendicular" | — | ✔ B047 marks, 67 ms stagger | — | — | B036 job 11; B046 job 8 |
| R8 | **Grid plane** with AA rule: lines ≥1.5 px, filtered; each family fades to 0 where projected spacing < 6 px; extent limited to a footprint | ✔ reference grid + ripple (C19) | ✔ (same grid, D8) | ✔ B049 plane grid | (✔) plane carried | — | B036 §4a-7 |
| R9 | **Anchor** a node (label plaque, chip, object still) to a projected point / arrow tip / line end, with offset and leader | ✔ chips on rays, ≥24 px margin | ✔ houseboat still + label ride the tip | ✔ chips follow tips | ✔ plaques on axis ends, "boatness" leader | ✔ every label | all four plans |
| R10 | **Depth-scaled sprite** (size ∝ 1/depth): origin halo | — | — | ✔ void dot glow | ✔ halo shrinks to ≈25 % in recede | — | B051 §7(2), job 8 |
| R11 | **Image on a 3D plane** (quad, projective) under the same camera | (✔) room-extension plate on the shared camera | — | ✔ B048 room wall + tabletop ground planes | — | — | B046 §TOOL req, job 7 |
| R12 | **Glass mask**: a node visible only inside a projected outline (CRT glass), until the pass-through | — | — | ✔ void through the CRT glass | — | — | B046 §TOOL req |
| R13 | **Motion blur** option for fast camera moves (B048 target peak ≈8 px/frame > the 6 px no-blur cap) | — | — | ✔ B048 | (✔) orbit if a peak > 6 | — | B046 §5, D6 |
| R14 | **Polyline-set asset** (wire boats as JSON polylines in boat-local units) + **affine (oblique) projection** (ChatGPT fleet constants per unit: x→(+32,−5), y→(+13,+11), z→(0,−30) px at 210-px icon scale, origin (105,74)) | — | — | — | ✔ 13 wire boats | ✔ B056/B058 cues | B051 §7(4), job 10; fleet.py `project()` |
| R15 | **Screen-space scroll group** (linear integer px/frame) with **edge fade** (alpha ramp, e.g. 96 px at both edges) | — | — | — | ✔ procession −5 px/frame | ✔ continues into b056-060 | B051 §7(5) |
| R16 | **Standard easings** by name: Material standard (0.4,0,0.2,1), decelerate (0,0,0.2,1), accelerate (0.4,0,1,1), M3 emphasized (0.05,0.7,0.1,1), any cubic-bezier, **trapezoid** (constant-speed middle, 25 % ramps) | ✔ | ✔ | ✔ B048 trapezoid | ✔ | ✔ | STANDARDS §4; B046 job 7. **Player today has only smooth / linear / hold** |
| R17 | **Pulse signal** on 3D primitives (arrowheads, halo, average arrow) via the existing `base`+`add` mechanism | ✔ grid ripple ≠ pulse, mark pulse | ✔ | ✔ 8 pulses | ✔ 5 pulses (tips, halo, average) | ✔ | B051 job 11 |
| R18 | 2D data placed in 3D: plane coordinates (`pins.json` screen px, polar layouts in `language_space.py`, `concept_map.py` LAYOUT) on a z = 0 plane or in screen space | — | — | ✔ B049 rays from 2D `pins.json` | — | ✔ B060–B086 maps are mostly 2D | B046 job 10; data read |
| R19 | Determinism: identity renders pixel-equal; no `Math.random`, no time-of-day, no async races; same output in capture2/review/live | ✔ | ✔ | ✔ | ✔ | ✔ | AGENTS identity renders |
| R20 | Legibility hooks: graphics ≥3:1, labels ≥34 px cap as rendered (labels stay IMG-T plaques, not canvas text) | ✔ | ✔ | ✔ | ✔ | ✔ | STANDARDS §6 |

**v1.1 additions** (B056-060 v1.1 §7 and the 19-item list `TOOL-3DLINE_REQS_B046-055.md`, "REQS #n"). The B056–086 column is now split: B056-060 has its own plan.

| # | Capability | B036-040 | B041-045 | B046-050 | B051-055 | B056-060 | B061-086 (observe) | Plan ref |
|---|---|---|---|---|---|---|---|---|
| R21 | **Per-line colour track** (keyed colour, interpolated in OKLab, inside one eased move; not a pulse) | — | — | — | — | ✔ B060 regroup recolour (identity → group colours, 395.45–396.25) | ✔ B068 material colours, B081 families | B056 §7(2), job 12 |
| R22 | **Filled polygon** on a polyline-set asset (named fill, colour, opacity track, optional soft glow) | — | — | — | — | ✔ B058 wire houseboat cabin light | (✔) | B056 §7(4), job 10 |
| R23 | **Arrowhead seen end-on** draws as a disc/ring (true 3D cone projection), never a collapsed triangle; continuous across angles (no switch pop) | — | — | (✔) speed axis pointing at the viewer in B050 top-down | (✔) | ✔ B056 look-back orbit down the average shaft | ✔ | B056 §7(1), job 6 |
| R24 | **One parameter q(t) drives several layers**: camera tracks keyed in q (nodal yaw + dolly), a `sequence`/`views` index and a mask-sequence index read from the same q; trapezoid 25 % ramps; frames uniform in q | — | — | ✔ B048 | — | — | — | REQS #10; B046 job 7 |
| R25 | **Mask from an image sequence** indexed by a track (glass-mask pass from BL-SEQ, by q), as well as the projected-polygon clip (R12) | — | — | ✔ B048 | — | — | — | REQS #12 |
| R26 | **Stagger** of one track across a list of prims (67 ms default; 30 ms tips) without writing per-prim keys | ✔ ray chips 0.3 s | — | ✔ B047 axes/marks, B050 lift | ✔ axes | ✔ ghost axes 67 ms | ✔ | REQS #2, #6 |
| R27 | **Leader line** from a 3D point (tip / line end) to an anchored node's attach point, 1 px, same transform | ✔ | ✔ | ✔ | ✔ "boatness" leader | ✔ leader offset grows in the orbit | ✔ | REQS #13; B056 §4 |
| R28 | **Scale-pulse pivot** per prim: tip (arrowheads), centre (plaques/halo), origin | ✔ | ✔ | ✔ | ✔ | ✔ | ✔ | REQS #14 |
| R29 | **Derived points** (mean of named points, offsets) for the average arrow, recomputed when tips move | — | — | — | ✔ B055 average | ✔ "look back along boatness" | ✔ | REQS #17 |
| R30 | **Keep-out probe** for VERIFY: does any line pixel fall inside a label's glyph box + 0.35 cap padding, per frame | — | — | ✔ B049 houseboat label | ✔ B055 boatness | ✔ boatness above the fan, home/patrol | ✔ | REQS #18; B056 §4 |

**v1.2 additions** (B061-065 v2 §0.3 + §7 item 7; B071-075 v1 X1–X3):

| # | Capability | B061-065 | B066-070 | B071-075 | other | Plan ref |
|---|---|---|---|---|---|---|
| R31 | **Log-space zoom**: camera path keyed so on-screen scale eases in log space (van Wijk & Nuij 2003); optional coupled pan+zoom (van Wijk ρ path) | ✔ B065 flight F 430.00–434.60 (peak 5.14 vs 6.32 px/frame linear) | (✔) | ✔ M1 pull-back, M2 withdraw (dist grows) | ✔ B083–B086 language zooms | B061 §0.3, job 13 |
| R32 | **Per-point screen-speed readout** (px/frame per named point / tip, per frame, peak + where) for REVIEW | ✔ O1, F | ✔ | ✔ M1–M3 | ✔ every camera move | B061 §7(7) |
| R33 | **Carry a line copy**: translate + lengthen on ONE eased curve (one parameter drives both start point and length) | ✔ B063 copy to the origin, grows to house | — | ✔ purpose/patrol carries (X1) | ✔ B056 shot 56a | B061 §7(1); B071 X1 |
| R34 | **Dash → solid** on one prim (gaps close continuously) + arrowhead fading in, same window | ✔ copy becomes the house arrow (job 11) | — | ✔ patrol copy (X2) | — | B061 §7(2); B071 X2 |
| R35 | **Title-safe framing probe** for REVIEW: origin, every labelled tip and every anchored label box inside the 90 % safe-title area; rays clipped by the frame edge counted | ✔ end poses ≥64 px | ✔ | ✔ 468.05–489.045 100 % (X3) | ✔ B064/B065/B071/B072/B084 off-frame defects | B071 X3 |

**v1.3 additions** (arc v4 FINAL, Hadi 00:33 EST 2026-12-11; folds the B087-107 v2 §0.6 aliases and the arc/highway/chain needs; **only this table assigns R numbers**; superseded: OBS_story-arc v3 §5 R21–R29 names, ART_void-space "R43–R46" suggestion, OBS_ness-highway R43–R45 and OBS_phrase-word-chain R46–R47 keep their numbers below):

| # | Capability | Stretches (arc v4) | Former alias | Plan ref |
|---|---|---|---|---|
| R36 | **Sphere of direction tips**: N unit-direction dots (JSON list or seeded), drawn on a ball through the `space3d` camera; per-family colour; ≤3 labels anchored (R9) | b078-082 (B079a), b082a-082d, b094a | CL-R21 | arc v4 M2 |
| R37 | *retired* — orbit around the sphere is R1 orbit mode | — | CL-R22 | — |
| R38 | **Radial lift + inset**: a dot's stem grows back to the centre (length returns) with an inset frame showing the 3 drawn axes | b082d, b094a | CL-R23 | arc v4 M3/M8 |
| R39 | **Nested local frames**: a child 3-axis frame (thin axes, plaques) parented to a point of its parent frame; only 3 of many axes drawn; JSON lists axis names | b094e-094l | P016-R24 | arc v4 M9–M10 |
| R40 | **Zoom-into** a child frame along one continuous log-space path (built on R31), camera speed never 0 | b094e-094h | P016-R25 | arc v4 M9 |
| R41 | **Seeded branching tree** (replaces "instanced lattice"): root, levels, branching count, angle jitter, taper, per-branch density/colour, optional cross-links (a tip leads into another branch); deterministic seed; ≤3k segments; identity-render match | b094a-094d | P016-R26 | arc v4 M8 |
| R42 | **Highlight + expand a path**: one branch path lights (opacity/colour track, R21), its local axes open, the rest stays faint (≤2 nodes full strength besides the lit path) | b094a-094l, b102 | P016-R27 | arc v4 M8, M12 |
| R43 | **Path-merge bundle**: splines converge, curve steeply at a junction (apparent local origin), then run on as offset parallel strands; **settle wiggle** = JSON damped-spring key (≤0.4 s, one overshoot, amplitude ≤ road width) | b094e-094h, b094i | NH-R43 | OBS_ness-highway §3 |
| R44 | **Rider**: sprite/plaque at path parameter u(t) on a road; a child arrow drawn at the true perpendicular to the local tangent (computed, never a screen-vertical stand-in) | b094e-094h | NH-R44 | OBS_ness-highway §3–5 |
| R45 | **Fuzzy local-space halo**: 3 short axes + 2–3 neighbour points with soft alpha, fade in/out keys, anchored plaques | b094e-094l | NH-R45 | OBS_ness-highway §3 |
| R46 | **Collapse-to-line**: a point cloud eases onto a line along one named axis, then the line becomes a road (R43-compatible), one keyed parameter | b094j, b094k | PW-R46 | OBS_phrase-word-chain §5 |
| R47 | **Difference burst (◆ symbol)**: 2–3 small arrows dart from label A to label B in ≈0.6 s then fade; one JSON event; validator keeps it ≥0.5 s from any pulse and ≤1 per stop | b094i-094l (+ any later stretch) | PW-R47 | OBS_phrase-word-chain §1 |
| R48 | **Sphere burst**: each sphere dot travels back along its branch path to its node as lengths return; one keyed track; dot↔branch mapping in JSON | b094a | (v3 "R28 burst") | arc v4 M8 |
| R49 | **Reduce**: dots → stems → thinning to a keyed count of named arrows, one continuous move | b082d | (v3 "R29 reduce") | arc v4 M3 |

B061-065 §7 items 3–6 are already covered: 3 → R1 lookat + R23, 4 → R3 (a prim added mid-film with draw-on), 5 → R22, 6 → R10.

REQS reconciliation (all 19 covered): #1 → R3/R4 + edge stroke · #2 → R3 draw + R26 · #3 → R3 opacity · #4 → R7 · #5 → R8 · #6 → R5 + R26 · #7 → R5 (movable origin, tips locked) · #8 → R10 · #9 → R1 (pose keys eye/target/up/fov = `lookat` mode; orbit mode for arcs) + §5 speed-zero check · #10 → R24 · #11 → R11 · #12 → R25 (+ R12) · #13 → R9 + R27 · #14 → R17 + R28 · #15 → R14 · #16 → R15 · #17 → R29 · #18 → R30 · #19 → R19.

## 2. Rendering approach and why
**Decision: Canvas2D inside a normal player node, standard pinhole projection done in JS; image planes and anchors stay DOM nodes positioned by the same projection.** No WebGL, no library, no CDN.

| Option | Verdict | Reason |
|---|---|---|
| **Canvas2D + JS perspective projection** (chosen) | ✔ | All captures run headless Chromium with `--disable-gpu` (capture2.py l.53, review.py l.85): Canvas2D is then Skia's CPU rasteriser = deterministic for a given binary (identity renders hold). Skia's path AA is analytic coverage AA, which gives the ≥1.5 px filtered lines the grid rule needs. Lines are few (≤ a few thousand segments per frame: 13 rays, 3 axes, grid ≤ 2×40 lines × subdivisions, 13 wire boats × ~40 polylines) → cheap. Same code path in live.js on the phone (GPU canvas there; tiny AA differences on the phone are irrelevant to identity, which is defined on capture). |
| WebGL / Three.js | ✗ | No vetted copy is present in the workspace (searched: no `three*.js`), CDN loads are forbidden, and under `--disable-gpu` WebGL falls back to SwiftShader: slower on a 1.5-CPU box, MSAA/line-width support limited (WebGL lines are 1 px; thick lines need extra geometry), and more risk to pixel identity. Nothing here needs shading or a depth buffer. |
| SVG (like the existing `path` / `cord` types) | ✗ for 3D | Would work for a few lines but per-frame DOM rewrites of hundreds of segments are slow in capture, and SVG can't do the per-segment alpha needed for the grid fade without one element per piece. |
| Pre-rendered BL-SEQ / WebP per frame | fallback only | Breaks the 2-minute iteration rule (every timing change = re-render) and hides decisions in pixels. |

Key technical choices (each an established practice):
1. **Projection** = pinhole: v = P − eye; depth = v·view; screen = (cx + f·(v·right)/depth, cy − f·(v·up)/depth). This is exactly the formula ChatGPT's `workshop_geometry.py` used with world.json (f = 4047.93, cx = 640, cy = 247.146), so its data drops in unchanged. f ⇄ fov: fovY = 2·atan(H/2 / f). Camera basis built by **look-at** (eye, target, up hint, roll) or **orbit** (target, azimuth, elevation, distance, roll) — orbit is the standard turntable rig of Blender/Maya; interpolating orbit angles gives a true arc (interpolating eye positions would cut a chord through the scene and change distance mid-move).
2. **Near-plane clipping** (depth < near → clip the segment at near) so nothing explodes when the camera passes through the glass (B048).
3. **Painter's order**: primitives sorted by mean view depth each frame, ties broken by declaration order (stable sort) → deterministic. Optional `"depthSort": false` keeps JSON order (for overlays like guides that must sit on top).
4. **Widths in screen px by default** (technical-illustration convention: constant stroke), optional `"widthMode": "depth"` (width × refDepth/depth) with a **floor of 1.5 px** always enforced (grid aliasing rule). Outline ("edge") strokes draw first, wider, then the core stroke — gives the ≥3:1 separation (B036 §4a-6b: teal + 1 px light edge, amber + 1 px dark edge).
5. **Grid fade rule (R8)**: each grid line is subdivided into k pieces (default 16); for each piece the projected distance to the neighbouring line of the same family is measured; alpha × smoothstep(6 px, 12 px, spacing). 6 px = 3× the 2-px Nyquist period (B036 v2 C19); the 6→12 px ramp is the usual "fade before aliasing" band used by procedural grid shaders (Ben Golus, *The Best Darn Grid Shader (Yet)*, 2023 — the source B036 v2 cites). Extent clipped to the JSON footprint polygon.
6. **Dashes** via `setLineDash` in screen px, dash offset optional track (marching only when asked). Dash phase starts at the segment's start point every frame → no crawling when the camera moves (unless `dashSpace: "world"`, which lays dashes in world units along the projected line).
7. **Draw-on**: `draw` 0..1 track trims each primitive along its 3D length (tip appears to grow from origin under perspective correctly).
8. **Arrowheads**: screen-space triangle aligned to the projected tangent at the tip; `cone` style = two-tone filled triangle (lit/shade facet split along the axis) — the flat-shaded cone look of ChatGPT's faceted fans; size px or depth-scaled with min/max clamp.
9. **Anchors**: any node can say `anchor: {space, point, ...}`. The anchor is evaluated by calling the same pure projection function at the frame's global time G — no dependency on draw order (unlike `cord`, which needs the `post` pass). Depth scale s = refDepth/depth (clamped) for halos; label plaques use `scale: false` so the 34 px cap stays constant.
10. **Image planes (R11)**: a node with `plane3d: {space, corners: [P00, P10, P11, P01]}` gets its CSS transform = the homography mapping its box corners to the 4 projected corners (standard 4-point homography solve; the player already has `mul3`/`inv3`/`css3`). Near-plane: if any corner is behind the camera the plane is hidden (or clipped by the planner choosing corners; validator warns).
11. **Glass mask (R12)**: `clip3d: {space, polygon: [3D points], feather?}` → CSS `clip-path: polygon(...)` from the projected points each frame; `feather` (px) uses an SVG data-URI mask with a Gaussian blur of the same polygon. Pass-through = a track `clipOpen` 0..1 that scales the polygon out from its centroid (or simply ends the clip by `time`).
12. **Motion blur (R13)**: per-node `motionBlur: {shutter: 180, samples: 8}` (shutter angle as in cinema; 180° = exposure 1/2 frame). Implemented as deterministic temporal supersampling: the node is rendered at S sub-times G + (k/(S−1) − 0.5)·(shutter/360)/fps and composited with the running-average weights αₖ = 1/(k+1) (exact mean for opaque layers). In canvas: S redraws into one canvas. For DOM image planes: S stacked `<img>` copies (one per sub-time) with those opacities. Off by default; used only where a plan needs a peak above 6 px/frame (RED's guide assumes a 180° shutter, so 1280/7 s at 30 fps with blur is the same judder budget the 6 px cap encodes without blur). Live page: same code, S may be capped by a URL flag for slow phones (capture always uses the JSON S).
13. **Affine projection (R14)**: camera `type: "affine"` with a 2×3 matrix + origin (ChatGPT fleet: [[32, 13, 0], [−5, 11, −30]], origin [105, 74] at 210-px scale) → wire boats drawn with exactly the oblique look of the cut but as crisp vectors at any size.
14. **Polyline-set asset (R14)**: a JSON asset `{"format": "muse-polylines/1", "units": "...", "sets": {"<name>": [[[x,y,z], ...], ...]}}` fetched once at build (assets are plain URLs; capture2's allow-list already includes every asset src; live.js preloads only images, JSON assets are fetched by the player — no live.js change needed beyond counting).
15. **Scroll + edge fade (R15)**: scroll = the existing `x` track with `linear` keys at an integer px/frame (no new code). Edge fade = new generic node property `edgeFade: {left: 96, right: 96, top?, bottom?}` → CSS `mask-image` linear-gradient in px (combined with `sweep` when both are present: two mask layers, `mask-composite: intersect`).
16. **Easing (R16)**: `EASE` gains named presets `standard`, `decelerate`, `accelerate`, `emphasized`, plus `["bezier", x1, y1, x2, y2]` and `["trapezoid", ramp]`. Bezier solved by Newton + bisection on x(t) (the CSS algorithm, deterministic). Existing names unchanged → identity of B001–B035 preserved. Same code mirrored in `scene_motion.py` so the smoothness checker evaluates the same curve.

v1.1 rendering notes:
17. **Colour tracks (R21)**: `color` (and `edge.color`) may be keys `[[t, "#rrggbb", ease], ...]`; interpolation in **OKLab** (Ottosson 2020; CSS Color 4 uses OKLab as the default interpolation space for gradients and `color-mix`), so identity → group colour transitions don't pass through muddy greys. Evaluated per frame, deterministic (fixed-precision maths, output rounded to 8-bit before drawing).
18. **Fills (R22)**: polyline-set assets may carry named closed polygons (`fills`); the prim fills them **under** its strokes with colour + opacity track; optional `glow` = the same polygon drawn again with a canvas blur filter (`ctx.filter = blur(px)`, deterministic on CPU raster) at reduced alpha, for a warm cabin light. Fill polygons go through the same projection (affine or perspective).
19. **3D cone heads (R23)**: head `shape: "cone3d"` = a real cone (apex at the tip, base circle radius r at distance L back along the shaft). Each frame: project the apex and 24 points of the base circle; fill the **convex hull** (silhouette) with the head colour, with a lit/shade split for the faceted look; stroke the projected base ellipse as an optional rim. Side-on this is the usual triangle; end-on it becomes a disc (base facing the viewer) or a disc with a centred apex (ring look) — continuous with angle, so no pop at a threshold. Size in world units (`r`, `L`) or screen px at a reference depth.
20. **One parameter q (R24)**: a space camera may say `"drive": {"use": "q-b048"}`: its tracks are then keyed in q (0..1) and sampled at q(t), where q(t) is an ordinary shared track (e.g. trapezoid ease). The same shared track can already drive a `views` node's `pose`; v1.1 adds an optional `pose` index track to `sequence` and to sequence masks, so camera, plate sequence and glass mask read one number (one camera per shot).
21. **Sequence masks (R25)**: `mask` may be `{ "frames": [asset, ...], "pose": track }` (frame chosen by rounded pose, or cross-faded with `interpolate: "blend"`), same alpha semantics as today's single-asset mask.
22. **Stagger (R26)**: a `space3d` node may declare `"stagger": {"tracks": ["draw"], "step": 0.067, "order": [prim ids]?}` — prim k samples those tracks at t − k·step. Keys stay one set; nothing per-prim to keep in sync.
23. **Leaders (R27)**: prim kind `leader` from a point ref to `{"node": id, "attach": [fx, fy]}`; the node's position comes from its own (pure) anchor evaluation, so there is no draw-order dependency.
24. **Pivots (R28)**: prim `"pivot": "tip" | "center" | "origin"` — the pulse `scale` scales the head about the tip (arrowheads), the whole prim about its centre, or the shaft from its origin.
25. **Derived points (R29)**: point value `{"mean": ["canoe", ...]}` or `{"add": ["origin", [0, 0, 0.5]]}`, re-evaluated every frame from the current (keyed) points.
26. **Keep-out probe (R30)**: the player exposes a read-only debug call `museFilm.geometry(t)` returning, per `space3d`, the projected segments with widths, and per anchored node its screen box; `tools/keepout_probe.py` (capture-side) computes the overlap with each label's glyph box + 0.35 cap padding per frame (glyph box declared on the label node as `"glyphBox": [x, y, w, h]` in box px, written by the IMG-T job). Debug call has no effect on rendering.

v1.2 rendering notes:
27. **Log-space interpolation (R31)**: any numeric track may say `"interp": "log"` (values > 0): v = exp(lerp(ln a, ln b, ease(u))). On a camera's `distance` (orbit), `f`/`fovY`-derived focal or a screen `scale`, this makes on-screen scale change by equal ratios per unit of eased time — the smooth-zoom rule of van Wijk & Nuij (2003, *Smooth and efficient zooming and panning*, IEEE InfoVis), which is why the peak screen speed drops (B061: 5.14 vs 6.32 px/frame). For a move that pans and zooms at once, camera mode option `"zoomPan": {"rho": 1.42}` evaluates the paper's closed-form optimal path between two keys (target position + scale), with ρ = 1.42 (their user-study value, √2 ≈ 1.41) and the key's ease applied to the path parameter. Deterministic closed form (cosh/sinh/tanh), no solver loop.
28. **Speed readout (R32)**: `museFilm.geometry(t)` (R30) also returns every named point, prim endpoint/tip and anchored node centre in screen px; `tools/space_speed.py` calls it on the 30 fps grid (in the browser, so the numbers come from the real player, not a re-implementation), and writes per point: px/frame per frame, peak + frame, rises/falls count, and a CSV for the REVIEW doc. The validator's static check (§5.5, Python mirror of the projection) stays as an early warning; V4/V16 keep the two in agreement.
29. **Carry (R33)**: prim option `"carry": {"of": "<primId>", "to": "<point ref>", "length": [srcFactor, endFactor]}` with ONE track `carry` 0..1: start = lerp(src.from, to, c), direction = src direction (parallel copy, unchanged), length = src length × lerp(srcFactor, endFactor, c). Translate and lengthen therefore lie on one curve with one ease and can never drift apart; optional `"lengthLag": 0..1` delays the lengthening share inside the same window (still one track).
30. **Dash → solid (R34)**: track `solid` 0..1 on a dashed prim: gap = gap₀ × (1 − solid), dash = dash₀ + gap₀ × solid (pattern period constant, gaps close in place, no crawl); at 1 the line is drawn without a dash pattern (identical pixels to a solid line). Head opacity track `headOpacity` for the arrowhead appearing in the same window.
31. **Framing probe (R35)**: `tools/framing_probe.py` uses the same geometry export: safe-title box = 90 % of width and height, centred (SMPTE ST 2046-1 safe title area for 16:9; 1280×720 → x 64–1216, y 36–684); plan-specific stricter boxes (e.g. B061's y 64–656) are passed as arguments. Reports per frame: points/labels outside, rays crossing the frame edge, worst frame. Same 412×915 rule follows automatically (portrait shows the whole 16:9 frame).

## 3. JSON schema proposal
New top-level section `spaces` (one per shot that has a 3D world; root-owned like `cameras`, or fragment-owned through `$include` object merge — a space used by one stretch only lives in that stretch's fragment, which keeps locks narrow).

```jsonc
"spaces": {
  "void": {
    "camera": {
      "type": "perspective",                  // or "affine"
      "clock": [[ "b048-start", 0 ]],         // optional, like cameras/warps
      "mode": "orbit",                        // "orbit" | "lookat" | "basis" (static pose copied from data)
      "tracks": {                             // every value is a normal track (number or keys [t, v, ease])
        "target":    [0.336, -1.106, 0.13],   // vector tracks: [[t,[x,y,z],ease], ...] allowed
        "azimuth":   [[319.85, -90, "hold"], [322.25, 49.27, "standard"]],
        "elevation": [[319.85, 90], [322.25, 5.0, "standard"]],
        "distance":  25.6,
        "roll": 0,
        "f": 4047.93,                         // focal length in px, or "fovY" in degrees
        "center": [640, 247.146]              // principal point (px); default frame centre
      },
      "near": 0.05
    },
    "points": {                               // named world points; each may be a vector track
      "origin":  [0.336, -1.106, 0.13],
      "houseboat": [[287.50, [0.964,-1.707,-1.14]], [288.05, [1.564,-1.707,-1.14], "standard"],
                    [288.75, [1.564,-1.707,-1.14], "hold"], [289.25, [0.964,-1.707,-1.14], "decelerate"]]
    }
  }
},
"styles": {                                   // optional shared stroke styles (DATA, e.g. identity palette)
  "ray-houseboat": { "color": "#1f6f78", "width": 4, "edge": { "color": "#e8f3f2", "width": 1 } }
}
```

Node type `space3d` (draws the primitives; box = canvas area, default whole frame):
```jsonc
{ "id": "void-rays", "type": "space3d", "space": "void", "time": [313.4, 365.0],
  "motionBlur": { "shutter": 180, "samples": 8 },          // optional
  "prims": [
    { "id": "ray-houseboat", "kind": "arrow", "from": "origin", "to": "houseboat",
      "style": "ray-houseboat", "head": { "shape": "cone", "length": 16, "width": 11, "size": "screen" },
      "tracks": { "draw": [[313.4, 0], [314.0, 1, "decelerate"]],
                  "opacity": [[297.10, 1], [297.62, 0.35, "standard"]],
                  "scale": { "base": 1, "add": [{ "signal": "pulse-tips-b052", "out": "scale" }] } } },
    { "id": "guide-size", "kind": "line", "from": "houseboat", "to": [1.564,-1.707,-1.14],
      "color": "#f2eee6", "width": 2, "dash": [8, 6] },
    { "id": "ra-xy", "kind": "rightAngle", "at": "origin", "axes": [[1,0,0],[0,1,0]], "size": 0.18,
      "color": "#f2eee6", "width": 2 },
    { "id": "ref-grid", "kind": "grid", "plane": { "origin": [0,0,0], "u": [1,0,0], "v": [0,1,0] },
      "extent": [[-2,-2],[2,2]], "step": 0.25, "color": "#d8d2c4", "width": 1.5,
      "minSpacingPx": 6, "fadeBandPx": 6,                // alpha 0 at <6 px, full at >=12 px
      "tracks": { "ripple": [[247.1, 0], [247.9, 1, "linear"]] } },   // optional moving brightness band
    { "id": "avg", "kind": "polyline", "points": ["origin", "avg-tip"], "width": 6, "color": "#efe6f2" }
  ] }
```

Polyline-set and affine screen-space group (B053 procession):
```jsonc
"assets": { "wire-fleet": { "src": "assets/opening/muse/b051-055/J-wire-fleet.json" } },
"spaces": { "fleet-oblique": { "camera": { "type": "affine",
      "matrix": [[32, 13, 0], [-5, 11, -30]], "origin": [105, 74], "scale": 0.714 } } },   // 150 px / 210 px
{ "id": "wirefleet-b053", "type": "group", "box": [0, 30, 1280, 140],
  "edgeFade": { "left": 96, "right": 96 },
  "tracks": { "x": [[348.40, 1280], [368.40, -1720, "linear"]] },                           // −5 px/frame
  "children": [
    { "id": "wire-houseboat", "type": "space3d", "space": "fleet-oblique", "box": [0, 0, 190, 140],
      "prims": [{ "kind": "polylineSet", "asset": "wire-fleet", "set": "houseboat",
                  "color": "#7fc8c2", "width": 1.75 }] } ] }
```

Anchors, halos, image planes, glass mask (any existing node type):
```jsonc
{ "id": "chip-houseboat", "type": "image", "asset": "plaque-houseboat", "box": [0,0,220,56], "origin": [0, 0.5],
  "anchor": { "space": "void", "point": "houseboat", "offset": [18, -6], "scale": false } },
{ "id": "void-halo", "type": "image", "asset": "halo-soft", "box": [0,0,96,96], "origin": [0.5, 0.5],
  "anchor": { "space": "void", "point": "origin", "scale": { "refDepth": 25.6, "min": 0.15, "max": 1.5 } } },
{ "id": "room-wall", "type": "image", "asset": "room-extension", "box": [0,0,3400,1070],
  "plane3d": { "space": "room", "corners": [[-6,4,3],[6,4,3],[6,4,-0.8],[-6,4,-0.8]] } },
{ "id": "void-through-glass", "type": "group",
  "clip3d": { "space": "room", "polygon": [[...],[...],[...],[...]], "feather": 3,
              "tracks": { "open": [[307.9, 0], [308.6, 1, "accelerate"]] } },
  "children": [ { "$include": "section-zero/b046-050.json#/nodes/void" } ] }
```
Point references: a string = a named point of the space; an array = a literal (or keyed) point; `"tip:<primId>"` = an arrow's current (drawn) tip, so a chip rides a growing ray. 2D data (R18): a space may declare `"plane2d": {"origin":[…],"u":[…],"v":[…],"unitPx":…}` so `pins.json`-style [x, y] pairs become 3D points on that plane, or a node can use `type: "space3d"` with `space` whose camera is `affine` identity (= plain screen space).

Rules the schema enforces (validator, §5): every value with time is a normal track; no per-frame data in JSON (≤1 key per eased move, the B036 "never add keys" rule); colours are data (identity palette copied from `identities.py` as values); labels are never canvas text (IMG-T plaques via anchors, so the 34 px / 7:1 checks keep working on them).

v1.1 schema additions (R21–R30):
```jsonc
// colour track + stagger + cone head + pivot + derived point + leader (B056/B060)
{ "id": "void-rays", "type": "space3d", "space": "void",
  "stagger": { "tracks": ["draw"], "step": 0.067 },
  "prims": [
    { "id": "ray-canoe", "kind": "arrow", "from": "origin", "to": "canoe", "width": 4, "pivot": "tip",
      "head": { "shape": "cone3d", "r": 0.05, "L": 0.14, "rim": { "color": "#0c0c10", "width": 1 } },
      "tracks": { "color": [[395.45, "#9fd3a0"], [396.25, "#edd09b", "standard"]] } },      // OKLab interpolation
    { "id": "avg", "kind": "arrow", "from": "origin", "to": { "mean": ["canoe", "kayak", "galleon"] }, "width": 6 },
    { "id": "lead-boatness", "kind": "leader", "from": "tip:avg", "to": { "node": "label-boatness", "attach": [0.5, 1] },
      "width": 1, "color": "#f2eef6" } ] },

// polyline-set asset with a named fill (asset file)
{ "format": "muse-polylines/1", "units": "boat length = 1",
  "sets":  { "houseboat": [[[0,0,0],[1,0,0]], ...] },
  "fills": { "houseboat": { "cabin": [[0.3,-0.1,0.2],[0.7,-0.1,0.2],[0.7,0.1,0.2],[0.3,0.1,0.2]] } } },
// ... and its use
{ "kind": "polylineSet", "asset": "wire-fleet", "set": "houseboat", "color": "#efa17e", "width": 2,
  "fills": { "cabin": { "color": "#ffcf7a", "glow": 6, "tracks": { "opacity": [[380.30, 0], [380.50, 0.85, "decelerate"]] } } } },

// one parameter q drives camera, plate sequence and glass mask (B048)
"tracks": { "q-b048": [[303.20, 0], [309.30, 1, ["trapezoid", 0.25]]] },
"spaces": { "room": { "camera": { "mode": "lookat", "drive": { "use": "q-b048" },
      "tracks": { "eye": [[0, [..]], [1, [..], "linear"]], "target": [[0, [..]], [0.6, [..], "linear"], [1, [..], "linear"]] } } } },
{ "id": "crt-seq", "type": "sequence", "frames": [[0, "crt-000"], [1, "crt-001"]], "pose": { "use": "q-b048" }, "poseScale": 116,
  "mask": { "frames": ["glass-000", "glass-001"], "pose": { "use": "q-b048" }, "poseScale": 116 } }
```
(Keys of a q-driven camera are in q units; `linear` between q keys is correct because the easing lives once, in q(t). The validator checks that q-driven tracks are not also eased, so the ease is never applied twice.)

v1.2 schema additions (R31–R35):
```jsonc
// B065 flight: log-space zoom (orbit distance) + carry + dash→solid (B063/B064)
"spaces": { "void": { "camera": { "mode": "orbit", "tracks": {
    "distance": { "keys": [[430.00, 25.6], [434.60, 3.1, "standard"]], "interp": "log" },
    "target":   [[430.00, [..]], [434.60, [..], "standard"]] } } } },
{ "id": "copy-step-b063", "kind": "arrow", "dash": [8, 6],
  "carry": { "of": "step-b062", "to": "origin", "length": [1, 1.85] },
  "tracks": { "carry": [[419.60, 0], [420.20, 1, "standard"]],
              "solid": [[427.10, 0], [427.40, 1, "decelerate"]],
              "headOpacity": [[427.10, 0], [427.40, 1, "decelerate"]] } }
```
(`{"keys": [...], "interp": "log"}` is the general form of a track with an interpolation option; a bare key list stays linear-space as today.)

## 4. Data port (never run ChatGPT scripts)
A Muse-written script `tools/port_3d_data.py` (generic reader of JSON + literal Python tables via `ast.literal_eval` on the source text — parses, never executes) writes fragment-ready JSON:
- `world.json` → `spaces.workshop.camera` (mode `basis`: eye/right/up/view, f, center [640, 247.146]) + 13 named points; also the equivalent orbit values (azimuth/elevation/distance/target) so moves can start or end at that pose; reprojection check ≤0.5 px between the two forms.
- `pins.json` (12 screen points), `identities.py` FLAT/SPEED centres + palette, `home_space.py` HOMES/MATERIALS/INK, `language_space.py` FAMILIES/LANGUAGES/MAP, `concept_map.py` LAYOUT/COLORS → points and styles.
- `fleet.py` spec table (length, beam, kind) + projection constants → input for B051-055 job 4/5 wire generator (that job owns the boat polylines; this tool only defines the asset format).
Each ported file records its source path + sha256 in the JSON (`"data_from"`), so provenance is inspectable.

## 5. Validator and motion-checker additions (`tools/validate_scene.py`, `tools/scene_motion.py`)
1. `spaces`: camera type known; mode fields complete (orbit: target/azimuth/elevation/distance; lookat: eye/target; basis: eye/right/up/view orthonormal ±1e-3); exactly one of `f` / `fovY`; `near` > 0.
2. Every `space3d`/`anchor`/`plane3d`/`clip3d` names an existing space; every point ref resolves (named, literal, or `tip:<prim>` to an arrow); every `style` and `asset` (polyline-set) exists; polyline-set asset parses and has `format: muse-polylines/1`.
3. Prim kinds known (line, polyline, arrow, grid, rightAngle, polylineSet); widths ≥1.5 px (ERROR below: aliasing rule); grid has `minSpacingPx` ≥6.
4. Ease names known (smooth, linear, hold, standard, decelerate, accelerate, emphasized, bezier, trapezoid) — in all tracks, not only 3D ones.
5. **Projected camera speed check** (new, in scene_motion.py): for each space, project every named point + prim endpoints on the 30 fps grid; report peak px/frame per move; ERROR if > 6 px/frame on a node without `motionBlur`, or > 8 px/frame with it (the B046-050 target; STANDARDS §5). Also STOP-START / KINK checks applied to camera tracks and to point tracks (eased moves must be one path: no zero-speed mid keys).
6. Anchored labels: projected box inside the frame with ≥24 px margin on every frame they are visible (B036 §4a-6 layout rule) — WARN with frame/time.
7. Plane corners behind the near plane on a visible frame → ERROR (would vanish/flip).
8. Determinism lint: no `Math.random`/`Date` in player code paths (static grep in T9 test).
9. (v1.1) Colour tracks: every key a valid `#rrggbb`; recolour keys must not form a pulse (a colour change that returns to its start within < 1 s = ERROR: "no colour change" pulse rule, STANDARDS §1).
10. (v1.1) Fills: every `fills` name exists in the asset for that set; polygon has ≥3 points.
11. (v1.1) q-driven cameras/sequences/masks: the drive track exists; keys inside q-driven tracks use `linear`/`hold` only (ease once, in q); sequence/mask `pose` within frame count.
12. (v1.1) Stagger order names existing prims; leaders name an existing anchored node; derived points reference existing points (no cycles).
13. (v1.1) End-on heads: `cone3d` needs `r` > 0 and `L` > 0 (a zero-size head is what collapses to nothing end-on).

14. (v1.2) `interp: "log"` only on tracks whose every value is > 0; `zoomPan` only between keys that both define target + scale/distance.
15. (v1.2) `carry.of` names an existing line/arrow in the same space; `carry.to` resolves; length factors > 0; a prim with `solid` must have a `dash`.

## 6. Capture / review / live compatibility
- capture2.py and review.py drive the player only through `renderTime(t)` / `renderFrame(i)` and screenshot the page: the new layer draws synchronously inside the node's render function; the only async step (polyline JSON fetch) happens in `build()`, before the first frame. No capture change needed.
- capture2's file allow-list = fragment files + every asset `src` → JSON polyline assets are covered. review.py's server serves any file under its roots → covered.
- `device_scale_factor=1` in both: the canvas is sized to its box in CSS px × devicePixelRatio (1 in capture; phone DPR on live → sharper on the phone, same geometry).
- live.js: preloads image assets only (`imgExt` filter) — JSON assets are fetched by the player at build; T6 adds them to the load-progress count (generic, one line).
- Audio pages untouched. Grade filter: the canvas is a normal DOM node, so stage `grade` and node `grade` still apply.
- Identity of B001–B035: no existing node type changes behaviour; new ease names are additions. Proven by T9 (frames + audio md5 unchanged over sampled ranges).

## 7. Fallback and the decision point
- **Fallback** (no player change): for static-camera shots (B036 settle → B047), project the 3D data once with the same formula in `port_3d_data.py` and write existing `path` nodes (2D lines/dashes, arrowheads as path fills) + existing node `x/y` keys for anchors; B045 tip moves become projected 2D keys (moves are along straight world lines, and a straight 3D line projects to a straight 2D line, but the eased parameter maps non-linearly under perspective: sample the projection at ≥ every 0.1 s and REVIEW the motion check). Grid lift: short BL-SEQ. Wire boats: polylines rasterised to WebP at 2× display, scrolled as images (B051 §7). Image planes: Blender stills (BL-SEQ) for B048.
- **Not coverable by the fallback**: moving cameras with parallax in the void (B048 push, B050 orbit, B052 recede, B053 orbit, B071/B083–086 pulls) — the fallback there would be per-frame keys or image sequences, which breaks the 2-minute iteration rule. So TOOL-3DLINE is required from B048 on regardless (as B036 §4a-14 says).
- **Decision point (one route for B036–B047, never mixed across 269.812)**: taken by the orchestrator when B036-040 job 12 is about to start: TOOL-3DLINE if T1–T9 are integrated with a REVIEW PASS on `muse/section-zero-polish`; else the fallback for B036–B047 only, and a later migration = one JSON-M job per stretch with an identity check (the projected 2D lines and the 3D layer use the same formula, so the swap must be ≤0.5 px, AA-identical within 1 grey level).
- Recommendation: start T1 now; nothing in B036-040 waves A/B (assets, Blender) waits for it.

## 8. EXECUTION LIST
All rows touch **SHARED generic code** (`system/compiler/v2/player.js`, `live.js`, `tools/validate_scene.py`, `tools/scene_motion.py`, new `tools/port_3d_data.py`, new test scene). Serialized on one branch **`muse/sz-tool-3dline`**, lock **`player`** (+ `tools` for validator rows). One worker (FIX family) runs T1→T7 in order; REVIEW (different agent) runs §9; integrator merges ALONE (DISPATCH §2 rule 5). Category "TOOL" has no STATS median.

| # | category | objective / TASTE | exact target | depends on | files touched | shared? | estimate (STATS.md) | playbook |
|---|---|---|---|---|---|---|---|---|
| T1 | TOOL (player) | objective | Easing presets + `bezier` + `trapezoid` in player `EASE`/`sample()` (vector-valued keys allowed for 3D points); mirror in scene_motion.py | — | player.js, tools/scene_motion.py | SHARED FILE | no measurement | playbooks/COMMON.md (no TOOL playbook yet → write `playbooks/TOOL.md` from this job's log) |
| T2 | TOOL (player) | objective | `spaces` section + camera evaluator (perspective look-at / orbit / basis, affine), `project(space, point, G)` pure function, near clip; v1.1: q-driven cameras (`drive`), derived points (`mean`/`add`); v1.2: `interp: "log"` on any track + `zoomPan` (van Wijk ρ) camera option | T1 | player.js | SHARED FILE | no measurement | COMMON |
| T3 | TOOL (player) | objective | Node type `space3d`: prims line, polyline, arrow (triangle/cone heads), dashed, rightAngle, grid (fade rule, footprint, ripple), polylineSet (JSON asset), draw/opacity/scale tracks + signals, edge strokes, depth sort, width floor 1.5 px, DPR-aware canvas; v1.1: OKLab colour tracks, fills + glow on polyline sets, `cone3d` heads (end-on disc/ring), stagger, leaders, pivots; v1.2: `carry`, `solid` + `headOpacity` | T2 | player.js | SHARED FILE | no measurement | COMMON |
| T4 | TOOL (player) | objective | Generic node properties: `anchor` (point / `tip:` refs, offset, depth scale), `plane3d` (4-point homography), `clip3d` (polygon clip + feather + open track), `edgeFade` (px mask, composes with sweep); v1.1: `pose` index on `sequence`, sequence `mask` with `pose`; read-only `museFilm.geometry(t)` debug export | T2 | player.js | SHARED FILE | no measurement | COMMON |
| T5 | TOOL (player) | objective | `motionBlur` {shutter, samples}: sub-time supersampling in `space3d` and stacked copies for `plane3d` images, running-average weights | T3, T4 | player.js | SHARED FILE | no measurement | COMMON |
| T6 | TOOL (live) | objective | live.js: count JSON assets in load progress; optional `?mb=` cap of blur samples for live only | T5 | live.js | SHARED FILE | no measurement | COMMON |
| T7 | TOOL (validator) | objective | §5 checks 1–15 in validate_scene.py + projected-speed check in scene_motion.py | T3, T4 | tools/validate_scene.py, tools/scene_motion.py | SHARED FILE (lock tools) | no measurement | COMMON |
| T8 | TOOL (data) | objective | `tools/port_3d_data.py` (ast.literal_eval of tables, never exec) → `system/scenes/data/3d/*.json` from world.json, pins.json, identities.py, home_space.py, language_space.py, concept_map.py, with `data_from` sha256 and the reprojection report | T2 (for the check) | new tool + data JSON (no scene file touched) | used by B036–B086 | no measurement | COMMON |
| T9 | TOOL (test) | objective | Unit test scene `system/scenes/tests/space3d-test.json` (+ fragment-free): 1 orbit camera move, 13 rays from world.json data with draw-on + pulse, dashed guide, right-angle mark, grid sweeping to grazing angle, anchored plaque + depth halo, one plane3d image, one clip3d, one polylineSet in an affine scrolling group with edgeFade, one blurred fast pan; v1.1: a ray recolour (OKLab), a wire boat with a cabin fill fading in, an orbit ending exactly end-on to one arrow (cone3d), staggered draw-on, a leader to an anchored plaque, a mean-point arrow, a q-driven camera + sequence + sequence mask; v1.2: a log-space dolly (same move also keyed linear for comparison), a carried dashed copy that turns solid, labels near the safe-title edge; plus a JS projection golden table (20 points) | T1–T8 | new test files only | — | no measurement | COMMON |
| T9b | TOOL (probe) | objective | `tools/keepout_probe.py`: per frame, line pixels (from `museFilm.geometry(t)`) inside each label's glyph box + 0.35 cap padding → count + worst frame; used by REVIEW of B049/B055/B056+ labels | T4, T9 | new tool only | used by B046–B086 REVIEW | no measurement | COMMON |
| T9c | TOOL (probe) | objective | `tools/space_speed.py` (per-point px/frame, peak, rises/falls, CSV) + `tools/framing_probe.py` (90 % safe-title, edge-clipped rays), both via `museFilm.geometry(t)` in the browser (render slot, no screenshots) | T4, T9 | new tools only | used by every REVIEW with a camera move or framing check, B036–B086 | no measurement | COMMON |
| T14 | TOOL (player) | objective | v1.3 sphere + tree family: R36, R38, R41, R42, R48, R49 (seeded, deterministic, ≤3k segments) | T3, T4 | player.js, scene_motion.py | SHARED FILE | no measurement | COMMON |
| T15 | TOOL (player) | objective | v1.3 local spaces + highway + chain: R39, R40, R43, R44, R45, R46, R47 (perpendicular computed from tangent; wiggle as damped-spring key) | T14 | player.js, scene_motion.py | SHARED FILE | no measurement | COMMON |
| T16 | TOOL (validator) | objective | checks: R41 segment cap + seed present; R47 ≥0.5 s from pulses, ≤1 per stop; R43 wiggle ≤0.4 s; R40/R43 camera speed never 0 inside a path | T15 | tools/validate_scene.py | SHARED FILE (lock tools) | no measurement | COMMON |
| T17 | TOOL (test) | objective | test scene `space3d-arc-v4-test.json`: 600-dot sphere → reduce to 3; burst into a 3-level tree; one 2-junction highway with a wagon; one collapse-to-line; one ◆ burst | T15, T16 | new test scene | no | no measurement | COMMON |
| T10 | RND-R | objective | Renders for REVIEW: test scene 30 fps 1280×720 full (≈12 s) ×2 (identity), + B001–B035 identity ranges (see V2) through `render_slot.sh` | T9 | — (outputs in job folder, never /tmp) | render slot | 2:02 (n=18, IQR 1:06–5:34) per render; 6.9 s per s of video (n=6) | playbooks/RND-R.md |
| T11 | REVIEW | — | Run §9 exactly, write VER-T | T10 | VER doc | — | CHK 1:37 (n=37, IQR 1:01–3:51) per check × ~8 checks | playbooks/REVIEW.md |
| T12 | PUSH | — | push to `muse/sz-tool-3dline` (each T row commits there via `sz_job.py commit`) | T1–T9 | branch | — | 0:16 (n=7, IQR 0:12–0:30) per push | playbooks/PUSH-INTEGRATE.md |
| T13 | MERGE | — | integrator: `sz_job.py integrate muse/sz-tool-3dline --review T11`, alone, then live 412×915 check | T11 PASS | `muse/section-zero-polish` | one version step | PUSH 0:16 + live CHK 1:37 | playbooks/PUSH-INTEGRATE.md |

Parallelism: T8 (data port), T9b and T9c (probes, once T4's debug export exists) can run beside T3–T5 (different files, needs only T2's formula, which is fixed in this plan). Everything else is serial (one file). Measured total of the categories that have a median: T10 ≈ 4 renders × 2:02 = 8:08, T11 ≈ 8 × 1:37 = 12:56, T12/T13 ≈ 0:32 + 1:37 → **≈23:13 measured**, plus T1–T9 coding = **no measurement** (no TOOL category in STATS; the only FIX row, 17:40 n=1, is not this kind of work). Log each T row in TIMINGS as category TOOL so a median exists next time.

## 9. VERIFICATION LIST (REVIEW runs exactly this)
- **V1 validator**: `tools/validate_scene.py` on the live root (all fragments) and on the test scene: **0 errors / 0 warnings / 0 new drafts**; the new checks fire on a deliberately broken copy of the test scene (missing space, width 1 px, unknown ease, orbit with zero-speed mid key, label 10 px off-frame) — each must produce its ERROR/WARN (proves the checks run).
- **V2 identity (existing film unchanged)**: B001–B035 frames rendered from the branch vs the current live head at 5 sampled ranges (0–6 s, 60–66, 126–132, 186–192, 230–236 s; 5 fps PNG): md5 equal on every frame; audio (`--audio-only`) md5 equal.
- **V3 identity (new layer deterministic)**: test scene rendered twice (cold, separate browser launches): every PNG md5 equal (30 fps, all frames).
- **V4 projection accuracy**: the 13 world.json points through the `basis` camera vs the formula in workshop_geometry.py re-implemented in the test (Python, from the text): max error **≤0.5 px**; orbit-form equivalent ≤0.5 px.
- **V5 camera motion**: projected-speed check on the test orbit + pan: peak **≤6 px/frame** without blur, **≤8 px/frame** on the blurred pan; one rise + one fall in speed (no zero-speed frame inside the move); `trapezoid` profile constant speed ±2 % in its middle; `standard` ease matches CSS cubic-bezier(0.4,0,0.2,1) to ±0.001 at 101 samples.
- **V6 line AA + grid**: on a 2× crop of 3 consecutive 30 fps frames of the grid at grazing angle: no family drawn where projected spacing < 6 px (alpha 0 measured), no moiré/stripe crawl visible; every stroke's measured width ≥1.5 px (profile across the line, FWHM); graphics contrast ≥3:1 against the background (WCAG 1.4.11) for the test palette.
- **V7 anchors / halo / plane / clip**: anchored plaque centre stays within **≤0.5 px** of its projected point on every frame of the orbit; halo size ratio follows refDepth/depth within 2 %; plane3d corners within 1 px of projected corners; clip3d edge within 1 px of the projected polygon; edgeFade alpha ramp 0→1 over exactly the declared px.
- **V8 scroll**: polylineSet group scroll = exactly the keyed integer px/frame (cross-correlation), strokes ≥1.5 px, no aliasing crawl.
- **V9 motion blur**: blurred frames at rest are md5-equal to unblurred frames (blur only during motion); smear length ≈ speed × shutter/360 (±1 px).
- **V10 capture + review + live**: `review.py` proxy of the test scene renders through the warm server (and cold) without error; live page on the phone size **412×915** portrait loads the test scene (all assets incl. JSON), screenshots at 6 times show every element; landscape 915×412 also. Look at every screenshot.
- **V12 (v1.1) colour track**: ray recolour frames: colour at mid-move equals the OKLab midpoint of the two keys (ΔE2000 ≤ 2); no frame outside the keyed window changes colour; validator rejects a recolour that returns within 1 s.
- **V13 (v1.1) fill**: cabin fill opacity follows its keys (±0.02 measured on the fill area); fill sits under the strokes (stroke pixels unchanged where they overlap); glow deterministic (in V3 md5).
- **V14 (v1.1) end-on head**: on the orbit frames approaching end-on, the head's projected area changes smoothly (no frame-to-frame jump > 15 %), and at the exact end-on frame the head is a disc/ring of diameter 2·r·f/depth ± 1 px (never a line or nothing).
- **V15 (v1.1) q-drive, stagger, leader, derived point, keep-out**: camera, sequence index and mask index all read the same q on every frame (index = round(q·N) checked on 10 frames); staggered draw-on start offsets = k·step ± 1 frame; leader end within 0.5 px of the plaque attach point on every orbit frame; mean-point arrow tip = mean of the current tips (≤0.5 px); `keepout_probe.py` reports 0 on a clean test layout and > 0 on a deliberately overlapping one.
- **V16 (v1.2) log zoom + speed readout**: on the test dolly, ln(screen scale of a reference pair of points) vs eased time is linear within 1 % (log interp) where the linear-keyed copy is not; `space_speed.py` peak for the log version < linear version, and both agree with the validator's static estimate within 0.3 px/frame; B061-style numbers reproduced on the test (report the measured peak, target ≤6).
- **V17 (v1.2) carry + dash→solid**: on every frame of the carry the copy stays parallel to its source (angle ≤ 0.1°), its start lies on the source-start→origin segment (≤0.5 px) and its length = the keyed factor (≤0.5 px); during `solid` the dash period is constant and at 1 the pixels equal a plain solid line of the same style (md5 of a crop); head opacity follows its keys (±0.02).
- **V18 (v1.2) framing probe**: on a test layout with one label deliberately 10 px outside safe-title and one ray crossing the edge, `framing_probe.py` reports exactly those (frame numbers match); 0 on the clean layout.
- **V19 (v1.3) sphere/tree/reduce**: T17 rendered twice cold → md5 equal (deterministic seed); tree ≤3,000 segments (counter); burst: every dot ends on its branch node (≤0.5 px); reduce count follows its keys frame by frame.
- **V20 (v1.3) highway**: rider arrow angle to the local road tangent = 90° ± 1° on every frame (projected in 3D, then checked on screen with the camera); wiggle ≤0.4 s, one overshoot; camera speed along R40/R43 paths > 0 on every frame (`space_speed.py`), dip at junctions to 35–45 % of cruise.
- **V21 (v1.3) chain**: collapse-to-line: every point ends on the line (≤0.5 px) in one eased move; ◆ burst ≈0.6 s ±1 frame, ≥0.5 s from any pulse (validator fires on a broken copy).
- **V11 performance**: per-frame render time of the test scene in capture ≤ 1.5× a comparable B031–B035 frame (measured, RND-R per-second figure).

## 10. BEFORE / AFTER effectiveness measures
| Metric | How measured | BEFORE (now) | AFTER target |
|---|---|---|---|
| Player can draw a 3D line through a keyed camera | test scene V3/V4 | **no** (types: group, image, sequence, atlas, views, video, path, cord; cameras = 2D dolly x/y/scale only) | yes, ≤0.5 px vs world.json formula |
| Easing names available | player `EASE` | 3 (smooth, linear, hold) — STANDARDS §4 curves not expressible | 9 incl. bezier + trapezoid, ±0.001 vs CSS |
| Requirements R1–R20 covered | matrix §1 vs test scene | 0 / 20 | 20 / 20 exercised by the test scene |
| Max camera speed observable by the checker | scene_motion.py | not measured for camera/3D (only node tracks) | peak px/frame per move reported; ERROR > 6 (> 8 with blur) |
| Grid aliasing (lines in sub-6-px spacing) | V6 alpha probe | cut: stripes/moiré on the tray grid (B036 C19, B041 D8) | 0 families drawn below 6 px; widths ≥1.5 px |
| Identity of B001–B035 after the change | V2 md5 | — | 100 % frames + audio equal |
| Deterministic new layer | V3 md5 | — | 100 % equal |
| Wire boat sharpness | stroke profile at display size | ChatGPT PNGs 210×105, ~1 px soft lines | vector, ≥1.5 px crisp at any size |
| Arrowhead end-on | test orbit end-on frame | n/a now (ChatGPT's heads were 2D triangles that collapse end-on; B056 needs a ring) | disc/ring, smooth area change (V14) |
| Requirements covered incl. v1.1/v1.2 | matrix §1 (R1–R35) + REQS 19 items | 0 / 35; 19-item list not mapped | 35 / 35 exercised by the test scene; all 19 REQS mapped |
| Log-space zoom available | test dolly V16 | no (linear tracks only; B061 linear path 6.32 px/frame > cap) | log interp + van Wijk option; B061 flight measurable at ≈5.1 px/frame |
| Camera speed / framing evidence for REVIEW | probes | per-plan manual measurement (phase correlation on cut frames) | `space_speed.py` + `framing_probe.py` CSV per move, from the player itself |
| Stretches unblocked | plan dependencies | B046–B086 blocked on TOOL-3DLINE; B036–B047 on route decision | route decision possible; B048+ unblocked |

## 11. Risks
1. **Scope**: this is the largest single code change to the player so far (≈ +400–600 lines). Mitigation: rows T1–T5 each commit separately with the identity check V2 run after T1 (the only row touching shared behaviour: `sample()`).
2. **Determinism under `--disable-gpu`**: Canvas2D CPU raster is deterministic per binary; a Chromium update would change AA by ≤1 grey level for ALL frames (same for existing SVG paths). Identity is always compared within one binary.
3. **Motion-blur cost**: S = 8 sub-samples → ≈8× draw for blurred nodes only (B048 ≈6 s). On a 1.5-CPU VM that may push RND-R above its median there; use S = 6 if V11 fails, never in the live preview by default.
4. **Painter's sort artefacts** where long rays cross (no depth buffer): per-primitive mean depth can mis-order intersecting lines. Acceptable for thin lines; for crossings a plan can set `depthSort: false` + explicit order. Flag in VERIFY V7 contact sheet.
5. **clip-path feather** via SVG mask is the slowest CSS path; used only on the B048 glass for ≈2 s.
6. **Data port**: literal tables in ChatGPT's `.py` files might use expressions (`polar(...)`, comprehensions, e.g. `TARGET=` in language_space.py) that `ast.literal_eval` refuses. Rule: never exec; such values are recomputed by our own tool from the literal inputs, the formula re-implemented from reading the text, and marked "recomputed" in `data_from`.
7. **Phone performance (live)**: canvas re-draw per frame at phone DPR 2.6 is cheap for line counts here; the live player may cap blur samples (`?mb=`) — that is a preview-only difference, documented, never in capture.

## Changelog
- v1, 2026-12-10 22:50:19–22:54:52 EST, t3d-plan (TOOL-3DLINE planning worker): first version. Requirements from B036-040 v2, B041-045 v2, B046-050 v1 (image planes, orbit/pose camera, right-angle marks, grid plane, glass mask, motion blur for B048) and B051-055 v1 (polyline-set asset, scroll group + edge fade, depth-scaled halo); player/capture/validator code read; ChatGPT projection formula located in `workshop_geometry.py` (principal point 640, 247.146; f 4047.93) by reading text; Canvas2D route chosen; 13-row execution list, 11-check verification list, before/after table.
- v1.1, 2026-12-10 23:04:12–23:05:51 EST, t3d-plan: folded in B056-060 v1.1 §7 (per-line OKLab colour track R21, filled polygon on polyline sets R22, end-on cone3d head R23) and reconciled the 19-item `TOOL-3DLINE_REQS_B046-055.md` (new R24 q-drive for camera + sequence + mask, R25 sequence mask, R26 stagger, R27 leaders, R28 pulse pivots, R29 derived points, R30 keep-out probe; mapping table under §1). Rendering notes 17–26, schema examples, validator checks 9–13, execution rows T2/T3/T4/T7/T9 extended + new T9b, verification V12–V15, two before/after rows.
- v1.2, 2026-12-10 23:33:54–23:34:57 EST, t3d-plan: added R31 log-space zoom (`interp: "log"` on any track + van Wijk & Nuij 2003 `zoomPan` ρ = 1.42 option; B061-065 v2 §0.3), R32 per-point screen-speed readout (`tools/space_speed.py` via `museFilm.geometry`), R33 carry (translate + lengthen on one track; B061 §7(1), B071 X1), R34 dash→solid `solid` + `headOpacity` (B061 §7(2), B071 X2), R35 safe-title framing probe (SMPTE ST 2046-1 90 %; B071 X3); B061 §7 items 3–6 mapped to existing R's. Notes 27–31, schema example, validator 14–15, T2/T3/T7/T9 extended + new T9c, V16–V18, two before/after rows.
- v1.3, 2026-12-11 00:40 EST, J0037/03f3841a (P033): arc v4 FINAL needs folded in as R36–R49 (R37 retired, R41 = seeded tree replacing lattice, R43–R47 keep the ness-highway/chain numbers, R48 burst, R49 reduce); execution T14–T17; verification V19–V21. Re-dispatch of this tool is P032 (previous worker closed 00:30, silent 55 min).
