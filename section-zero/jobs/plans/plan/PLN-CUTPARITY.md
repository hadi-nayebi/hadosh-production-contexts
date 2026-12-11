# PLN-CUTPARITY — rebuild B036 → end so it matches ChatGPT's cut, then improves on it

Job J0240 (OBSERVE+PLAN), 2026-12-11 09:02–09:30 EST. Trigger: Hadi 08:59–09:02. From B036 on, our build has no camera move, never enters the computer, and is a flat 2D stage where the cut is 3D. The order is to delete it from live and rebuild from ChatGPT's original assets.
Reference cut: `polish/review-cut-2e35928.mp4` (12:16.03, 1280×720/30). No video edits were made in this job.

## 0. Evidence: side by side at the same beat

Sheets put live 8698a86 (left) next to the cut (right), at 60% through each beat, aligned by beat ID. There are 63 beats, 8 per sheet:
`plans/jobs/J0240-cmp/cmp_01.jpg … cmp_08.jpg`. The cut-only contact sheets are `cut_sheet.jpg` (200–290 s), `cut_sheet2.jpg` (300–680 s) and `cut_sheet3.jpg` (520–733 s).
Caveat: `review/final_clock.json` is the review clock, which runs 748.8 s against the master's 736.0 s. So for B083 onward the cut column on the sheets can be up to about 12 s off, and the content mapping in §1 was set by eye from the contact sheets instead.

What the sheets show:
| Range (our IDs) | Ours on live now | The cut |
|---|---|---|
| B036–B040 | Flat top-down tray; plaques; 2D lines; no camera move | The camera **drops from top-down to a low angle across the table**. The tray recedes, the windows blur behind. Ceramic 3D speedboat/houseboat, tags `[6, 2, …]`→`[6,2,3]`, a vertical **SPEED** axis rising toward the windows, the speedboat lifting, then a **3D 13-ray map floating above the tray** in teal/brown shafts with cones. Snapshot prints bottom-left |
| B041–B047 | Low angle exists, but thin brown 2D lines, big plaque labels, no ceramic cabin light | Same 3D map: teal shafts with cones, small chip labels, houseboat ceramic, `[size, history, speed]` → `[size, history, speed, ?]` tag |
| B048–B077 | **Rough cards (workshop room + text)**. No picture at all | **B048: the camera pushes into the CRT** (dark screen, a single dot). B049–B050: the workshop photographs as film-strip prints in a dark void. From B051, **the void**: glowing coloured 3D arrows (pink/violet/teal/yellow/green) from a glowing origin; origin move; side view; boatness mean bundle with **wireframe boats** above; purpose groups Patrol/Sport/Transport/Staying aboard; houseboat step → house; house cluster with **ceramic timber cabin / stone manor**, floor-area/age/material axes; wood/brick/stone; pull back to concept means with translucent local fans (house, boatness) |
| B078–B082d | Beige stage, brown arrows, dotted ball | Void concept-space radial (wood, brick, house, speed, boatness, size, transport, age, location, sport, stone, patrol) with fans. Category grouping "Found in nature / Things we make / Properties" |
| B083–B086e | Beige stage, two glass sheets | **12-language radial** (Swahili…Arabic), each with a translucent fan. Zoom on the English/Spanish fans, boat→barco |
| B087–B092b | Beige stage, brown chips | **Dictionary panel** (dark-olive card: "boat / A vessel made to travel on water" with a word-glyph icon under each word) beside a **translucent fan with a yellow boatness arrow**. "boat" + "ness" token glyphs. "the concept of boatness" |
| B093–B094d | Beige | Panel "a vessel made to **store** water", pink **container** arrow on the fan. Text calculator |
| B094e–j | Rough cards | (new; no cut equivalent) |
| B095–B099 | Rough cards | Sentence panels: "The boat crossed the lake" with glyphs, "before dawn to bring the keeper home", lantern, "Home along the coast / up the river", next to the fan |
| B102–B107 | Rough cards | Void concept space + **House neighbourhood / Boat neighbourhood 3-axis insets**, houseboat / wooden boat, "12,288 dimensions — Largest GPT-3" |
| B108–B109 | Rough cards (P089 built on a branch, beige) | **The pull back out of the CRT**: the workshop room with the CRT showing the radial, out of the window to a **low-poly 3D river with a wooden boat** (exterior + river ambience) |

