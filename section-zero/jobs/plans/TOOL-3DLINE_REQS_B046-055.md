# TOOL-3DLINE requirements collected from B046-050 v2 + B051-055 v2

Collected by r046-wrk (cross-plan reviewer), 2026-12-10. This is input for the TOOL-3DLINE worker, not a plan. Everything must be generic and JSON-driven, with coordinates copied from ChatGPT files as DATA (`pins.json`, `workshop/world.json`, `computer/world.json`, `entry.py` numbers, `fleet.py` spec table). Never run ChatGPT scripts.

| # | Primitive / feature | Needed by | Notes |
|---|---|---|---|
| 1 | 3D line segment + arrowhead, per-line colour, optional 1 px dark edge, stroke width in px at 720p (min 1.5, rays ≥ 4) with analytic AA | B047 axes, B049–B055 rays | Same look whichever route draws it (no pop at a route boundary) |
| 2 | Draw-on (length 0→1) with easing + per-item stagger | B047 axes/marks, B049 lift | 67 ms stagger default |
| 3 | Per-line opacity track (dims 35 % / 60 %) | B047, B055 | Contrast ≥ 3:1 must still hold after dim |
| 4 | Right-angle mark primitive (small L in a plane at a point) | B047 | 3 marks: xy, yz, zx |
| 5 | Grid plane with AA rule (lines ≥ 1.5 px; each family fades to 0 below 6 px projected spacing; finite extent) | B049–B051 plane | B036-040 C19 rule |
| 6 | Per-point world keyframes (tips move in z, staggered) | B050 lift | 30 ms stagger |
| 7 | Movable origin with locked tips: shafts re-drawn from a moving origin each frame | B052 recede | Tips must move 0 px |
| 8 | Halo/glow sprite whose scale follows perspective depth (size ∝ 1/distance) | B052 | |
| 9 | JSON camera: pose keys (eye, target, up, fov), orbit between poses, standard easings, no speed-zero mid-keys | B050 orbit, B053 orbit (+ framing growth) | Validator speed-zero check must cover it |
| 10 | Nodal-yaw + dolly path driven by ONE parameter q(t), able to drive several layers incl. an image-sequence index | B048 | Trapezoid 25 % ramps; frames uniform in q |
| 11 | Image-plane primitive (image on a 3D plane under the camera projection) | B048 room wall + ground | `room-extension.jpg`, window plate, tabletop |
| 12 | Mask layer from an image sequence (void visible only through the CRT glass until the pass-through) | B048 | Glass-mask pass from BL-SEQ, indexed by q |
| 13 | Anchor to a projected point (node follows a 3D point: plaques at axis ends, labels at tips) + a line-endpoint anchor for 1 px leaders | B047–B055 | One shared transform with the line |
| 14 | Scale pulse on line geometry/groups (`add` on a scale track; pivot = arrowhead/tip for tips, centre for plaques) | all pulses B046–B055 | +10 %, 0.15/0.20 s, no colour change |
| 15 | Polyline-set asset type (wire boats as polylines in boat-local 3D units) drawn in a screen-space group with a fixed oblique projection (ChatGPT fleet constants as data: per unit x → (+32, −5) px, y → (+13, +11) px, z → (0, −30) px at 210-px scale) | B053+ wire fleet | Stroke 1.5–2 px, per-boat colour |
| 16 | Linear scroll track at integer px/frame + horizontal alpha edge mask (96 px ramps) on a group | B053 procession | Continues across stretch boundary |
| 17 | Derived/average arrow from data (pale, thicker style) | B055 | Endpoint precomputed as data is acceptable |
| 18 | Keep-out measurement hook: report whether any line pixel falls inside a label's glyph box + 0.35 cap padding (for VERIFY) | B049 houseboat label, B055 boatness | Decides plate vs no plate (STANDARDS §6) |
| 19 | Determinism: identity renders pixel-identical from JSON alone | all | REVIEW item 2 |

Fallback if TOOL-3DLINE is late: same data rasterised to transparent WebP at 2× display (B036-040 resolution rule) / projected 2D keys; one route decision by the orchestrator; never two routes for one ray across a boundary.
