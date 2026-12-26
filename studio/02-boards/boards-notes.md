# Quadrillion storyboards: notes (boards rev 1, from shot plan rev 3.1)

**What's here**
- `boards.blend` holds one scene per board (66 scenes: K01-K13, then L01-L40b). Each scene has:
  - a real camera carrying the plan's position, pitch, yaw and focal length;
  - one Grease Pencil object, drawn in world metres.
- `key/K01.png` to `K13.png` are the 12 §6 key frames plus K13.
- `boards/L01.png` to `L40b.png` are one board per script line. Lines whose picture changes a lot have a/b, and line 25 has a/b/c.
- `boards.pdf` is the contact sheet: 4 boards per page, key frames first, each with its line and time underneath.
- `render-log-all.json` has, per board, the build and render seconds, the stroke count and the measured text sizes.

**How to rebuild:** all the code is in `studio/scripts/boards/`.
- `python3.13 make_boards.py all` rebuilds the .blend and every PNG (about 7 minutes).
- `python3.13 make_boards.py key --only K05` rebuilds one board.
- `python3.13 make_pdf.py` rebuilds the PDF.

| File | What it does |
|---|---|
| `campath.py` | The camera at any time. C1-C3 come straight from `plan_checks/c1_c2.py`. C4-C15 are rebuilt from §3's keys. |
| `world.py` | The world: deck, city, river, coast, hills, grid, rain, words. |
| `sets.py` | Close sets: the opening block's rooms, the dormer row, the 2017 office, the paper, the board drawings. |
| `scenes.py`, `make_boards.py`, `boards_lines.py` | The boards themselves. |
| `gpdraw.py` | The Grease Pencil canvas. |
| `boardkit.py` | The margin notes and the render harness. |
| `gp_test.py` | The one-stroke engine test. |

## Conventions

**The picture**
- The film frame is exactly 1920 × 1080 px. It sits inside a 2304 × 1440 board with a paper margin; the camera's sensor is widened to 43.2 mm so that the plan's 36 mm frame lands at 1:1 inside the margin.
- Everything inside the frame is a true perspective picture. World geometry is projected by the plan's camera, and text, beads and capsules are built at their law sizes (word line height = height ÷ 48.9; bead diameter = 1.15 × height ÷ 48.9). Their pixel sizes are measured, not drawn to look right.
- Occlusion is painter's order: far to near, 2D stroke order.

**The margin (production notes only)**
- The header gives the board id, line, provisional time, segment, lens, pitch, yaw and camera position.
- Red camera-move arrows:
  - up or down arrows at the sides: crane;
  - corner arrows: push in or pull back;
  - bottom arrow: truck;
  - curved arrows: tilt and yaw;
  - a short up arrow at the bottom: travelling backward.
- Title-safe and centre ticks sit just outside the frame. A footer gives the segment's move.

**Tonal pass**
- Stage colours are muted dusk greys, with haze by distance.
- Characters keep their grammar colours: cream #F3E6C8, honey #E8A94A with a warm-white centre, electric #CFE0F2, ink #3A2E26 and deep honey #8A5A14.
- Bead and word placement uses a fixed hash, so every board draws the same city. It is not random.

**What a board can't show:** motion blur beyond the drawn bead smear, depth of field (K10's f/11 blur is drawn as soft grey texture lines), glow gradients (drawn as flat translucent shapes), and puppet animation (figures are seated silhouettes in pose).

## How Grease Pencil renders here (Blender 5.3, no GPU, software GL via EGL)

**Engines**
- **Workbench** renders GP v3 in about 1.4 s for a trivial frame and 2.7-5.1 s for a board (average 3.5 s at 2304 × 1440). Building a board's strokes takes 0.2-11.6 s more. All boards use Workbench.
- **Eevee** draws GP correctly too: 6.7 s for one stroke, with fills, colours and holes identical to Workbench.
- **Cycles** also draws GP strokes, at about 10 s per frame.