Verdict: every stretch from B036 to the end is below the cut. P069/P070 (B036–B045), the slates, P077–P083/P089 beige builds and Noema's P071–P076 all fail the cut floor. Per the new AGENTS rule, no fix job polishes them any further.

## 1. Cut map by beat (our IDs; times are cut seconds)

| Our beats | Cut s (approx) | Camera | Look / objects | Motion |
|---|---|---|---|---|
| B036 | 238–244 | Eased drop from the overhead tray to a low 3/4 angle (≈25° above the table), dolly toward the window side | Tray grid, History/Size inked on the tray in perspective, ceramic speedboat + houseboat, tags `[6, 2, …]` | One continuous camera move; tray labels foreshorten with the tray |
| B037–B038 | 244–260 | Holds low; slight push and tilt up | Vertical SPEED axis (dotted guide → arrow), speedboat rises on its arrow, footprint ring stays on the tray, `[6,2,3]` | Rise on "rise"; mark stays put |
| B039–B040 | 260–268 | Slow tilt up as the map lifts above the tray | The 13 rays in 3D (world.json points), teal shafts + cones, chip labels; two prints slide in bottom-left | Rays grow out from the origin |
| B041–B047 | 268–300 | Nearly locked; small drift | Houseboat+cutter highlighted green, other rays dim; houseboat ceramic cabin; `[size, history, speed, ?]` tag | Dim/highlight, tag typing |
| B048 | 301–308 | **Dolly into the CRT screen** (computer at right of the table, screen fills the frame) | CRT (crt.blend / mesh.npz), dark screen, one glowing dot | Continuous push; the screen edge passes the frame |
| B049–B050 | 308–325 | Fixed | Film-strip prints of Radial-map-snapshot / Radial-3D-snapshot in the void; coloured chips | Print slides in, then the 3D print |
| B051–B056 | 325–363 | Slow orbit around the glowing origin | Coloured glowing arrows (13 boats); origin move; side view; mean = boatness long bundle; 5 wireframe boats above (fleet PNGs) | Orbit, then a slide to the side view; bundle lines up |
| B057–B066 | 363–435 | Orbit plus regroup | Purpose groups with column lists (Patrol/Sport/Transport/Staying aboard); houseboat step → house; house cluster: ceramic timber cabin "48 sq m, 75 yr", stone manor "284 sq m, 135 yr", floor-area axis | Regroup with name dissolve; step copy slides to the origin; zoom into the house tip |
| B067–B077 | 435–513 | Pull back, re-orbit | Material dots wood/brick/stone, age/material-cost axes; pull back to patrol/sport/transport/house/boatness rays; concept radial with translucent fans | Pull back; fans open |
| B078–B082d | 513–550 | Slow turn | Full concept radial of 12 (wood…patrol), category groups "Found in nature / Things we make / Properties" | Rays regroup |
| B083–B086e | 550–575 | Fly to the English fan, then Spanish | 12-language radial with fans; boat/barco | Camera flight between fans |
| B087–B092b | 575–625 | Fixed 2D panel + 3D fan at right | Dictionary card, glyph icons, token split boat/ness, "the concept of boatness" | Glyphs light word by word; the arrow swings |
| B093–B094d | 625–640 | Same | "store water", pink container arrow | Arrow swing |
| B095–B099 | 640–690 | Same | Sentence panels + fan | Line by line |
| B102–B107 | 690–720 | Pull back | Concept radial + neighbourhood insets, "12,288 dimensions" | Insets pop in with leaders |
| B108–B109 | 720–736 | **Pull out of the CRT into the room, then out of the window** | Workshop room (low-poly), CRT showing the radial, window, river exterior, wooden boat | One long eased pull |

