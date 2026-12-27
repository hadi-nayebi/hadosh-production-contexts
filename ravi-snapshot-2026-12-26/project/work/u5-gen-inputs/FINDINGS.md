# U5-GEN-INPUTS — must-fix findings that change what the Unit 5 GEN build makes

Reference: `unit5-ravi-v2/project/Direction-05-Ravi-v7-land.blend` (renders
`deliver/Unit-05-Ravi-v7-Ab|Bb|Cb.mp4`, 3236 f), the Unit 5 Hadi watched in the joined
Units 1–6 film he rejected on Dec 24. Frames are given as v7 → GEN (GEN = after the
retime in `retime.json`; see `moments.log`). Only items that change the build are listed;
each names its consumer. Taste calls stay Hadi's (end of file).

## MUST-FIX (each changes the build)

F1. **One film frame, not a camera-derived frame.** v7 derived its basis from cameras
(`u5geom.py:13`, `camera_lookback.py:48`); its "up" is 55.8° off world Z
(FRAME-AUDIT-U5 root cause 1). GEN: X = SIZE, Y = HISTORY, Z = SPEED = world up,
XY = grid plane, from `kit/film_frame.py`. Consumer: spec `frame` + every placement
in build_unit (no camera-read basis anywhere).

F2. **Hubs do not exist in v7-land** (census: no `Hub |` object; grids at O while
shaft tails sit at FAR from about v7 880). GEN creates `Hub | local` (O) and
`Hub | distant` (FAR); grid, dashed axes and shaft tails all read their hub (tails by
constraint, tolerance 1e-4 u). Consumer: spec `hubs`, arrow rig, grid placement.