**Six things you must do or the fills fail silently**
1. **Fill ids.** Strokes added from Python get no `fill_id`, and a stroke without one never shows its fill. Give every fill stroke a `fill_id`; contours that share an id fill even-odd, so text holes work.
2. **Attributes first.** `radius`, `opacity`, `fill_id` and `fill_opacity` don't exist on a new drawing. Create them before using `foreach_set`.
3. **Exact colours.** GP lights must be off (`use_grease_pencil_lights = False`) and the view transform set to Standard.
4. **Font outlines.** Fills are even-odd, so a font's overlapping or self-intersecting contours punch holes into letters (Work Sans 7, Outfit M). Every glyph is re-noded with shapely and kept under the non-zero rule. I installed shapely 2.2 for this.
5. **Off-canvas triangles.** A fill triangle with vertices far outside the render frame renders partly or not at all. Every fill is clipped to the canvas frustum before it is written.
6. **Float precision.** Store positions relative to the camera (the GP object sits at the camera), or text at paper scale (0.5 m from the lens, near x −700 m) loses precision.

## The key frames (§6), measured

| Board | Time | What it shows | Measured / note |
|---|---|---|---|
| K01 | 0:01.0 | Hero window, open double casement. The woman at her laptop, the lamp, the plant. "hamburger" / "near me?" just outside the opening. | Line height 109 px, "hamburger" 449 px (plan 105 / 431). See problem 1: most of K1's description is out of frame. |
| K02 | 0:08.4 | Under the base, looking up 24.3° at 42 mm. Six honey capsules hang from the base, with ham·bur·ger just cracked (gaps opening). Cream lines rise from below. | Capsules 99 px. Row 135 m, about 945 px wide (plan 98 px / 990 px). Glyph line height 86 px (font line height, not cap height). |
| K03 | 0:15.5 | From 1,100 m, yawed 6.5° S. The wall mid-swell with a trail of light below the rising top. The base line 463-475 px below centre. The deck end about 665 px right of centre, open sky past it. | Top 1,097 m: 62% of the swell at this moment on the signature ease (plan: "about half"). |
| K04 | 0:35.6 | Ten rows plus a two-thirds row on the face. "Chapter One. It rained." column left of centre. Tidemarks. Deck end 303 px right of centre. Far decks at about 745 px. | Ink 71 px. See problem 4. |
| K05 | 0:41.8 | 70 m over the north quay, 48 mm, +2.2°. The first shafts onto the new town's roofs, warmed top windows, the station on the afterglow. | Base band from about 184 px above centre (west edge). See problem 2: the north half of the upper frame is open sky. |
| K06 | 0:45.8 | Dormer rooms 1 and 2 from 13.5 m, 50 mm. The man in blue at his monitor. "384,400 km" / "to the Moon." in the opening. Two beads still settling. The skylight shaft's last beads above the roof. The woman lifting her phone. | Answer 74 px. Room 1 is 454 px left of centre on the C5 curve (plan: about 530). |
| K07 | 1:00.0 | K7's own camera: 230 m, 28 mm, −11.5°. The whole city, the river to the station, the meadows, rain over every roof, words over every street. | See problems 2 and 10. |
| K08 | 1:06.0 | 181 m over the river at x +1.23 km, 37.8 mm. The station small at centre top with its plume. Three corridors converging on it. Feeders (≥3 px) on the main streets with pulses. Rain from above. | Feeders no longer cross the open meadows. |
| K09 | 1:21.5 | 45 km up, 44.6 km east of the city, 24 mm, −25°. The limb about 418 px above centre, deep blue sky, no stars, the sun as a soft glow at the limb. Land to the limb with soft decks over inhabited places, the blue-white web, honey cores inside the lights, the coast along the bottom edge. | The river mouth is about 507 px below centre (plan 510). |
| K10 | 1:32.9 | The title page at 0.48 m, 135 mm, 45° down: "Attention Is All You Need", author and abstract lines as texture, the lamp pool, honey warmth on the window edge. | Title 1,654 px wide (110 mm). Its line height is then 173 px, not 74: see problem 5. |
| K11 | 1:50.5 | The board from 5.5 m, 65 mm, −4°. The two six-layer stacks at the left edge, the leader, the 1.8 × 0.7 m ellipse, "She poured coffee into her cup" ("cup" in deep honey), honey arcs (thick from coffee/poured, medium from her, thin from She/into), faint ghosting, a strip of the north wall. | Marker line height 81 px (plan 80). |
| K12 | 2:07.5 | 450 m over the river, 28 mm, travelling east, facing west. The river from the bottom centre to the horizon. The deck mid-swell overhead, rain at about 3/4 density and thickening. The 2017 window as a honey point upstream. | |
| K13 | 2:24.0 | "river" (110 px) rising, the river below running west into the afterglow, the deck base above. | See problems 9 and 11. |

