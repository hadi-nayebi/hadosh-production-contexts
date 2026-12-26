# World-placement audit, Units 1–6 (job J61, Dec 24, 2026)

**Rules:** Hadi, 15:18 and 15:21. Every object sits at its correct location in the 3D scene and only the camera moves. Words may turn to face the camera, but only their rotation changes; their position stays in the world. Camera-relative placement is allowed only briefly, while describing one place and moving to another.

**Method:** a read-only code audit of every build script and kit module behind the delivered or current versions. No Blender run and no frames were used; file:line references are given. Counts are by **object group** (one construct, which may build many objects).

**Sources read:**
- Units 1–4 base: `unit4-ravi-v2/work/project/opening/` (+`workshop/`). This is ChatGPT's build. Units 2/3/4 come from revision.py, transition.py and spatial.py.
- Ravi's change scripts: unit1-ravi-v5, unit2-ravi-v1, unit3-ravi-v3, unit4-ravi-v2.
- Unit 5 base: `unit5-ravi-v2/project/` (stage.py, memory.py, direction.py, meaning.py, wires7.py), plus `origin-grid/grammar/g3_build_u5v7.py` and `ab/ab_twoway.py` after J57.
- Unit 6 base: `unit6-ravi-v2/work/project/unit-06/` (build.py, models.py), plus `v5-prep/` after J57c.
- Kit: labels, arrows, origin_grid, motion and style.

**Root cause, film-wide.** The Units 5 and 6 base (`stage.py`) has a helper, `screen(x,y,z) = C + (L·(x−640)/F + U·(360−y)/F − B)·z`, which places an object at a **pixel position, z units in front of the lens, re-placed on every frame**. `face/label/card/inkline/photo` all go through it. `point/light/sphere` sizes use `depth/F`, so they keep a constant pixel size. This is the "put it in front of the camera" shortcut, and Units 5–6 use it heavily. Units 1–4 mostly build real world objects. The exceptions there are the photos, one compensated map and a few labels.

Verdicts: **OK-world**, **OK-text** (rotation only, position in the world), **OK-transition** (deliberate, brief, while describing or moving), **VIOLATION** (a shortcut; the correct world placement is given).

---
## Unit 1 (LOCKED: audit only)
| # | Object (class) | Where | What it does | Verdict |
|---|---|---|---|---|
| 1 | Book, words flying from the book (words) | workshop/book.py, choreography.py; unit1-ravi-v5/scripts/apply_v5.py:63–95 | true world ballistic arcs from the book page to world contact spots; gravity raised until the arc rises 80 px on screen (a parameter choice; the path is world physics) | OK-world |
| 2 | CRT numbers and pencil echo strokes (numbers/lines) | choreography.py:92–103 | curves parented to the CRT display ("screen coordinates" means the CRT face, which is a world object) | OK-world |
| 3 | Workshop set + LANGUAGE MODELS sign (sign) | workshop/, kit/build_workshop_set.py | static world geometry | OK-world |
| 4 | Labels / numbers landing on the bench (text) | apply_v5.py | world contact spots | OK-world |
**Unit 1: 4 OK-world, 0 violations.**

