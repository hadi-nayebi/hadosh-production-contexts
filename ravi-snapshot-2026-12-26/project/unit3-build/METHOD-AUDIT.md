# Unit 3 · Method audit (AUDIT-U3-METHOD-3, Dec 25, 2026 (evidence fixes per REV-AUDIT-U3-METHOD-2))

Every Unit 3 element judged the way Unit 1 was. Read-only: no Blender, no scene, spec or kit edits.

## The short version

- **69 rows:** 8 right way · 51 shortcut · 10 unprofessional · 0 unsure.
- **7 unit-wide items:** 2 right way · 4 shortcut · 1 unprofessional.
- **The story and timing are mostly right.** The motion lands on its words almost everywhere. What is wrong is how things are built, the same faults Unit 2 had.
- **The 8 right-way rows are holds** under narration (U3-55 is no longer a hold: its pulse on "both" is per-material keys, MATKEYS/look.json). Every row that moves needs rebuilding from the spec.
- **10 rows are unprofessional:** they break the world-space rule. Arrows are sized from the camera, boat positions are bent so arrows look equal from one camera, and the viewfinder/flash are pinned to the lens (the photo print itself is a world object, parent=None).
- **Every shortcut and unprofessional row maps to a spec entry** or to one of 6 new intended differences (listed below). None is left unmapped.
- **5 questions for Hadi**, all taste, none blocks the build. They are at the end.
- **Evidence:** every class cites a channel/key from the accepted v6 dump (`dump/keys-v6.json`, `dump/dump-v6.json`) on the row's own objects in `method_audit.json` `evidence[]`; no keyword default, no inventory Driver fields. Two claims have no dump source and say so in their entries: overlap shrink x0.904/x0.612 (INVENTORY-GEN.md:20; absent from dump scale keys/rest scales) and bent XY (FIX-PATTERNS.md P5a radial(); boats_map numbers vs Head world_loc are cited per boat and agree, the map being derived from v6). Pulses/swells on visible objects are their own class (PULSE), not scale-hide.
- **Counts checked against the dump (AUDIT-U3-METHOD-3):** camera-bent XY 8 rows (RADIAL). Hide-by-scale **38 rows** (U3-14 gained it: label scale 0.0 at f202, entrance 202-219; row frames corrected from 246-261). Per-frame keys **5 rows**: PERFRAME dropped on U3-06/09/20/23/28/57, whose v6 keys are sparse pose keys.
- **Q2 bounce check: REFUTED for v6.** Every name-tag entrance is a monotonic 0.03->1.0 grow, max 1.0, no overshoot/bounce. label-entrance-grammar is now declared in intended_difference_declarations (rows U3-14/22/27/38); U3-50 option A no longer claims a bounce.

## The faults, by how often they appear