## 2. ChatGPT's source packages: what exists per stretch (`~/workspace/section-zero/assets-intake/`)

The 3D in the cut came from **Blender files + Python renderers drawing from JSON geometry**. The geometry and art are reusable assets/data. The renderers are recipes to port into our JSON (read as text, never run).
| Stretch | Editable sources found | Cut-only (must remake) |
|---|---|---|
| B036–B040 3D lift | `spatial/`, `glaze/`, `flower/scene/`: speedboat.blend, houseboat.blend, **19 hull-view PNGs per vessel** (`houseboat00–18.png`, speedboat), `registration.json` (origin + pins), `guide.png`, `photo.png`, `opening.png`, `outline.npy`; `spatial/yacht.blend` + `yacht.png`; `glaze/fonts/NotoSans-Bold.ttf`; `workshop/stage.jpg`, `room-extension.jpg` (3400×1070); `entry/world.json` (**eye/right/up/view/f + origin + 13 lifted 3D points**); `pair/beat40.json`, `beat41.json`, `projected-pair.json`, `visual41.json` | Camera-drop path (we key it in JSON); `[6,2,3]` tags (typeset) |
| B041–B047 | `pair/` (Beats 40–41 data), `voidblend/Purpose-and-cottage.blend` + `src/Vessel-plot.blend`, `voidblend/beats.json`; `computer/ceramics/houseboat.png` | `[size,history,speed,?]` tag |
| B048 enter CRT | `workshop/crt.blend`, `workshop/mesh.npz` + `raster.cpp` (low-poly workshop mesh), `grounded/assets/mesh.npz`, `stage.jpg`, `entry/Computer-void-start.png` | — |
| B049–B050 prints | `radial/Radial-map-snapshot.png`, `computer/Radial-3D-snapshot.png`, `radial/pins.json` | Film-strip frame (simple asset) |
| B051–B079a void | `computer/world.json`, `pins.json`, `projected-pair.json`; `computer/fleet/*.png` (**15 wireframe boats**); `computer/ceramics/` (cruise-ship, houseboat, stone-manor, timber-cabin); recipes `reveal.py`, `concept_map.py`, `home_space.py`, `purpose_return.py`, `identities.py` (palette), `local_surface.py` (fans), `direction_details.py`; `computer/review-word-timing.json` | Glow style (player feature) |
| B080–B086e languages | `computer/language_space.py` (12 languages, layout recipe), `overlay/language_space.py` | — |
| B087–B099 panels | `overlay/text_calculator.py`, `continue_direction.py`, `calculator-beats.json`, `text-calculator-plan.md`; glyph look in `language_space.py` | Glyph icons (typeset/drawn by us) |
| B102–B107 | `grounded/conceptual_scenes.py`, `prior_scenes.py`, `vector_art.py`, `assets/established-concept-map.png` | Inset panels (typeset) |
| B108–B109 exit | `grounded/grounded_exit.py`, `assets/void_scene.py`, `mesh.npz`, `river-exterior.jpg`, `river-ambience.mp3`, `room-extension.jpg`, `stage.jpg`, `world.json`; `workshop/ending.py`, `ending-cues.json`, `crt.blend` | — |

Opening the Blender files: only with auto-run disabled; render new stills/sequences with our own scripts.