## The line boards

| Board | Time | What it shows |
|---|---|---|
| L01 | 0:02.45 | The re-flow 90% done: "near me?" sliding beside "hamburger" (108 px). The line is already above the 7-storey roof. |
| L02 | 0:05.0 | 190 m up. The hero line (105 px, 807 px wide) against the deck base. Cream lines over every street to the hills. The natural break shows as a hole in the base (problem 3). |
| L03a | 0:07.6 | "near", "me", "?" as capsules. "hamburger" still a word at the base (90 px). |
| L03b | 0:08.4 | Same as K02. |
| L04 | 0:12.3 | The pull-back. The wall, its end entering at the right, the far decks as an edge sliver. |
| L05a | 0:14.3 | The 2024 film. The whole wall is a 2-3 px honey line at the base: honest, and almost invisible. |
| L05b | 0:15.5 | Same as K03. |
| L06 | 0:19.0 | The push-in. Sheets of paper-light gathering in front of the cliff foot. Words rising from the waterfront. |
| L07 | 0:22.0 | 600 m out. The ribbon row, ink 131 px, "Chapter One. It rained." readable. The next sentence is cut by the deck end. |
| L08 | 0:26.5 | Back at the wide. The ribbon at 1/10.67 of the wall. The tidemark drawing two-thirds of the way across. |
| L09 | 0:28.8 | A copy of the row starting to rise above the first tidemark. |
| L10a | 0:32.0 | The fill front at 5.4 rows, same columns in every row. |
| L10b | 0:35.6 | Same as K04. |
| L11 | 0:37.8 | The C4 descent. Rows larger (ink 116 px), passing the top of the frame. |
| L12 | 0:40.7 | Under the base. The first beads leaving it (0.2 s old) over the new town. The break and the deck end visible. |
| L13 | 0:41.8 | Same as K05. |
| L14a | 0:43.3 | Room 1's search bar (magnifier, texture query) lifting into the opening. |
| L14b | 0:45.8 | Same as K06. |
| L15 | 0:47.9 | "Running late." (74 px) in room 2's opening. A bead settling. Room 1 warmed. |
| L16 | 0:49.6 | "12-month lease" / "60 days' notice" in room 3, the long page on the big monitor behind. |
| L17a | 0:51.2 | "Llego el martes." in handwriting (81 px) in room 4. The man raising the card. |
| L17b | 0:54.3 | "I arrive" / "on Tuesday." in room 4, rooms 1-4 warmed, the camera beginning to lift. |
| L18 | 0:54.6 | Still two rooms in frame. Speech rings leaving over the street (problem 7). |
| L19 | 0:57.0 | About 47 m up. The 25 m new town along street corridors. Speech rings, rain on the new town's roofs. |
| L20 | 1:00.0 | The C6 curve's own camera (about 188 m): the whole city with rain and words. Compare K07 at 230 m. |
| L21 | 1:02.0 | 250 m. Every shaft hangs from the one base (but see problem 2). |
| L22a | 1:04.5 | The glide west. Pulses on the corridors and feeders. |
| L22b | 1:06.0 | Same as K08. |
| L23a | 1:11.0 | Inside the natural break, about 1 km up. Its soft honey walls. The city under the deck seen below the walls. |
| L23b | 1:13.5 | About 2.6 km. The deck top from above, the break, decks over the bay and inland towns. |
| L24 | 1:15.2 | About 6 km. The view centre is already beyond the deck's west edge: hills and town decks. |
| L25a | 1:18.5 | Planet, decks gone, the electric web part-grown. |
| L25b | 1:21.5 | Same as K09. |
| L25c | 1:24.8 | About 3.6 km, descending at −35°. The coast's deck thinning (top 818 m). |
| L26 | 1:26.9 | About 370 m, 45° down, 81 mm. The old town, the river at the left, the honey thread from the frame's left edge to the 2017 building at centre. |
| L27a | 1:28.4 | 135 mm. The brick face with its two casements (leaves flat on the brick). The south one glows where the thread enters. |
| L27b | 1:30.6 | The south window fills the frame. Through it: the desk, the lamp, the page in its pool. |
| L28 | 1:32.5 | The page nearly at size (title 1,283 px wide). |
| L29a | 1:35.0 | Rising off the page, tilting up: desk and page receding. |
| L29b | 1:38.4 | The board from 5.5 m: the English (79 px), the German, the French, the next-word sentence, the dictionary shelf at the frame's left. |
| L30 | 1:42.0 | "cup" in deep honey in the bottom sentence. |
| L31 | 1:46.0 | The diagram's arc fans glinting honey up the right stack. |
| L32 | 1:50.5 | Same as K11. |
| L33a | 1:53.0 | The whole drawing filled with honey light. |
| L33b | 1:56.5 | Outside, about 39 m up over the old town. The station near. No seed cloud in frame (problem 6). |
| L34 | 1:59.5 | About 240 m over the old town. The cloud again out of frame (problem 6). |
| L35 | 2:04.0 | The 2.4 m film spreading east overhead. Sparse showers. The 2017 point upstream. |
| L36 | 2:07.5 | Same as K12. |
| L37 | 2:12.5 | About 116 m, descending. The river laid out ahead to the 2017 point. Rain on every roof. |
| L38 | 2:17.0 | 17 m from the block: the young man, the woman, the family, three lit rooms (seated people about 100 px tall). |
| L39 | 2:20.2 | The push-in. "Meet me by the river" / "at six." (108 px, 840 px wide) in front of the opening. |
| L40a | 2:22.6 | "river" lifting out of the line (123 px). |
| L40b | 2:24.0 | Same as K13. |