| Fault (how v6 is built) | Rows | Right way | Spec |
|---|---:|---|---|
| Hidden by scaling to ~0, still renderable | 38 | Absent = keyed Constant hide_render via kit/asset_place.add_presence; entrances/exits as sparse scale keys (kit/exits.exit_shrink, kit/motion grow_profile). | u3-hide-render.json + anim.json |
| Lines grown by stretching scale | 12 | One curve per line revealed by bevel factor end / Trim Curve (kit/ink_dash.py, dashes constant on screen). | NEW stroke-reveal |
| Dims keyed on duplicate materials | 12 | One shared library material reading a property through the Attribute node; keys only on the property (Unit 2 look contract). | look.json |
| Positions bent for one camera view | 8 | XY from story angle and length on the tray; no camera input. | boats_map.json + map-true-xy |
| Moves keyed every frame, linear | 5 | Pose-to-pose sparse Bezier keys (kit/sparse_keys) or a rig; flights via kit/labels.fly_in / kit/motion arcs. | anim.json (sparse_keys) |
| Text rotation baked from the camera | 5 | Rotation-only constraint to the camera (Locked/Damped Track), so text follows any camera re-time; position stays world. | NEW text-face-constraint |
| Arrows sized from the camera each frame | 5 | Fixed world size from arrows.head_dims, seated on the tray, drawn by one length control (kit/arrows; kit-staging arrow_seat/world_sizing). | arrows.json (P1/P2/P5c) + arrow-world-size |
| Pulse/swell on a visible object | 4 | Sparse scale keys on the visible object (grow_profile pulse), presence by hide_render; never scale-to-0 to hide. | anim.json + u3-hide-render.json |
| Camera keyed directly | 2 | kit/rigs.camera_dolly_rig: Bezier dolly rails + Damped Track, one eased dolly value (Unit 2 U2-CAM-RIG right way). | camera.json |
| Lines tied to fixed world points; threads cast shadows | 2 | Leader rig: end empties parented to boat and word, kit cylinder + Stretch To, no keys, visible_shadow off. | leaders.json + tether-live-anchor + thread-shadows-off |
| Dissolve in the compositor | 1 | kit/fades.py single view layer: material Mix(Transparent) on sz_fade at the library reference. | fades.json |
| Grid built in the shot, not the master asset | 1 | Pose-to-pose sparse Bezier keys (kit/sparse_keys) or a rig; flights via kit/labels.fly_in / kit/motion arcs. | anim.json (sparse_keys) |
| Viewfinder/flash pinned to the lens (print is world) | 1 | Absent = keyed Constant hide_render via kit/asset_place.add_presence; entrances/exits as sparse scale keys (kit/exits.exit_shrink, kit/motion grow_profile). | u3-hide-render.json + anim.json |

## Unit-wide items