## 3. Player (generic) additions needed first: one TOOL job, about 40 min
The `space3d` layer already has perspective cameras, orbit/lookat, arrows with cone3d heads, fills, leaders and polylineSets. It lacks:
1. **Glow stroke style** (additive `lighter` composite + blur halo) and a **glowing origin dot**: the void look.
2. **`sprite` prim**: an image billboard at a 3D point, scaled by depth, with an optional **view-atlas** that picks one of N hull views by camera azimuth (the 19 hull renders). This gives ceramic boats that turn correctly while the camera drops.
3. **`fan` prim**: a translucent triangle fan from a tip toward several points (the cut's local fans), with an edge glow.
4. Void background: a radial-gradient node. This may already be possible with an image asset; if so, no code.
All four are generic, none is video-specific. Identity renders are re-proved afterwards.

## 4. Stretch list: rebuild order, sizes, and who builds what
Rule for every stretch (AGENTS "the cut is the floor"): the first artefact is a cut/ours side-by-side at the same beat seconds, and the last check is the same sheet showing ours ≥ the cut in camera, look and 3D. Keep our current narration and voice clips. New beats are drawn in the cut's visual language: dark void, glowing coloured arrows, wireframes, fans, olive panels. **Beige stage, brown arrows, and slates are removed.**

| # | Stretch | Size (build + verify, from medians) | Notes |
|---|---|---|---|
| T0 | Player: glow / sprite+atlas / fan (§3) | TOOL ~40 min + review 10 | Blocks S1, S3+ |
| D0 | **Delete from live**: B036–B045 picture layers, B078–B094d beige fragments, slates after B035 → hold an honest placeholder (dark void + caption "rebuilding to match the cut") only where nothing is built yet. Voice + music stay | 15 min + review | Hadi ordered it. Keep the old JSON on a branch (`muse/sz-archive-pre-cutparity`) so nothing is lost |
| S1 | B036–B040: camera drop, ceramic boats from the hull atlas, Speed axis, 13-ray 3D map from `entry/world.json` (eye/f camera taken as-is) | COMPOSITE ~45 + 15 | Carry hand-inked tray labels into perspective (tray plane) |
| S2 | B041–B047: restyle to teal cone shafts, chip labels, houseboat ceramic cabin light, `[…, ?]` tag | ~30 + 10 | |
| S3 | B048–B050: dolly into CRT (crt render/mesh → still layers + JSON camera scale/pan), void, film-strip prints | ~40 + 15 | |
| S4 | B051–B056: void radial, orbit, origin move, side view, boatness bundle, wireframe fleet | ~45 + 15 | |
| S5 | B057–B066: purpose groups, houseboat step → house cluster, ceramic cabin/manor | ~45 + 15 | |
| S6 | B067–B077 (+B075a): materials, pull back, steps to patrol/sport/transport, fans | ~45 + 15 | |
| S7 | B078–B082d: concept radial 12, category groups; new B082a–d as fans on the same radial | ~40 + 15 | |
| S8 | B083–B086e: 12-language radial, flight to English/Spanish fans; new B086a–e on those fans | ~45 + 15 | |
| S9 | B087–B092b: dictionary panel + fan, token glyphs boat/ness, B092a–b loop in panel style | ~40 + 15 | |
| S10 | B093–B094d: store water / container, then new ball/branches in void style | ~40 + 15 | |
| S11 | B094e–j: boatness ride in void style | ~40 + 15 | |
| S12 | B095–B099: sentence panels + fan | ~35 + 10 | |
| S13 | B102–B107: concept space + neighbourhood insets, 12,288 dimensions, bank | ~40 + 15 | |
| S14 | B108–B109: attention in the void, then the cut's exit: out of the CRT into the room, out of the window to the river | ~45 + 15 | P089's beige branch is discarded |

With about 4 builders in parallel after T0/D0, this is roughly 4 rounds of about 1 hour each. That figure is extrapolated from the COMPOSITE median of 24:56 (p75 44:49) plus a review median of 7:47; it is an estimate, not a commitment. Renders are the bottleneck (1 slot); use ≤10 frames per call.

**Noema:** P071–P076 are stopped as built (beige/no background). If Noema continues, it gets S4–S6 with this plan and the cut sheets, and the same floor check.

## 5. Not decided here (story leading edge, Hadi's call only if he raises it)
- None. Wording stays as approved. Visual language = the cut's.

## 6. Verification each stretch
Same-second sheet ours vs cut (≥ the cut); camera path continuous (no still >3 s); labels ≥27 px cap, contrast ≥4.5:1 on dark; safe area; validator 0; a phone check of the live player before Hadi hears about it.