## Unit 2 (LOCKED: audit only)
| # | Object | Where | Verdict |
|---|---|---|---|
| 1 | Number line, cards, engraving (axes/text) | opening/revision.py (no camera reads) | OK-world |
| 2 | Paper boats / prints on arcs, cord to counter (boats/prints) | revision.py:135, 203 | OK-world |
| 3 | Ravi v1 fixes | unit2-ravi-v1/scripts/apply_u2v1.py:82 (w2c used only to measure) | OK-world |
**Unit 2: 3 OK-world, 0 violations.** (revision.py imports only `stage`. It does not use plane.py's follow_lens, the snapshot or exposure.)

## Unit 3 (not locked)
| # | Object (class) | Where | What it does | Verdict / world replacement |
|---|---|---|---|---|
| 1 | Size/history grid on the plane (grid/axes) | opening/plane.py:23–41 `grid()` | world boxes on the tray | OK-world |
| 2 | **Canoe, kayak, speedboat, houseboat, hovercraft positions** (boats, pins, vectors) | opening/maproom.py:6–15, 108 `radial()`; README: "compensates for camera tilt so the two arrows have the same apparent length" | world XY are *distorted* by inverting the 30° camera's projection so the arrows look equal from one pose; the true world lengths differ | **VIOLATION.** Use the boats' true data coordinates (equal world length where the story says equal). Remove `radial()`: XY = angle·length on the plane. The camera framing shows it. |
| 3 | Name tags on the plane (text) | plane.py:9–21 `follow_lens`, 42–57 | tilt keyed to the camera's x-rotation (rotation only); positions are world keys (home → plane rim during the 30° view) | OK-text (the rim position is world; timed with the camera move) |
| 4 | Tray tags (placement.py:53), [8, −5] pair (transition.py:41) (text) | follow_lens, rotation only | | OK-text |
| 5 | Ravi label nudges (text) | unit3-ravi-v3/scripts/apply_labels_v3.py:257–276 | a screen-pixel nudge solved once at one frame, written as a constant world delta | OK-text (the world offset holds; the clearance is only proven from that frame) |
| 6 | B033 viewfinder corners + flash (camera effect) | plane.py:110–125, parented to the camera; called maproom.py:212 / plane.py:253 at peak 2976 | the camera's own shutter, ~20 frames (2956–2976) + 6-frame flash | OK-transition (it *is* the camera; brief) |
| 7 | **B033 photograph print** (photo) | opening/exposure.py:35–47, parented to the camera at depth 4, pixel box at (160, 102) | the print is pinned to the lens and held | **VIOLATION.** Make the print a world object: lay it on the bench/tray rim (or pin it on the board beside the plane) at a fixed world spot with a world size (256×144 px at the shot ≈ fixed world W×H). The camera reframes to show it. *Composition: Hadi's call.* |
| 8 | Arrows (kit upgrade) (vectors) | kit/arrows.py:620–735 (`perspective_factor`, `view_fit_head_length`, `MIN_SHAFT_PX`, `bake_base_cap`) | head length and shaft radius re-scaled **per frame from the camera** (perspective exaggeration + pixel floors) | **VIOLATION (size).** Built to Hadi's Dec 23 arrow standard (heads readable, end-on ≥14 px), so it needs his call. World replacement: a fixed world head/shaft size from the arrow's length class; real perspective alone makes toward-camera arrows thicker. |
**Unit 3: 1 OK-world, 3 OK-text, 1 OK-transition, 3 VIOLATIONS** (map compensation, photo print, arrow sizing).

## Unit 4 (not locked)
| # | Object (class) | Where | What it does | Verdict / replacement |
|---|---|---|---|---|
| 1 | Grid lattice v4c (grid) | unit4 opening/lattice.py, plane.grid(); J56 audit | world object, lift keyed in world z | OK-world |
| 2 | Lifted fleet arrows / pins (vectors) | opening/spatial.py:45 ("the world is held still as the camera travels") | world | OK-world (sizes: see #9) |
| 3 | **Speedboat word lanes** (text) | spatial.py:256–282 `reserve_lanes` | `delta_location` keyed **every frame** from pixel offsets × depth through the camera basis | **VIOLATION (text position, low).** Keep a world offset from its own tip along the plane's world axes (one fixed clearance path in world space); the word may still turn to face the camera. |
| 4 | **Patrol cutter + purpose examples "in front of the map"** (boats) | opening/purpose.py:4–30 `placed(x,y,depth)`: pulled toward the camera by depth 1.55 and scaled by (1 − depth/DIST) so it looks as if it sits on the map | the boat is floated toward the lens and shrunk to fake its map position | **VIOLATION.** Put the cutter at its true map coordinate (x, y) on the plane at its speed height, at world scale. Use (x, y) without `placed()`. |
| 5 | B045 coordinate register (readout/text) | purpose.py:65–80, at `placed(0,−1.431,2.18)`, frames 1315–1848, carried out "with the camera" into the computer | a readout while describing the three values, then a transition into B048 | OK-transition (1315–1848). Flag: during the static hold it is a camera-depth construct; if Hadi wants it in the world, stand it on the plane rim. |
| 6 | [6, 2, 9] coordinate badge (text) | opening/volume.py:58–63 | world location keys, rotation tilt | OK-text |
| 7 | B040 viewfinder + flash (camera effect) | plane.py:110–125, snapshot at 704 (spatial.py:254 / volume.py:118) | shutter ~684–704 | OK-transition |
| 8 | **B040 photograph print** (photo) | exposure.py:35–47, parented to the camera | the print is pinned to the lens | **VIOLATION**, same replacement as Unit 3 #7 (Hadi's call on placement) |
| 9 | Arrows (kit upgrade) (vectors) | kit/arrows.py (as in Unit 3 #8) | per-frame camera sizing | **VIOLATION (size)**, Hadi's call |
| 10 | B048 CRT entry (camera transition) | opening/portal.py:60–115: projection plane co-registered in camera space, focus scale by depth | the deliberate move into the computer at the end of the unit | OK-transition (last ≥49 frames) |
| 11 | SIZE / EARLIER / RECENT tags, Ravi nudges (text) | plane.py follow_lens; unit4-ravi-v2/scripts/u4_labels.py:142–147 (one-frame pixel nudge → constant world delta) | | OK-text |
**Unit 4: 2 OK-world, 2 OK-text (#6, #11), 3 OK-transition, 4 VIOLATIONS** (word lanes, cutter/purpose examples, photo print, arrow sizing).

## Unit 5 (not locked; v7 scripts after J57)
| # | Object (class) | Where | What it does | Verdict / replacement |
|---|---|---|---|---|
| 1 | Grids C1–C3, A1/A2, landed (grids) | g3_build_u5v7.py:152–165; ab_twoway.py:107–108 | J57: FAR/O with g.AX and world L; asserts in the script | OK-world (*fixed in the scripts, unproven until bake/J60*) |
| 2 | **Event B grid origin** (grid) | g3:79–85, ab:99–105 `fork_from_hearth(camera position, hearth)` (origin-grid/prep/u5geom.py:21–26) | frozen once, but computed as the point on FAR→O that **the screen-pinned hearth sits over, seen from the f1744 camera** | **VIOLATION.** Proposal: B = W(O). Base direction.py:49 `joint()` returns O for LOCAL ≤ t ≤ RETURN (the local bend). If B's span (1744–2019, pulse "local" 1769) lies inside that interval, the fork *is* the local origin. Otherwise use B = W(FAR) + d_B·(W(O) − W(FAR)), with d_B one fixed value chosen from the bend story (written in the spec, no camera), and the visible joint dot (#4) drawn at the same world point. Verify by reading `joint(t)` over 1744–2019 from the base timing. |
| 3 | **Bend joint position** (dot/fork) | unit5 project/direction.py:44–55 `joint()` | outside the local hold, the joint's place on FAR–O comes from an **interpolated screen-x pixel path** inverted through the camera | **VIOLATION.** Key the fork as a world parameter d(t) along FAR→O (ease in time), independent of the camera. |
| 4 | **Joint "light" spheres + "Distant \| hearth"** (dots) | direction.py:119–125 `light()`; memory.py:232–236 | sphere drawn at the *projection* of the world point but **0.81 units in front of the lens**, radius × depth/F (constant pixels, no parallax) | **VIOLATION.** A world sphere at the world point (joint / FAR / O) with a world radius; real perspective. A min-pixel floor only as a rendering limit if Hadi keeps one. |
| 5 | **Pins, shafts, heads, the 13 boat vectors** (vectors/pins) | memory.py:195–212 | head ray = `p − screen(project(root)…)`: **the head points along a screen-derived direction**, not the shaft; radius/head/pin sizes = max(floor, pix×k), i.e. pixel-constant | **VIOLATION.** Head direction = world (tip − origin).normalized(); world sizes per arrow class (same as kit fix). |
| 6 | Axis words, porcelain boat tags (text) | memory.py:159, 168–169 `label/card` | **pinned at pixel x,y, 0.83–0.92 in front of the lens** | **VIOLATION (text position, low).** Anchor each tag at a world point (its tip + fixed world offset) and let it face the camera (rotation only, world size). |
| 7 | **Leader lines / ink underlines** (lines) | memory.py:103, 112, 167 `inkline` | screen-space strokes at z = 1.10 | **VIOLATION.** World rods from the tag's world anchor to the tip. |
| 8 | **Photos and rails** (photo) | memory.py:60–70 `photo()/face()`; stage.py:150 | prints pinned at pixel positions, depth 15 | **VIOLATION.** World prints at a fixed place (Hadi's call, same as Units 3/4). |
| 9 | **Fleet in passage** (boats) | wires7.py:95–110 `pos=screen(x,y,1.4)` | the boat models **ride 1.4 units in front of the lens** at pixel positions | **VIOLATION.** Put the boats at their world coordinates and move them along world paths; the camera tracks them. |
| 10 | "boatness" word study keystone (text card) | meaning.py:30–50 "fixed camera-space pose" | a title card for the word-study beat (COINAGE → RETURN) | OK-transition (the describing beat). Frames are in CUES; confirm with the timemap. |
| 11 | Dashed straight / curved lines, glow run (lines) | g3:220–260 (from world shaft ends), glow along shafts | world | OK-world |
| 12 | Landed dashed axes (axes) | g3:180–213 (J57: through O along g.AX) | world | OK-world. **But they do not match Unit 6 f1 (see Unit 6 #2).** |
| 13 | Camera framing `camera(target + pixel offset·d/F)` | direction.py:111, memory.py:25/38 | moves the camera so a target lands at a pixel | OK (camera, not an object) |
**Unit 5: 3 OK-world object groups (#1, #11, #12; #13 is the camera, not counted), 1 OK-transition, 8 VIOLATIONS** (B origin, joint, dots, vectors, tags, leaders, photos, fleet).

## Unit 6 (not locked; v5-prep after J57c)
| # | Object (class) | Where | What it does | Verdict / replacement |
|---|---|---|---|---|
| 1 | #14 boat-map grid (grid) | v5-prep/u6_grid_frames.py:55–74 | J57c: Unit 5's O/g.AX through the join map, world L | OK-world (*unproven until J40*) |
| 2 | **#14 dashed axes "Axis j i"** (axes) | unit-06/build.py:246 `inkline(..., x+dx*.063 ...)` | **screen strokes** at pixel x,y | **VIOLATION.** World dashed rods through O along g.AX, identical to Unit 5 v7's landed axes (g3:180–213), so the 5→6 join matches. As things stand, Unit 5 v7 (world) ≠ Unit 6 f1 (screen): a **join mismatch**. |
| 3 | **Home pins + homes (12) and House mean point** (pins/boats) | build.py:357–376: `offsets = endq @ (dx·4.6/F, −dy·4.6/F, 0)` from pixel `placements` | the house map is laid in the **end camera's image plane**, scaled from pixels | **VIOLATION.** Place the 12 homes from real house-map data (or a fixed world layout on a named plane through House mean), sized in world units. |
| 4 | #17 house grid axes (grid) | u6_grid_frames.py:76–96 | J57c: world fit to the home pins, **but the pins (#3) sit in the end-camera image plane**, so the grid plane = the camera plane | **VIOLATION, inherited.** Fixed when #3 is fixed; refit to the world home layout. |
| 5 | **House arrowheads + fleet arrowheads** (vectors) | build.py:81–82 (normal lerped toward a screen-derived direction), 168 (normal = p − screen(project(O1)…)) | heads turned toward a camera-derived direction | **VIOLATION.** Head along world (end − start); world sizes. |
| 6 | **Points / dots** (dots) | build.py:68–71 `point()`: u = r·depth/F | constant pixel size | **VIOLATION (size).** World radius. |
| 7 | **Fleet vessel models** (boats) | models.py:66–73 `put(..., screen(x,y,1.4) ...)` | boats **1.4 units in front of the lens** at pixel x,y | **VIOLATION.** World positions and paths. |
| 8 | Labels: Follow houseboat/cutter, Use n, Voyage, Boatness, Role (text) | build.py:93, 240, 256–298 | pinned at pixel x,y | **VIOLATION (text position, low).** World anchors + face the camera. |
| 9 | **Traces, arcs, leaders, pointer** (lines) | build.py:92, 259, 262, 278, 288, 299 | screen strokes | **VIOLATION.** World curves/rods between world anchors. |
| 10 | Speed drum (rim/housing/well/glaze/lamps/engraved words) (readout) | build.py:200–232: `centerpoint=screen(x, y + radius·sin θ, z)` | a HUD instrument pinned before the lens | **VIOLATION (readout, low; Hadi's call).** A world instrument (e.g. on the bench or beside the house) or OK-transition if it only appears while describing a move. |
| 11 | Camera sweep around the real houseboat step | build.py:38–67 | camera move | OK (camera) |
**Unit 6: 1 OK-world, 9 VIOLATIONS** (#2–#10).

## Kit (shared; counted inside the units above)
- labels.py:195–240: px_per_unit sets a **constant** world text size once per shot. OK-text (the size is fixed in the world).
- origin_grid.py:438–450, 679–729: line half-width = px·depth/F, masks in screen alpha. OK only as rendering (FIX-SPEC #7); never origin, axes or L.
- motion.py:30–55: world ballistic path, gravity chosen from screen rise. OK-world.
- arrows.py:547–735: per-frame camera-derived head/shaft scale. VIOLATION (size) wherever it is applied (Units 3–6). **Needs Hadi's call**, because it implements his Dec 23 arrow standard.

---
## Counts (object groups)
| Unit | OK-world | OK-text | OK-transition | VIOLATION |
|---|---|---|---|---|
| 1 (locked) | 4 | 0 | 0 | 0 |
| 2 (locked) | 3 | 0 | 0 | 0 |
| 3 | 1 | 3 | 1 | 3 |
| 4 | 2 | 2 | 3 | 4 |
| 5 | 3 | 0 | 1 | 8 |
| 6 | 1 | 0 | 0 | 9 |
| **Total** | **14** | **5** | **5** | **24** |

Violations by class: grids 2 (U5 B origin, U6 #17 inherited) · axes 1 (U6 dashed) · vectors/arrows 5 (U3 size, U4 size, U5 heads, U6 heads, U3 map compensation counted under boats) · dots 3 (U5 joint position, U5 spheres, U6 points) · boats 4 (U3 map positions, U4 cutter, U5 fleet, U6 fleet) · pins 1 (U6 homes) · photos 3 (U3, U4, U5) · text position 4 (U4 lanes, U5 tags, U6 labels, U6 drum) · lines/leaders 2 (U5, U6). Rings/pulses and glow runs: none found camera-placed (grid pulses come from the world grid spec; the glow runs along world shafts).

## Priority (what Hadi will see move wrongly)
1. **Unit 5 → 6 join:** U6 #2 dashed axes (screen) vs U5 v7 landed axes (world); U6 #3/#4 house map in the camera plane. This blocks a clean join and #17.
2. **Unit 5 look-back:** #2 B origin, #3 joint, #4 dots, #5 head directions all move with the camera during the 90° turn. Same failure type as the grid.
3. **Boats placed for the camera:** U5 fleet, U6 fleet, U4 cutter, U3 map compensation.
4. **Hadi's calls** (they change composition or a standard he set): photo prints in the world (U3/U4/U5), arrow per-frame sizing (his Dec 23 standard), U6 speed drum, text positions (low).

## Limits of this audit
- Code reading only. Object counts are per construct, not per Blender object.
- The Units 5/6 bases re-place objects every frame through `stage.py`. Any object built with `screen()/face()/label()/card()/inkline()/photo()` is camera-pinned; I listed every call site I found in the files named. The `check*.py`/`test*.py`/`verify*.py`/`probe*.py` scripts only measure and were excluded.
- Not checked in this pass: the Unit 5 base `film.py`/`clean_scene.py`, and `unit6-ravi-v2/work/project/unit-05/` (an older Unit 5 copy) and `backdrop.py`. Their screen()/camera reads are not in the delivered build path as far as `build.py` imports show. J60 can confirm by reading the baked .blend objects whose transforms follow the camera (a parent or per-frame keys that correlate with the camera).