| Item | Built now | Verdict | GEN | Spec |
|---|---|---|---|---|
| Renderer | Fast home-made compositor over cached Cycles backdrop plates (157 poses) — a second production method | **unprofessional** | One method film-wide: full Cycles with kit/render_preset; drafts at the draft step, final after lock | render.json |
| Workshop set + LANGUAGE MODELS sign | Local duplicate of the workshop (Atelier room 390, CRT 173, brush pot 42 objects); sign from cached plates | **shortcut** | Link kit/workshop_set.blend (sign permanent, never overridden) | sets.json |
| Unit 1–2 leftovers in the file | Prompt card, lamp, back bench, closing hinge, dictionary root kept in the scene and hidden | **shortcut** | Not in the GEN; only what the spec writes | layout.json (kept-object list) + assets.json |
| Unit 3 props (boats, pins, cards, tickets, readouts) | Built by opening/*.py into the shot, local | **shortcut** | Extracted once into unit3-build/assets/u3_props.blend, linked and instanced (Unit 2 U2-ASSETS pattern) | assets.json |
| Labels | Style B already (boat 20 px lowercase, axis 16 px caps, readouts ≥24 px, SPEED violet) | **right way** | Keep values; declare label rescale exactly | assets.json label_rescale |
| Music and shutter | Clean continuous bed + one separate shutter sound | **right way** | Keep: clean bed u3-clean-bed.wav, shutter-x0346.wav separate | sound.json |
| Dead data | Flat curves, Clear plates, 2nd view layer | **shortcut** | GEN has only channels the spec writes | anim.json static/refused |

## New intended differences (to add to spec/intended-differences.json at spec fill)

- **emphasis-on-word:** Pulses and drops move onto the word they show (within about half a second). Rows U3-45 (SIZE pulse 1.3 s early), U3-48 (size drop and EARLIER pulse early).
- **exit-shrink-14f:** Exits that run 16–22 frames become the kit 14-frame shrink, the same as the same asset family across the Unit 2 join. Rows U3-02, 03, 12, 20, 49, 63.
- **grid-master-instance:** The tray grid becomes the one master grid asset instanced at the tray origin; per-grid timing and size from v6.
- **label-entrance-grammar:** Boat tags grow from a 3% dot with the standard bounces, at their own boat (origin unchanged). Rows U3-14, 22, 27, 38.
- **stroke-reveal:** Projections, guides, traces and tethers become curves revealed by bevel end, not scale stretches. Same look, right construction.
- **text-face-constraint:** Text faces the camera through a rotation-only constraint instead of baked rotation keys, so it stays right on the new camera rig.

Declared by this audit for spec/intended-differences.json (emphasis-on-word rows U3-45/48/57; exit-shrink-14f rows U3-02/03/12/20/49/63; text-face-constraint rows U3-05/08/33/67; label-entrance-grammar rows U3-14/22/27/38) — data in method_audit.json intended_difference_declarations; builder adds + re-pins compare (not edited mid-C1-build).

Existing intended differences used: axis-head-size-lift, boat-head-lift, tether-live-anchor, thread-shadows-off, map-true-xy, print-world, arrow-world-size.

## Every row

Frames: pre-retime → v6 (derived). "Fixed in v6" means a v3–v5 change already put it right; the rebuild keeps that result.

| Row | What | Frames pre → v6 | Story fit | Built now | Verdict | GEN action |
|---|---|---|---|---|---|---|
| U3-01 | Readout box [8] grows sideways and a "−5" appears in the new slot: [8] becomes [8, −5] | 16–43 → 16–43 | yes | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; anim.json (sparse_keys) |
| U3-02 | Era ticket "c. 1600", the green leaf + key cards and the era bookmark shrink away | 72–92 → 72–92 | yes exit is 19 f vs the kit 14-frame shrink used by the same asset family across the join. | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; NEW exit-shrink-14f |
| U3-03 | Word plaques "canoe", "yacht", "galleon" shrink one after another | 73–96 → 73–96 | yes exit is 16 f vs the kit 14-frame shrink used by the same asset family across the join. | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; NEW exit-shrink-14f |
| U3-04 | Camera tilts from top-down to the low 30° view of the tray | 84–169 → 84–169 | yes | per-frame keys, keyed camera | **shortcut** | rebuild from spec: camera.json |
| U3-05 | "SIZE" tag and "smaller" ink appear at the ends of the horizontal axis | 84–169 → 84–169 | yes Fixed in v6: "smaller" now SMALLER upright Oswald caps at the 16 px axis standard (v3 C2). | baked face-camera | **shortcut** | rebuild from spec: NEW text-face-constraint; u3-hide-render.json + anim.json |
| U3-06 | Walnut cover and the brass order register (the Unit 2 rule with sliders) slide to the centre and collapse into | 85–113 → 85–113 | yes AUDIT-U3-METHOD-3 correction: PERFRAME dropped — v6 keys on this row's own objects are sparse pose keys (see evidence), not per-frame. | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; anim.json (sparse_keys) |
| U3-07 | Paper prints of canoe, yacht, galleon stand up and dissolve into the 3D models (shared keel) | 86–169 → 86–169 | yes | compositor dissolve | **shortcut** | rebuild from spec: fades.json; u3-hide-render.json + anim.json; anim.json (sparse_keys) |
| U3-08 | Readout [8, −5] rides the camera move, then shrinks away | 90–193 → 90–193 | yes | scale-hide, baked face-camera | **shortcut** | rebuild from spec: NEW text-face-constraint; u3-hide-render.json + anim.json; anim.json (sparse_keys) |
| U3-09 | Grid divisions, the size axis and the history axis appear | 97–170 → 97–170 | yes AUDIT-U3-METHOD-3 correction: PERFRAME dropped — v6 keys on this row's own objects are sparse pose keys (see evidence), not per-frame. | scale-hide, local grid | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; anim.json (sparse_keys); NEW grid-master-instance |
| U3-10 | Porcelain studs/pins grow under each boat | 129–146 → 129–146 | yes | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json |
| U3-11 | Origin dot appears at the crossing of the axes | 130–145 → 130–145 | yes | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json |
| U3-12 | Canoe and yacht shrink away; galleon stays (shelf boats swap to placement copies at 194-196, invisible) | 194–226 → 194–226 | yes exit is 19 f vs the kit 14-frame shrink used by the same asset family across the join. | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; NEW exit-shrink-14f |
| U3-13 | A brown trace draws along the line among the larger boats ("Larger boats") | 244–343 → 244–343 | yes | scale-hide, scale-grown line | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; NEW stroke-reveal |
| U3-14 | "GALLEON" name tag appears beside the galleon | 246–261 → 202–219 | yes tag grows from nothing with no bounce; film-wide label entrance is a 3%% dot grow with the standard bounces, origin stays at its boat; AUDIT-U3-METHOD-3 correction: row frames were 246-261; dump entrance is scale keys 202-219 (location keys 196-267). | scale-hide, per-frame keys | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; anim.json (sparse_keys); NEW label-entrance-grammar |
| U3-15 | Ring circles the galleon's position ("Selected position") | 269–350 → 269–350 | yes | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json |
| U3-16 | SIZE tag pulses | 289–317 → 289–317 | yes | pulse/swell | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json |
| U3-17 | The "c. 1600" era ticket pops back out of the galleon and unfolds (concertina) | 350–388 → 350–388 | yes | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; anim.json (sparse_keys) |
| U3-18 | Dashed vertical guide drops through the galleon ("Same width") | 355–684 → 355–675 | yes | scale-hide, scale-grown line | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; NEW stroke-reveal |
| U3-19 | Upper half tints amber with arrow "Read history"; "EARLIER" tag grows at the top | 455–582 → 446–573 | yes | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json |
| U3-20 | Galleon (with pin, label, ticket) lifts up its guide to the top | 455–608 → 446–599 | yes exit is ticket fold 22 f vs the kit 14-frame shrink used by the same asset family across the join; AUDIT-U3-METHOD-3 correction: PERFRAME dropped — v6 keys on this row's own objects are sparse pose keys (see evidence), not per-frame. | no fault class in v6 | **shortcut** | rebuild from spec: anim.json (sparse_keys); NEW exit-shrink-14f |
| U3-21 | Lower half tints teal with arrow; "RECENT" tag grows at the bottom | 574–668 → 565–659 | yes | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json |
| U3-22 | Yacht (with pin and "YACHT" label) arrives at the lower right | 670–694 → 661–685 | yes tag grows from nothing with no bounce; film-wide label entrance is a 3%% dot grow with the standard bounces, origin stays at its boat. | scale-hide, per-frame keys | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; anim.json (sparse_keys); NEW label-entrance-grammar |
| U3-23 | Yacht slides to its spot, then up the same-size column next to the galleon | 724–799 → 715–790 | yes AUDIT-U3-METHOD-3 correction: PERFRAME dropped — v6 keys on this row's own objects are sparse pose keys (see evidence), not per-frame. | no fault class in v6 | **shortcut** | rebuild from spec: anim.json (sparse_keys) |
| U3-24 | "Shared size" column line connects galleon and yacht | 758–1254 → 749–1244 | yes | scale-hide, scale-grown line | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; NEW stroke-reveal |
| U3-25 | Accent rings pulse on galleon, then yacht | 759–824 → 750–815 | yes | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json |
| U3-26 | Hold during "Where would it go?" and its 2.01 s pause | 825–894 → 816–873 | yes Fixed in v6: pause trimmed −12 f in the v2d retime. | hold | **right way** | keep (hold) |
| U3-27 | Runabout (pin + label) grows in near the centre-left | 895–919 → 874–898 | yes tag grows from nothing with no bounce; film-wide label entrance is a 3%% dot grow with the standard bounces, origin stays at its boat. | scale-hide, per-frame keys | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; anim.json (sparse_keys); NEW label-entrance-grammar |
| U3-28 | Runabout glides to the yacht's row, then left toward the smaller boats | 945–1087 → 924–1066 | yes AUDIT-U3-METHOD-3 correction: PERFRAME dropped — v6 keys on this row's own objects are sparse pose keys (see evidence), not per-frame. | no fault class in v6 | **shortcut** | rebuild from spec: anim.json (sparse_keys) |
| U3-29 | "Same era" dashed row joins runabout and yacht | 984–1282 → 963–1272 | yes | scale-hide, scale-grown line | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; NEW stroke-reveal |
| U3-30 | Accent ring pulses on the yacht | 999–1034 → 978–1013 | yes | scale-hide, pulse/swell | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json |
| U3-31 | Size axis highlights warm brown ("Size alone"); shorter projection appears | 1106–1200 → 1096–1190 | yes | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json |
| U3-32 | Equal Size / Equal History guides turn solid; accents pulse on yacht, galleon, runabout; EARLIER/RECENT pulse | 1227–1312 → 1217–1302 | yes | scale-hide, pulse/swell, baked face-camera, scale-grown line | **shortcut** | rebuild from spec: NEW stroke-reveal; u3-hide-render.json + anim.json |
| U3-33 | Camera rises to the higher view of the plane; all labels counter-rotate to stay readable | 1314–1385 → 1304–1375 | yes | baked face-camera, keyed camera | **shortcut** | rebuild from spec: camera.json; NEW text-face-constraint |
| U3-34 | Compass cap / origin dot swells, ready for arrows | 1354–1396 → 1344–1386 | yes | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json |
| U3-35 | Three arrows draw from the centre to galleon, yacht, runabout (staggered 18 f) | 1385–1448 → 1375–1438 | yes | camera-sized arrow, scale-hide | **unprofessional** | rebuild from spec: arrows.json (P1/P2/P5c) + arrow-world-size |
| U3-36 | Picture holds still for 7.4 s while "Unlike a single number, two numbers start to point in a direction. And a  | 1449–1660 → 1439–1640 | flag: long still, Hadi's call Fixed in v6: B027 pause trimmed −10 f in the retime. | hold | **right way** | keep (hold) | Hadi's call (taste) |
| U3-37 | Galleon, yacht, runabout and their arrows/labels dim | 1661–1681 → 1641–1661 | yes | material keys | **shortcut** | rebuild from spec: look.json |
| U3-38 | Canoe (pin + caption) appears upper left; then kayak | 1700–1744 → 1680–1724 | yes tag grows from nothing with no bounce; film-wide label entrance is a 3%% dot grow with the standard bounces, origin stays at its boat. | camera-bent XY | **unprofessional** | rebuild from spec: u3-hide-render.json + anim.json; boats_map.json + map-true-xy; NEW label-entrance-grammar |
| U3-39 | Dotted tethers drop from canoe and kayak (small, long history) | 1750–1825 → 1730–1805 | yes | scale-hide, camera-bent XY, scale-grown line | **unprofessional** | rebuild from spec: u3-hide-render.json + anim.json; NEW stroke-reveal; boats_map.json + map-true-xy |
| U3-40 | Hold during "Which way would their arrows point?" and its 1.64 s pause | 1826–1908 → 1806–1888 | yes | hold | **right way** | keep (hold) |
| U3-41 | Canoe and kayak arrows draw from the centre; accents pulse on both | 1909–1989 → 1889–1969 | yes | scale-hide, camera-sized arrow, camera-bent XY | **unprofessional** | rebuild from spec: u3-hide-render.json + anim.json; arrows.json (P1/P2/P5c) + arrow-world-size; boats_map.json + map-true-xy |
| U3-42 | Canoe/kayak dim, yacht brightens | 1988–2010 → 1968–1990 | yes | material keys | **shortcut** | rebuild from spec: look.json |
| U3-43 | Yacht's size projection then history projection draw and clear; accent pulses | 2014–2169 → 1994–2149 | yes | scale-hide, scale-grown line | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; NEW stroke-reveal |
| U3-44 | Runabout brightens with the yacht | 2183–2204 → 2163–2184 | yes | material keys | **shortcut** | rebuild from spec: look.json |
| U3-45 | SIZE tag pulses; yacht and runabout drop to the size axis | 2224–2308 → 2204–2288 | timing off the named word: SIZE pulse ~40 f (1.3 s) before "bigger" SIZE pulse ~40 f (1.3 s) before "bigger"; named thing should land within ~0.5 s. | scale-hide, scale-grown line | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; NEW stroke-reveal; NEW emphasis-on-word |
| U3-46 | Canoe and kayak brighten again, others dim | 2310–2332 → 2290–2312 | yes | material keys | **shortcut** | rebuild from spec: look.json |
| U3-47 | Hold during "...the canoe and kayak are alike in more than one way:" | 2333–2418 → 2313–2398 | yes | hold | **right way** | keep (hold) |
| U3-48 | Canoe/kayak drop to the size axis, EARLIER pulses, then their history projections | 2419–2503 → 2399–2483 | timing off the named word: size drop lands 13–19 f before "in size"; EARLIER pulse ends 26 f before "history" size drop lands 13–19 f before "in size"; EARLIER pulse ends 26 f before "history"; named thing should land within ~0.5 s. | scale-hide, scale-grown line | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; NEW stroke-reveal; NEW emphasis-on-word |
| U3-49 | All five 3D boats shrink away; their labels turn into paper word tags; pins swap to map pins; all arrows retur | 2462–2518 → 2442–2498 | yes exit is 22 f vs the kit 14-frame shrink used by the same asset family across the join. | material keys | **shortcut** | rebuild from spec: look.json; u3-hide-render.json + anim.json; NEW exit-shrink-14f |
| U3-50 | Seven new vessel words arrive at arrow tips, each with arrow + map pin (coracle, longship, trireme, carrack, h | 2519–2599 → 2499–2579 | yes | camera-sized arrow, scale-hide, fixed-point line, camera-bent XY | **unprofessional** | rebuild from spec: arrows.json (P1/P2/P5c) + arrow-world-size; leaders.json + tether-live-anchor + thread-shadows-off; boats_map.json + map-true-xy | Hadi's call (taste) |
| U3-51 | Tether thread appears under the speedboat | 2589–2598 → 2569–2578 | yes | scale-hide, fixed-point line, scale-grown line | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; NEW stroke-reveal; leaders.json + tether-live-anchor + thread-shadows-off |
| U3-52 | Canoe and kayak highlight; others dim | 2590–2607 → 2570–2587 | yes | material keys | **shortcut** | rebuild from spec: look.json |
| U3-53 | Hold during "...pointed almost the same way. Their direction gave us a clue to their meaning." | 2608–2751 → 2588–2731 | yes | hold | **right way** | keep (hold) |
| U3-54 | Canoe + hovercraft highlight (green), kayak dims | 2752–2780 → 2732–2760 | yes | camera-bent XY, material keys | **unprofessional** | rebuild from spec: look.json; boats_map.json + map-true-xy |
| U3-55 | Hold during "Their arrows point almost opposite ways. Yet both are boats." | 2781–2922 → 2761–2902 | yes Fixed in v6: pulse on "both" added (v5, peak 2893-2895). | material keys | **shortcut** | rebuild from spec: look.json (pulse timing kept, on "both") |
| U3-56 | All arrows return to the neutral state | 2923–2944 → 2903–2924 | yes | material keys | **shortcut** | rebuild from spec: look.json |
| U3-57 | Viewfinder corners + "01" counter appear, flash, shutter blades close and open (two white frames) | 2956–2983 → 2936–2963 | yes Objective, not taste: flash/shutter move onto "keep" (emphasis-on-word intended difference).; AUDIT-U3-METHOD-3 correction: PERFRAME dropped — v6 keys on this row's own objects are sparse pose keys (see evidence), not per-frame. | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; anim.json (sparse_keys); NEW emphasis-on-word |
| U3-58 | Photo thumbnail pins at top-left, then shrinks away | 2982–3067 → 2962–3047 | yes | scale-hide, viewfinder/flash lens-pinned | **unprofessional** | rebuild from spec: print-world (leaders/print entry); u3-hide-render.json + anim.json | Hadi's call (taste) |
| U3-59 | Hold during "Now, back to the tray. Can you spot another pair whose arrows point in similar directions?" + 1.8 | 3068–3256 → 3048–3228 | yes Fixed in v6: pause trimmed −8 f in the retime. | hold | **right way** | keep (hold) |
| U3-60 | Other arrows dim; houseboat model then speedboat model appear on their tags; speedboat tag turns orange | 3257–3317 → 3229–3289 | yes | camera-bent XY, material keys | **unprofessional** | rebuild from spec: look.json; u3-hide-render.json + anim.json; boats_map.json + map-true-xy | Hadi's call (taste) |
| U3-61 | Hold during "Their arrows point almost the same way. Which one would you expect to move faster?" + 2.12 s paus | 3318–3505 → 3290–3461 | yes Fixed in v6: pause trimmed −16 f in the retime. | hold | **right way** | keep (hold) |
| U3-62 | Houseboat and speedboat drop to both axes, then clear; speedboat chip pulses | 3506–3610 → 3462–3566 | yes | scale-hide, camera-bent XY, scale-grown line | **unprofessional** | rebuild from spec: u3-hide-render.json + anim.json; NEW stroke-reveal; boats_map.json + map-true-xy |
| U3-63 | Houseboat and speedboat models shrink away | 3671–3690 → 3627–3646 | yes exit is 18 f vs the kit 14-frame shrink used by the same asset family across the join. | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json; NEW exit-shrink-14f |
| U3-64 | Readout [6, 2] grows under the speedboat | 3699–3714 → 3655–3670 | yes | scale-hide | **shortcut** | rebuild from spec: u3-hide-render.json + anim.json |
| U3-65 | Speedboat arrow and tag slide across the tray: readout [6,2]→[7,2]→[7,4]; then slides back to [6,2] | 3748–3893 → 3704–3849 | yes | camera-sized arrow, pulse/swell, per-frame keys, camera-bent XY, scale-grown line | **unprofessional** | rebuild from spec: anim.json (sparse_keys); NEW stroke-reveal; arrows.json (P1/P2/P5c) + arrow-world-size; leaders.json + tether-live-anchor + thread-shadows-off; boats_map.json + map-true-xy |
| U3-66 | Hold for "So speed needs its own direction, perpendicular to both. Can you find it?" + 2.17 s pause + "You gue | 3894–4145 → 3850–4084 | flag: long still, Hadi's call Fixed in v6: pause trimmed −17 f in the retime. | hold | **right way** | keep (hold) | Hadi's call (taste) |
| U3-67 | Caption pills GALLEON/YACHT/RUNABOUT/CANOE/KAYAK converted to boat-name standard with new PillRim border meshe | 205–2485 → 205–2485 | yes | material keys, baked face-camera | **shortcut** | rebuild from spec: look.json; NEW text-face-constraint |
| U3-68 | Label colour roles applied to every keyed Map material (v3 C2): ink/tablet constants, edge/line teal/red/honey | 1–4084 → 1–4084 | yes | material keys | **shortcut** | rebuild from spec: look.json |
| U3-69 | Tray arrows converted to doubled rod-cones in the shot (v3 C1); overlap shrink baked as static head scale: can | 1375–4084 → 1375–4084 | yes | camera-sized arrow | **shortcut** | rebuild from spec: arrows.json (P1/P2/P5c) + arrow-world-size |

## Questions for Hadi (taste only, none blocks the build)

1. **U3-36.** Unit 3, about 0:48 to 0:55 of the unit (v6 frames ~1439–1640): narration "Unlike a single number, two numbers start to point in a direction. And a direction fits words and their meanings..." The picture holds still for about 7 seconds with three arrows on the tray. Options: (A) keep the still; (B) one small pulse on the three arrows on the word "direction", no timing change; (C) a short prose line, A/B tested as two video versions. Recommendation: B, because the word names what the arrows show and it costs no retime.
2. **U3-50.** Unit 3, about 1:24 (v6 frames ~2499-2579): "Let's add a few more vessel words." Seven new words (coracle, longship, trireme, carrack, hovercraft, houseboat, speedboat) grow in place at their arrow tips in v6 — monotonic grow, no bounce (dump scale keys, max 1.0). Options: (A) keep the v6 grow-in-place at the tips, exactly as watched; (B) same tips, but with the declared label-entrance-grammar (3% dot grow with the standard bounces — a change from v6, declared as an intended difference); (C) fly them from the dictionary on ballistic arcs like Unit 2, if the book is in frame. Recommendation: C if the book is in frame, else B — the same asset type should enter the same way as in Unit 2; A keeps a plainer entrance than every other label.
3. **U3-58.** Unit 3, about 1:39 (v6 frames ~2962-3047): narration "Let's keep that picture for later. Now, back to the tray." Correction to the earlier wording: the photo print is NOT pinned to the lens in v6 — dump-v6 B033 | Photograph is parent=None, a world object at (-1.905, 0.259, 0.823), scale keys 2976-3047; only the viewfinder (B033) and Flash are camera-parented. So the rebuild keeps the print in the world and the question is only where it sits. Options: (A) keep its current world spot at top-left; (B) lying on the tray rim. Recommendation: A, it is already a real place in the room and needs no camera change.
4. **U3-60.** Unit 3, about 1:51 (v6 frames ~3229-3289): narration "Look at houseboat and speedboat." Houseboat and speedboat arrowheads overlap at full size, so the heads are shrunk to 0.612 (factor from INVENTORY-GEN.md:20; not resolved in the v6 dump scale keys). Options: (A) keep the uniform 0.612 shrink; (B) thinner heads only (narrower, same length). Recommendation: A, it keeps the head shape identical to every other arrow in the unit.
5. **U3-66.** Unit 3, last 8 seconds (v6 frames ~3820–4084): narration "So speed needs its own direction, perpendicular to both. Can you find it? ... You guessed it again." The tray holds still. Options: (A) keep the still into Unit 4, which shows the SPEED axis; (B) a faint vertical hint at the origin on "perpendicular" that Unit 4 then turns into the SPEED axis. Recommendation: A, because Unit 4 opens on the answer and a hint would give it away before "Can you find it?".

## Method sources

- Hadi music rule Dec 22–23; clean-music PLAN
- Unit 2 inventory row "dead data"
- https://docs.blender.org/manual/en/latest/animation/constraints/tracking/damped_track.html; https://docs.blender.org/manual/en/latest/animation/constraints/relationship/follow_path.html
- https://docs.blender.org/manual/en/latest/animation/constraints/tracking/locked_track.html
- https://docs.blender.org/manual/en/latest/animation/constraints/tracking/stretch_to.html; https://docs.blender.org/manual/en/latest/scene_layout/object/properties/visibility.html (Ray Visibility)
- https://docs.blender.org/manual/en/latest/animation/constraints/tracking/stretch_to.html; world-space rule (Hadi Dec 24 15:18)
- https://docs.blender.org/manual/en/latest/animation/keyframes/introduction.html (keys at poses, curves interpolate); Unit 1 arcs reviewed right way
- https://docs.blender.org/manual/en/latest/files/linked_libraries/index.html
- https://docs.blender.org/manual/en/latest/files/linked_libraries/index.html; Hadi Dec 24 23:06 one grid asset
- https://docs.blender.org/manual/en/latest/files/linked_libraries/index.html; Unit 2 assets right way
- https://docs.blender.org/manual/en/latest/modeling/curves/properties/geometry.html (Bevel Start/End); Unit 1 U1-DASH-METHOD right way
- https://docs.blender.org/manual/en/latest/render/cycles/index.html; Hadi Dec 24 23:33 one production method
- https://docs.blender.org/manual/en/latest/render/shader_nodes/input/attribute.html; Blender Studio Rigging Shaders
- https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/mix.html + transparent.html; Unit 2 fade fix reviewed right way
- https://docs.blender.org/manual/en/latest/scene_layout/object/properties/visibility.html (hide_render is the render switch); REV-U1-SCALEHIDE right way
- pacing standard (researched pause bounds)
- section_zero_standards Labels; v3/v4 pixel proofs
- unit3-ravi-v3/CHANGES.md; v6 dump
- world-space rule (Hadi Dec 24 15:18); FIX-PATTERNS P5a
- world-space rule (Hadi Dec 24 15:18); FIX-PATTERNS P5b

Evidence for "how built now": accepted v6 dump `dump/keys-v6.json` + `dump/dump-v6.json` (1,626 objects, 323 actions; per-row citations in method_audit.json), `unit3-ravi-v3/CHANGES.md` (v3-v5, mapped in method_audit.json changes_map), `FIX-PATTERNS.md` P1-P5. Correction: B033 viewfinder and Flash are camera-parented (loc z -4.9/-4.6); B033 | Photograph itself is parent=None in v6.