## What I could not draw as written, and plan problems found

1. **K1's frame can't hold what K1 lists.**
   - At 8 m, 35 mm and level, the frame covers 8.2 × 4.6 m of the facade: the window plus about 1 m above and below.
   - So none of these can be in frame: the block's lower floors, the riverside street, the river mouth at frame left, the deck underside at the top edge, and the "two clusters" of lit windows. The flats 6 m either side are just outside the frame edges (±4.1 m).
   - The board shows the true frame. Fix: drop those items from K1, or frame wider; but a wider frame shrinks the 105 px hero line, which needs 8 m at 35 mm.
2. **The deck's north end is only 230 m north of the camera from C4 to C6.**
   - Google's deck ends at y +450 m. The dormer row and the C4-C6 camera are at y +220-232 m.
   - So in K5, L12-L13, L19-L21 and K7, the upper right of the frame is open sky past the deck's end, with the deck edge running diagonally away.
   - "The deck base runs unbroken across the top of the frame" (K7, line 21) and K5's "honey band across the top" don't hold.
   - The same edge shows in K12, K13 and L37 (camera at y about 0).
   - Fix: move the deck end further north (line 4's and line 10's compositions would need re-solving), or move the dormer row and the C4-C6 track south.
3. **The natural break is visible from under the deck in line 2 (L02) and line 12**, as a large hole in the base. The plan only checks that it stays out of frame in K7 and C6.
4. **K4's two columns don't fit on the face.**
   - "How do I fix a leaking tap?" can't stand wholly beside "Chapter One. It rained." At 71 px the pair needs about 1,365 px, but the face runs from the frame's left edge to the deck end at +303 px (1,263 px), and "Chapter One" sits left of centre.
   - The boards keep only the words that fit ("How do") and cut the rest at the deck end. The same happens in L07-L11.
   - Fix: change the column order or the sentence, or set "Chapter One" further left.