F3. **Fourth direction = equal angle (Hadi's pick, candidate A).**
d4 = (−0.57735, −0.57735, +0.57735) in the film frame, 54.74° to each axis,
|O − FAR| = 1.023 u. The O/FAR numbers in `fix-v8/INSERT-LATER.md` were computed in the
old tilted frame: recompute both in the world-aligned frame (keep O at the arrow fan's
hub, FAR = O − 1.023·d4). Consumer: spec `hubs.distant`, arc/shaft geometry.

F4. **Grids: grid life = subject life, one grid per origin, world-placed.**
Windows (v8 narration windows, retimed): local grid on Hub|local GEN 217–929,
1815–2295, 3116–3380; distant grid on Hub|distant GEN 930–1814, 2296–3115.
Transitions per grid grammar: on a slide, the arriving grid comes in while the
straight lines stay; the leaving grid dissolves on landing. One linked grid asset
(`kit/assets/grid.blend`) instanced per hub, never the 21532 baked pieces. Per-grid
duration/pulses decided per grid (no film-wide numbers). Consumer: spec `grids[]`
(GRID-IN-U5 folded).

F5. **Story order: the Z (SPEED) spindle and the speed axis.** Z was introduced in
Unit 4, but Unit 5 re-gives speed its axis on screen at B050 ("Then we gave speed its
own axis", "speed" v7 362 → GEN 393, "axis." v7 383 → GEN 414). The local grid opens at
GEN 217, so its Z spindle must not show before the speed axis grows at GEN 393; the axis
grows from "speed" and its word lands on "axis.". Size/history axis
words that came ~90 f after being spoken (old U5-23) grow on their spoken word.
Consumer: spec grid `z_from` + axis/label keys.

F6. **Dashed lines: geometry-node, screen-constant.** 182 dash rods + 60 landed-axis
rods are replaced by FA-J32 GN dashes: 13 straight sets FAR → tip GEN 1715–1942;
landed dashed axes (6 half-axes, O ± 1.5 L) GEN 3219–3380 at 20/16 px. Constant
dash/gap on screen, no long breaks; solid lines ≥ ~1.5 px. The 13 `Glow run | <boat>`
objects are not dashes: keep, re-keyed onto FAR → tip. Consumer: spec `dashes[]`
(DASH-IN-U5 folded).

F7. **Sizes in world units, not fitted on screen.** Hearth (`Distant | hearth`, 2 objs)
was radius 0.0115 u, 42 % of an arrow; axis pills/ticks were camera-pinned around
v7 721–967. GEN sizes from scene geometry; text cards face the camera by constraint
(rotation only). Consumer: spec sizes + kit/labels (RD-U5-FACING, RD-U5-LABELS folded).

F8. **Labels to style B with growth.** Speedboat/houseboat tags (8 objs) faded in as a
dark plate (old U5-12/14). GEN: kit style B (lowercase 20 px boat names, axis names
CAPITALS 16 px in the axis colour), grow from a ~3 % dot to full at the apex, true
ballistic arc ~16 f, bounces kept, from a sensible origin (in place at the arrow tip).
Leader lines: only 2 tags on screen with their arrows → no leader lines (story-order
leader rule). Consumer: spec labels.

F9. **Arrows to kit standard.** 13 arrows (shaft/head/pin/nucleus/base) + 429 arcs +
mean arrow: round shaft + cone head, heads ~2× old size, tails on the hub by construction.
Consumer: arrow builder.

F10. **Bend on the word.** v7 bend arrives at 1785 against "bend" at 1745 (40 f late).
GEN: bend motion starts on "bend" (GEN 1816), lands by "local origin." (GEN 1840).
Consumer: arc keys (remap, then shift).

F11. **Camera holds and look-back drift.** Static camera GEN 1420–1683, 1795–2049 and
2156–3116 (v7 8.6 s, 8.5 s, 29.6 s; picture frozen 7.1 s inside the first): long holds get a slow drift/push that serves the line (not motion
for its own sake). Look-back (GEN 3195–3375) lets O travel 887 px; GEN path keeps O
steady on landing (camera Track To on Hub|local, world-Z up). Consumer: camera keys.

F12. **Photo 02 (B040 print) is a re-exposure of Unit 4 GEN.** It shows GEN 574–756.
Unit 4 is being rebuilt; the print must be re-exposed from the Unit 4 GEN capture
frame (sign visible behind the arrows, as `B040-exposure-v2` was from Unit 4 v2), and
photo 01 (B033 print) likewise from Unit 3 GEN. The 3D fan must sit on the print's hub
(v7 ~50 px off at frame 291, likely cause not proven): the fan's start pose is read from
the re-exposure landmarks (`photos/landmarks.py`). Consumer: photo assets + depends_on
U4 GEN capture.

F13. **Exits (per asset).** Unit 5's photos and 3D overlays exit by fade (photo is a
dissolving memory; overlays crossfade into the print that repeats them) — keep. The
style-B labels/cards exit the way Units 3–4 labels exit (shrink) so the same asset type
doesn't leave differently in nearby scenes. Arc→straight swap stays an invisible
hand-off. Consumer: spec exits.

F14. **Retime: voice only, keys by remap.** 17 room-tone inserts (+144 f) bring every
under-floor sentence gap to 0.70 s and "Remember this photograph?" to 1.6 s; the
picture follows by `kit/timing.remap` on keys (RD-U5-TIME), never a per-frame re-bake.
Music stays one continuous run, only its end extends (+4.8 s). Consumer: audio build +
key remap. Knock-on: Unit 6 music in-point +4.8 s → Unit 6 run ends ≈253.4 s, over
the 250 s plan target but inside the recording (262.032 s; fade begins ~256 s) — flag to
the Unit 6 owner, not a Unit 5 change.

F15. **Word file lacks the added line.** `words-u5-v7.json` has no A/B/C line words:
the aligner folded the 149 f slot into "or" (v7 1584–1745). GEN re-aligns words on the
chosen line take before keying B053.1. Consumer: words input.

## Held old-method intents folded here (do not run them separately)
U5-APPLY (FA-J3/J4/J5/J7/J9/J10) → F1–F3, F11; RD-U5-FACING / RD-U5-LABELS → F7–F8;
RD-U5-TIME → F14; GRID-IN-U5 → F4; DASH-IN-U5 → F6. Earlier J46/J57/J57b/U5-grid/
U5-own/U5-W1/U5-land ended shortcut: their methods are not inputs.

## Stays Hadi's (build-recommended only)
- A/B/C added line: build-recommended **A** ("That way, every arrow carries the long part
  they all have in common."): clean takes, gap 0.938 s each side; C is blurred in every take.
  U5-ABC-REBUILD builds the passage as videos for his pick.
- B055→B056 section turn 0.764 s (old U5-52): kept as is (picture continues).
- Accent glows on long stills (old U5-06/27/51) and a "02" ghost on "second photograph":
  taste, not built unless he asks.