5. **K10's title size is self-contradictory.**
   - "74 px line height, about 1,650 px wide" can't both hold. The title is about 9.5 times as wide as its line height in a bold serif: 1,650 px wide gives about 173 px line height (12 mm), and 74 px gives about 700 px wide (47 mm).
   - The board keeps the plan's 110 mm width.
   - The NeurIPS 17 pt question in §7 is still open. At 17 pt the title would be about 75 mm wide, which would re-solve C10's end distance.
6. **Lines 33-34 can't see the seed cloud.**
   - The camera backs out of the north east window and rises at −4° to −8° pitch.
   - If the newborn cloud forms at the deck's 600 m base "above the 2017 building", it is 26° to 80° above the frame centre throughout C12, so it is never in frame. The old town's words leaning in toward it leave the frame top within a few metres of rising.
   - The boards show the true frame: no cloud.
   - Fix: form the seed cloud low (base about 60-150 m over the old town, below the frame top), or pitch C12 up 20-30°.
7. **Line 18 (0:53.4-0:54.6) can't show the whole row.** The camera is still 13.5 m out at about 19 m with 50 mm (a 9.7 m frame), so it holds two rooms. "All along the row, in the opening block above it and in the blocks beside it" can't be seen until the rise, after the line.
8. **C6's heights disagree with its own text and with K7.**
   - C6's 0.46/s exponential gives about 47 m at 0:57.0, 76 m at 0:58.0, 190 m at 1:00.0 and 250 m at 1:00.6.
   - Line 20's "150-250 m" holds only from about 0:59.3. K7 says 230 m at 1:00.0.
   - K07 uses K7's numbers and L20 the curve's.
9. **Cream on the honey deck base fails the plan's own contrast rule.**
   - §2.3 rule 3 lists "the deck base" as a background for cream text, but the base is honey-lit, and the plan's own figure for cream on honey is 1.66:1.
   - It happens for the hero line in lines 2-3 (L02, and "hamburger" hanging at the base in L03a) and for "river" in line 40/K13, which sits against the base and the rain.
   - Fix: place the word in front of a shaded facade or the sky, or darken the base behind it.
10. **The bead law fills the sky.**
    - Beads near the base are 14.1 m across, so from under the deck (C4 leg 2, C6, C13-C15) the upper frame fills with 10-60 px honey beads.
    - At 88 m spacing, shafts read as scattered beads rather than the "fine bead shafts receding in haze" of K7.
    - It's true to the plan's law; the style frames should check it (fewer shafts, or a smaller size near the base).
11. **K13 can't match K1's layout, and C15 has no pitch key.**
    - With the word in the upper middle the camera is level, so the block's 26 m roof is about 64° below the lens (camera about 45 m east of the word, 119 m up): "the pale stone block below" is out of frame.
    - I used 0°, which keeps the word about 260 px above centre and the river running into the afterglow.
12. **The C4 check script doesn't model the planned C4.** `plan_checks/c3_c6.py`'s governed C4 arrives at the dormers at 0:40.53 for every ease-out time it tries, not at 0:43.2, so the plan's C4 timing isn't what the script simulates. `campath.py` uses §3's keys instead: 450 m at 0:39.9, about 70 m at 0:41.8 (K5) and 18 m at 0:43.2.
13. **Small continuity gaps.**
    - C5 ends 11.5 m north of room 1 (y about 232.5 m), but `c7_c9.py` starts the glide at y 220 m.
    - K6's "about 530 px" is 454 px on C5's own keyed curve.
    - `c10.py final` still runs the revision 3 pitch. `campath.py` uses 3.1's −25° → −45° over 1:22.5-1:26.5.
14. **Choices the plan left open, made here and stated:**
    - new-town roofs 22-28 m (the camera checks assume 25 m);
    - old-town blocks split 2 × 2;
    - dormer row eaves and room floors at 16.4 m, ridge 22.5 m;
    - far decks' footprints north-east of their nearest corner (−1.0, +2.5 km), so they stay out of frame in K3;
    - the bay coast turning north again 6 km north of the river mouth;
    - the thread starting where C10's line crosses the film height (x −0.106 km, y −20 m, 602 m);
    - the seed cloud at the deck's base height (problem 6);
    - the 2017 lane reserved as 60 m clear in front of the east face.
