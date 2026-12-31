# Quadrillion: composed key frames (layout stage, 05-keyframes)

## Progress log (newest last; read this first after a cut)
### Round 4 (Dec 31, the locked Afterglow look + a camera pass; section R4)
- R4-0 Round-3 thumbs and sheet copied to `v3/` (v3/*.png, v3/keyframes-sheet-v3.jpg). Round 4 works in place (`thumbs/` is overwritten frame by frame).
- R4-1 Camera pass written as `scripts/keys4.py` (36 rows: idea, subject, angle, composition, camera) with `scripts/compose4.py` (where each subject lands on screen, by numbers). `path3.py` takes `--keys keys4` (the proof's one cloud as the cloud points, the round-4 office sampled by area). Path re-solved over five passes: 35 of 35 legs under 700 px/s and 8 deg/s (`path3-r4.txt`). Decisions forced by the path: KF23 key 87.8 -> 87.2 and KF24 90.0 -> 91.2, KF25 95.2 -> 96.0 (still inside their lines); the 2017 title is printed on the paper at recognition size (about 35 px), because a readable 63 px printed title needs the camera within 0.5 m of an A4 page, which no continuous move from the region can reach under the cap (numbers in R4.2).
- R4-2 Builders written (r4lib, r4ext, r4room, r4office, r4region, check4); previews at 50 % for every family; fixes: cloud base and token height fade (tokens gone 40 m under the base), steam at this scale, strip rows sized from one snippet run and held identical, room words placed inside the visible opening, KF17 re-staged north-east of the station into the afterglow (station left, cloud right), region view turned to the sea side. Final batch started 08:26 (`scripts/r4final.sh`, log frames/r4final.log).
- R4-3 Final batch 08:26-08:46: all 36 frames rendered at 1920x1080 (exteriors 24 spp, rooms and office 32, region 16; renders 9-25 s each, builds 6-80 s). Review of the finals: KF01 words could not fit the 300 px opening at 54 mm (now tokens only: the words are read on the mansard in KF02); KF02 line was half behind the block's east end (depth now 0.9 of the nearest facade in its region); KF03 piece streams crossed (destinations now in the pieces' order) and lit windows sat within 16 px of the pieces (quiet stage: windows and lamps within 34 px of any text box stay unlit, every exterior); KF04 re-staged 350 m off the headland, low; KF05 ghost of today's cloud made visible; KF07/KF08 rows now identical with a translucent band one row high; rooms: people moved into the part of each room the oblique camera sees, room B and the family re-staged, room words split to fit the opening; KF24 re-staged (the reader at the window facing north-west, his printout at the pose's hands, the desk moved to the east wall; path re-solved: 35/35); type never reflected in water or glass. Re-render of 1 2 3 4 5 7 8 11 12 13 14 24 25 34 35 36 started 08:50.
- R4-4 Second and third fix passes 09:00-09:10: KF24 re-staged (the reader seated by the window facing west, the printout tilted toward him; KF24 78 mm, KF25 high at 9.35 m looking down: path 35/35), board writing darker on a brighter board with old ghosting (no smear bars), 2017 house plaster broken by two scales of soft noise, KF30 T moved onto the deep sky and its motes made one stream, KF11 words placed away from the lamp (probe score weights bright pixels). All 36 frames final at 1920x1080; `python3 scripts/check4.py` wrote measure4/checks.json and rebuilt `keyframes-sheet.jpg` (film order, line and shot under each). Sections R4.4 (per-frame results and self-scores) and R4.5 (doubts) written. Done.
- Dec 28: read review-camera-v7 (14/100), PLAN Dec 28 change, script v8 + v8 word timings (film = WAV + 1.600 s), shot plan §1-§4, animatic v7 sheet, style frames v3 sheet, client gate. Started 05-keyframes/.
- Geography decision: deck base lowered 600 m -> 300 m (top 1,100 m, 800 m thick, strip row 75 m unchanged) so that city, base and the whole wall fit one frame at a readable size; her block moved to face the river (south facade) so the opening crane rises up a real canyon (river + both embankment fronts) toward the afterglow; old town and new town 1.2 km apart on the same (north) bank so Act 4 can read 2017 -> today as one downstream view.
- Dec 28: shared world + sets + 36 frames built (scripts/: kfw.py library, geo.py geography, world.py city/deck/sky/region, people.py figures, sets.py rooms/office/strip/rain/words, frames.py the frames, run.py render+measure, peek.py review montage). All 36 thumbnails rendered at least once; first-pass self-scores 3-7. Decisions taken while iterating: no break in the deck (line 23 climbs past the cliff face); power station moved to the coast south of the harbour, under the deck's edge (thesis frame from the sea, then the climb starts beside the face); pylon lines end at substations on the city's south edge (no wires across the river canyon); French windows (sill 0.45 m) so people read from the waist up; a rocky headland with a lighthouse south of the harbour as the sea frames' foreground; Act 4 trucks east along the north bank (architecture ages forward) and ends on the opening's canyon frame with "river".

- Dec 28 (end of session): 36 key frames rendered in their final layout state, `keyframes-sheet.jpg` built, `keyframes.blend` saved (43 MB, the shared world with all 36 cameras named KFnn_<time>), path feasibility estimated (`scripts/path_check.py`). Self-scores in section 4; frames under 7/10 and why are listed there.

### Round 3 (Dec 28, after the client 10/100 and the round-2 self-scores ~5.8)
- R3-0 Round-2 thumbs, sheet, measure.json and scripts copied whole to `v2/` (v2/*.png, v2/keyframes-sheet.jpg, v2/measure-v2.json, v2/scripts-v2/). Round 3 works in place.
- R3-1 Staging (story director) in `scripts/keys3.py`: rows S1-S8 (decisions in section R3.1). `scripts/path3.py` measures them; `path3-r3.txt` was the first pass (35/35 by its own measure).
- R3-2 (second session, after a cut) path3 made at least as strict as round 2: it had added a 1 km region grid whose slow far points can lower a p95; each step now takes the larger p95 with and without it (`--loose` gives the old). Strict re-measure: 34/35, KF05->KF06 yaw 8.0; KF06 turned 296 -> 298 (S8). Table in `path3-r3-strict.txt` (R3.2).
- R3-3 Render driver `scripts/r3run.py` (one Blender process per frame; `--probe` names what is under the image) + `scripts/r3frames.py` (round-3 per-frame overrides). Fixes found on KF04: the haze distance now per frame from the stage scale (`haze_D` = the layout's H; 900 m washed the city out at 2 km); the bible deck's cells crossed the east face and hung 1 km over the sea (r3lib.deck_cells now ends the bank at x = FACE_X); the film's key cheated to azimuth 208 (R3-L1). KF04 total 34 s (world 15, deck 10, render 8) at 960x540, 16 spp.

- R3-4 (third session, after a second cut) Production decisions (Revision 8.4, shot plan): ONE hero cloud over the city in Acts 1-3 (a single cumulus body, base over the city, its east face the wall of line 8; never a layered ceiling); the spreading deck only in Act 4 as its grown state. Her design fixed once (bob, reads as a woman) and the focal point of her frames. State found: 17 thumbs rendered with the old 40 km deck (KF01, 03-09, 16-22, 31, 32), KF11 cut mid-render, 18 not yet rendered; section R3 not yet written. Plan: hero cloud baked once (scripts/hero3.py -> bake/hero_cloud.blend), every Act 1-3 frame re-rendered with it; then people fix (scripts/bpeople3.py), then the remaining frames, sheet, R3 text.
- R3-5 Hero cloud built and baked (R3-C1 to C5: stated masses, base fixed in three steps, moved 700 m west / 500 m north after it read as a lid from her street, two buttresses for the rows); KF05's 2024 cloud scaled by mesh volume; strip, column, KF06 page streams, KF10 and KF17 threads re-sited to it; path3 measures its mesh and her facade by area. Her design fixed (bpeople3: bob, neck, lashes, trousers, skirt, shoulders) and lit as the focal figure; rooms on 85 mm, walls darker. True-em text sizing (sflib.em_factor) and text3.py contrast check. Headland, steam wisps, round region lights, thin grid, town clouds, seed clouds in the cloud design, KF29 glow, KF34 room fix, two team poses. Staging S10-S14; path3: 35/35. Section R3 written (R3.1-R3.6).
- R3-7 Final fixes after the pass: KF01-03 text (inside the opening; over the dark base; capsules in front of their faces), KF13 centre -5.0 and the fan, KF14 postcard, KF34 the whole family with the mother as her, KF36 word over the water; text3: 18 of 18 pass; path3: 35/35; sheet rebuilt; R3.7-R3.8 written.
- R3-6 Final pass at 1920x1080, 16 spp, all 36 frames in one batch (`RES=1920 scripts/r3batch.sh 1 ... 36`, log frames/batch.log); round-3 trial thumbs moved to frames/old_thumbs/ (gitignored).

### Round 2 (Dec 28, after review-keyframes-v1: 27/100, 0 of 36 at 7)
- v1 kept whole in `v1/` (thumbs, sheet, measure-v1.json, scripts-v1/). Round 2 works in place in `scripts/`, `thumbs/`.
- Round-2 geography (decided before rebuilding; reasons in section 1b):
  - G12 her block moves to the river mouth (north bank, x -26..29; her window x 0), so lines 1-5 are one continuous retreat from her window out over the sea (axial, never sideways past a surface), and Act 4 ends at the harbour beside her.
  - G13 deck footprint: west edge ~2.8 km inland, south edge ~2.6 km south, the face runs north past the bay (40 km: no end from the sea); land edges curl up into a lit rim seen from below, so every westward city frame has the cloud's edge and a gap of afterglow sky under it.
  - G14 underside massing: 150-220 m cumulus cells with smooth form shading (no blotches); G15 three breaks in the deck (lobed walls, sky through).
  - G16 (G6 rejected by review) a feeder line on poles from the station to the port office on the quay: the one block fed by current and by the rain (line 22), reused for line 36.
  - G17 the column of ten and two-thirds rows flush on the face, its top on the wall's top line (heads trimmed behind it).
  - G18 skyline: a harbour tower at the face's foot, a new-town tower cluster, a mid-city dome, an old-town spire and town-hall tower; mid-city courtyard blocks.
- Path rule for round 2: legs measured by image speed of what is in frame (new `scripts/path_check.py`), yaw 8 deg/s target (10 only for a qualified orbit), forward/backward along the view preferred to sideways.
- Progress (one line per frame as it is redone):
  - World rebuilt for round 2 (geo.py, world.py, sets.py): her block at the mouth; deck footprint 2.8 km x 2.6 km south x 40 km north with a rounded, lit rim and three breaks; smooth per-vertex cloud shading (no blotches, no stair facets); wall top flattened near the face; column flush, 9 + 1 + two-thirds rows; station moved onto the coast; feeder + port office; skyline towers, dome, spire, town hall; district grain (old small blocks, mid courtyards); railing 0.9 m; quieter lower floors.
  - First pass of all 36 frames rendered with round-2 cameras (frames.py rewritten: Act 1-2 retreat from her window out to sea, the rooms as a closing arc, the thesis from the sea beside the station on the shore, Act 4 retreating east from the 2017 lane to the harbour and her block).
  - Second pass done: per-frame faults fixed at full size (KF28 arcs, KF26/KF25 marker on the word, KF34 text off the lamp, KF32 re-sited, KF20 stray plate and sea-crossing line, the dark sky triangles traced to the depth range and fixed); all 36 re-rendered, sheet rebuilt, `keyframes.blend` saved (no .blend1), path re-measured. Round-2 record: section R2 below. Sections 1-5 are the v1 record (v1 frames in `v1/`).

Files: `thumbs/KFnn_<mss.s>.png` (1920x1080 Workbench), `keyframes-sheet.jpg` (film order, line and shot under each), `measure.json` (every frame's camera and every text's measured em and title-safe), `keyframes.blend`, `scripts/` (rebuild: `MESA_SHADER_CACHE_DISABLE=true python3.13 scripts/run.py [ids] [--save]`, then `python3 scripts/sheet.py`; `python3 scripts/path_check.py` prints the leg table).

Coordinates: metres, x east, y north, z up, origin at the river mouth on the coast line. "Bearing" is the compass direction the camera faces (0 north, 90 east, 270 west). Film clock = WAV + 1.600 s. Lens on a 36 mm-wide sensor.

---

## R4. Round 4: the locked Afterglow look on all 36 frames, with a camera pass

Round 4 rebuilds every key frame in the locked look (the proof's kit: `04-style/directions/proof/scripts`, read-only)
and designs every camera first. Builders in `scripts/`: `r4lib.py` (shared world: the proof's city, her block, ground,
river, quays, trees, lamps and the one cloud, plus the new pieces the proof never needed), `r4ext.py` (city, sea and
lane frames), `r4room.py` (her block's window rooms, generalised from P_KF01 and P_KF12), `r4office.py` (the 2017
office), `r4region.py` (a copy of the proof's p_kf20.py with the round-4 camera and cloud), `keys4.py` (the camera pass),
`compose4.py` (where subjects land, by numbers), `path3.py --keys keys4` (the path measure), `check4.py` (checks and
the sheet). Render rule: Cycles 1920x1080, the proof's samples (exteriors 24, rooms and office 32, region 16), no
denoiser; `r4final.sh` runs them all. Rebuild: `scripts/r4final.sh 1 2 ... 36`, then `python3 scripts/check4.py`.

### R4.1 Geography and staging decisions (Revision 8.5)

| # | Decision | Why |
|---|---|---|
| R4-G1 | The one cloud has one mesh, one size and one place in every frame it is in: the proof's mesh (bake/cloud_v4.npz) at K.CC (-3150, 900), base 420 m (pouches to 305 m), crown 1,462 m, 2.1 x 1.3 km. The proof's per-shot scaling (KF20 x1.33) and lift (731 m) are dropped; where the cloud read small (the region frames) the camera moved, not the cloud (KF20 is 25 % nearer than the proof's view and from the sea side) | the brief: size and height continuous through climbs and dives |
| R4-G2 | The cloud is absent in the 2017 frames (KF23-KF29), draining in KF22 (the rewind: threads climbing back into it, the afterglow going) and back in KF30 (today) | the story runs back to 2017, when the cloud did not exist |
| R4-G3 | The region frames (KF19-KF21) look north-west from over the sea south-east of the coast, the side every Act 1 sea camera is on (the proof looked north from 30 km inland); the inland station is left, ours right, the cloud over our city | one side of the world for the whole film; the path from KF18 climbs on the same side (no 40 deg swing) |
| R4-G4 | The South-bank park (geo.MEADOWS) is dusky grass with two paths, not bare ground plate | it is the foreground of the Act 4 old-town views |
| R4-G5 | The harbour lot (x -330..40, y -470..-230) is the container terminal (crane, stacks in rows by a colour rule, trucks, the ship at the berth) and the port office with its screen; the station lot is the near station (hall of ten bays, boiler house, two stacks, steam at this scale, conveyor, transformer yard, feeder pylons to the port office); the 2017 house's lot is the ochre house (r4lib.house) | each was generic city blocks or region-scale geometry before |
| R4-S1 | Room frames: KF11 and KF12 are one set-up that pans 8 deg from her window to the neighbour's balcony (next door, x -4.5); KF13 and KF14 are room B (x -9.0) with two people, the second a push onto the grandfather; the family is one floor below her | the round-3 rooms put the neighbour inside her room; the 1.3 s between KF11 and KF12 cannot cross 4.5 m to another window under the cap |
| R4-S2 | The 2017 title is printed on the printout the reader holds at the window, seen from the open window over his shoulder (recognition size, about 35 px); the camera stays in the window opening | a 63 px printed title needs the camera within 0.5 m of an A4 page; from the region dive (KF21, 5 km) to the page the path has about 8.8 e-folds of distance in 10.4 s, against about 0.64 per second at the cap: no continuous move can arrive. The narration speaks the title, so it is not a caption |
| R4-S3 | Key times moved inside their lines: KF23 87.8 -> 87.2, KF24 90.0 -> 91.2, KF25 95.2 -> 96.0 | the window approach needs 4 s each side of KF24 under the cap |

### R4.2 The camera pass (keys4.py; one row per line)

Every frame: the one idea, then the subject, angle, height, lens and composition. No frame is level, frontal and
centred unless its idea needs it; foregrounds give depth; subjects sit on thirds; lenses are chosen for the idea
(long lenses for the 2024 ruler and the region, short for the climb, room lenses as long as the path allows).

| KF | t | line | idea | angle, height, lens, composition | camera (m) bearing, pitch | mm |
|---|---|---|---|---|---|---|
| KF01 | 0:00.8 | 1 | one person types one question at her window | outside her window 12.5 m out, 30 deg east of the normal, eye 0.6 m over hers (she looks down to the screen); 62 mm; she on the right third at 40 % of frame height, the east jamb a dark soft foreground at the right edge, 54 mm (the opening and its shutters fill the height; the facade's next window only a soft edge); her words rise off the screen into the dark upper left of the opening | (6.2, 44.2, 22.4) b328 p-3.5 | 54 |
| KF02 | 0:05.6 | 2 | her line joins the flow rising from every window into the one immense cloud | rising away high over the river mouth, 24 mm, 4 deg down: the river canyon a diagonal from the lower left to the cloud's foot; the cloud on the left third, its crown inside the frame; her mansard lower right carries her line on its dark slate; the towers on the right third; horizon on the upper third | (45.0, 14.0, 34.0) b304 p+9.0 | 24 |
| KF03 | 0:08.3 | 3 | at the top of its climb her line comes apart into its pieces: tokens | over the mouth looking down 9 deg on the north bank's dark roofs (dark ground for the pieces); the six pieces "ham bur ger near me ?" across the lower middle, each leaving as a token streak toward the cloud upper left; the cloud on the left third, other lines arriving at its base | (92.0, -38.0, 96.0) b304 p-0.0 | 28 |
| KF04 | 0:11.6 | 4 | the whole cloud is one company's month | low over the sea 350 m off the headland, 24 mm, 7 deg up: the headland and its lighthouse a dark foreground across the right two-thirds; the cloud on the left third standing over the city; our station centre-right on the coast; the skyline a soft band; the sea a lit sheet carrying the afterglow | (800.0, -2150.0, 16.0) b315 p+8.0 | 24 |
| KF05 | 0:13.9 | 5 | May 2024's month was a small cloud; it swells past three hundred times | long lens from far out at sea, 70 m up: the station's stacks and the harbour towers sharp across the lower fifth as the ruler; the 2024 cloud (1/333 of today's volume) over them on the left third, already swelling; today's cloud's silhouette as a faint lighter sky shape it grows into | (2200.0, -2600.0, 70.0) b309 p+3.8 | 60 |
| KF06 | 0:21.0 | 6-7 | everything people have written in public rises from real windows and gathers into one band | over the harbour mouth, 35 mm, 6 deg up: the quay fronts a strong diagonal across the lower third; pages rise from named windows in four non-crossing streams converging on the band forming at the cloud's foot; the cloud upper left, open sky right | (520.0, -300.0, 50.0) b296 p+3.6 | 35 |
| KF07 | 0:25.9 | 8 | people's text is a tenth of the month: one band at the foot of the cloud's height | nearer and lower than round 3, 45 mm from the south-east: the cloud fills 80 % of the frame height on the left two-thirds, the strip as its lowest tenth with a glint running along its top; the new-town towers in the lower right as the human ruler | (420.0, -1050.0, 170.0) b303 p+8.5 | 45 |
| KF08 | 0:33.0 | 9-10 | the month holds ten and two-thirds copies of people's text | swung 15 deg round to the south-east (3/4 on the face), 40 mm: the column of ten rows and a shorter two-thirds row stacked up the face, rows converging to the right as leading lines; the untouched cloud beside it; the coast city along the foot | (250.0, -1500.0, 330.0) b308 p+6.5 | 40 |
| KF09 | 0:37.4 | 11 | the same words come round again and again | pushed in at a raking angle along the rows, 45 mm: the rows run from the lower left into the face, the same snippets repeating row on row; the rows enter a soft opening in the cloud | (-700.0, -900.0, 470.0) b308 p+5.9 | 40 |
| KF10 | 0:40.7 | 12-13 | every token goes to work: the cloud's streams land on real roofs, hers first | high 3/4 over her mansard from the south-east, 28 mm, 8 deg down: her roof and skylights large lower right; token streams arc down from the cloud's base (upper left third) and land on her skylights with a warm bloom; the far city hazed into a skyline | (58.0, 2.0, 43.0) b301 p-2.1 | 28 |
| KF11 | 0:44.7 | 14 | her question comes back answered | her window from 11 m, 37 deg east of the normal, 60 mm, eye level with hers: she on the right third, the answer forming off her screen above the laptop; next door's lit window soft on the left | (8.7, 45.3, 21.6) b313 p-2.1 | 85 |
| KF12 | 0:46.0 | 15 | a voice becomes text | the same set-up panned 8 deg west and pushed 2 m: the neighbour at her rail in profile (left third), her phone voice leaving as token streaks that become "Running late."; her own window now soft at the right edge | (6.3, 44.1, 21.7) b320 p-2.9 | 85 |
| KF13 | 0:48.9 | 16 | a long document becomes a summary | trucked 6 m west along the facade, 55 mm, 30 deg east of room B's normal: the young man at his desk on the left third; the lease's pages fan up off his laptop toward the window head and condense into the two-line summary | (0.3, 43.0, 21.2) b327 p-0.7 | 85 |
| KF14 | 0:50.8 | 17 | words written in one language are read in another | pushed in and swung 10 deg onto the grandfather in his armchair at the same window, 70 mm, lower: he holds the postcard to the light (right third); "Llego el martes." lifts off the card and re-forms as "I arrive on Tuesday." | (-2.4, 45.6, 21.3) b319 p-1.5 | 70 |
| KF15 | 0:55.8 | 18-19 | the single jobs multiply into every window on both banks | lifted and backed out over the river, 35 mm, 11 deg down: the north bank's fronts recede right as a diagonal; words rise from windows in depth on both banks (near large, far small, never overlapping) toward the cloud on the left third | (52.0, -40.0, 66.0) b288 p-2.0 | 35 |
| KF16 | 0:59.2 | 20-21 | one stream does all of this | higher over the mouth, 24 mm, 5 deg down: one trunk of tokens leaves the cloud's base (upper left third) and branches like a delta to roofs across the city; the real river below draws the same shape | (170.0, -150.0, 150.0) b296 p+3.0 | 24 |
| KF17 | 1:04.0 | 22 | the electron stream and the token stream: two general streams feeding the same city | low over the water north-east of the station looking into the afterglow, 24 mm: the station large on the left third (stacks, hall, steam, backlit), its pylon line a diagonal into the port office right of centre; the cloud on the right third with its token arc leaving the base edge into the same block; sky between the two sources; a collier in the near water | (330.0, -600.0, 22.0) b268 p+6.0 | 24 |
| KF18 | 1:10.0 | 23 | humanity and its machines, at this scale | climbing out over the sea, 26 mm, 11 deg down: the coast city, harbour, station and ships across the lower half, the cloud over the city on the left third, the coast running on to the horizon | (900.0, -1500.0, 430.0) b292 p+0.5 | 26 |
| KF19 | 1:13.4 | 23-24 | take it in: our city and its cloud on the coast | high south-east of the city over the sea, 28 mm: our coast and river anchored in the lower third, the cloud over the city, the land running to a soft horizon | (6000.0, -5200.0, 2600.0) b299 p-9.2 | 28 |
| KF20 | 1:16.4 | 25 (industrial) | the industrial revolution multiplied physical power: one electron web from each station | from over the sea south-east of the coast, 30 mm (the proof's view turned to the film's sea side, the cloud at its one size): the inland station left, ours right, the current running out to every town as a travelling warm wave | (9000.0, -19000.0, 5200.0) b308 p-10.3 | 30 |
| KF21 | 1:20.2 | 25 (cognitive) | a cognitive revolution: the same towns fill with honey light and send it up to one forming haze | descending toward the coast, 30 mm: the same towns warm from within and rise as soft honey columns; the one cloud right of centre over our city | (3600.0, -5600.0, 1500.0) b304 p-1.8 | 30 |
| KF22 | 1:25.0 | 26 | time runs back: the afterglow drains, the streams climb away into a thinning cloud; one thread stays | low on the riverside lane, 24 mm, looking up 14 deg: the old-town fronts along the lane a strong diagonal, the spire against the draining sky, the 2017 house on the right third with one thread coming down into its window | (-1290.0, -62.0, 17.0) b309 p-0.8 | 24 |
| KF23 | 1:27.2 | 27 | the trail leads back to one window in 2017 | 4.5 m off the 2017 house, 35 mm, 3/4 from the east: its lit window on the left third, the thread entering it and lighting the paper on the desk; ochre plaster, reveals, shutters, a door case and bikes on the lane below | (-1347.6, -11.5, 9.0) b318 p-5.6 | 35 |
| KF24 | 1:31.2 | 28 | the paper itself | from the open window over his shoulder onto the printout he reads seated by the window, 85 mm: the title printed on the page (recognition size, about 33 px: the narration speaks it; no caption), his thumb on the margin, a pencil, the coffee cup; the lamp pool. The camera stays in the window opening (R4-P2) | (-1351.2, -8.2, 8.9) b320 p-37.8 | 78 |
| KF25 | 1:36.0 | 29 | the long hope: machines that understand and translate | 3/4 across the table from the window corner, high, 40 mm, 8 deg down: dictionaries open on the table (foreground), the team, the board on the far wall with three translations whole and readable | (-1350.5, -7.3, 9.3) b317 p-8.6 | 40 |
| KF26 | 1:40.0 | 30 | a sentence with its next word missing, then predicted | behind her shoulder at 30 deg to the board, 40 mm: "She poured coffee into her ___" and "cup" filling; her marker below the word, elbow bent | (-1353.0, -4.6, 8.8) b322 p-1.2 | 40 |
| KF27 | 1:44.4 | 31 | a team builds a new design around attention | swung 15 deg round, 32 mm: the board fills 60 % of the frame; she draws the arc between the two stacks; two colleagues watch from the table (left third) | (-1352.6, -4.9, 8.8) b318 p-1.7 | 32 |
| KF28 | 1:49.0 | 32 | the earlier words that matter light up and count more | nearer and lower, 45 mm: arcs from "poured", "coffee", "her" land on "cup"; her hand finishes the last arc above the word, never over it | (-1353.4, -5.0, 8.8) b326 p+0.2 | 45 |
| KF29 | 1:54.0 | 33 | the Transformer is born and takes in vast collections of text | backed out to the window corner, 26 mm: two streams of words pour in through the two windows over the team into the board's stacks, which glow from within (the board's own light on their faces) | (-1351.2, -6.6, 9.0) b316 p-2.4 | 26 |
| KF30 | 1:58.4 | 34 | today: the motes leave the window and carry the T into the one cloud reborn over the city | out over the lane, 32 mm, looking up 12 deg: the 2017 house lower left; the motes rising and forming a clean T over the old roofs; the afterglow returns and the cloud re-forms upper left; down the lane a present-day window with a chat answer on screen | (-1318.0, -26.0, 14.0) b319 p+11.4 | 32 |
| KF31 | 2:02.6 | 35 | one ability grows into another | over the old town looking north-west, 28 mm: one next-word stream reaches the lane, and from where it lands a second, branching flow grows along the streets to the roofs; the cloud upper left with a lit rim | (-860.0, -300.0, 95.0) b297 p-6.9 | 28 |
| KF32 | 2:06.9 | 36 | next-word prediction became agentic systems doing jobs | over the harbour water, 26 mm, 3 deg down: a ship-to-shore crane lifting a box (left third), trucks leaving the gate, the port office's lit screen ticking a list; one kind of thread from the cloud starts each job | (115.0, -470.0, 32.0) b311 p-1.9 | 26 |
| KF33 | 2:11.0 | 37 | from 2017 to today: the river laid out as the path the series follows | south-east of her block over the water, 28 mm: today near (her block on the right third, lit), the river path running away left through the city to the old town, the spire and the 2017 lane far under the cloud | (75.0, -60.0, 34.0) b312 p-5.7 | 28 |
| KF34 | 2:15.4 | 38 | how to use it and how to live through it | the family at their kitchen table one floor below hers, 55 mm, 3/4 from the east: the boy whole at the table's near end with his phone, the mother glancing at it, the father passing the dish; steam, the pendant on its cord | (7.4, 45.0, 18.5) b325 p-3.5 | 55 |
| KF35 | 2:17.6 | 39 | back to one person, one question | closer and higher than KF01, 70 mm, looking down 12 deg: her face lit by her phone; the word "river" leaving the screen | (6.0, 46.6, 22.6) b329 p-6.1 | 62 |
| KF36 | 2:21.6 | 40 | the open question: can a word become numbers and keep its meaning? | low over the water, 2 m up, 28 mm, looking up 6 deg: the river's ripples carrying window reflections across the lower third; "river" rising over the water; her lit window small and high on the right; the cloud's edge at the top; the sky left open for the question | (30.0, -6.0, 2.5) b321 p+9.1 | 28 |

### R4.3 Path (path3.py --keys keys4; table in path3-r4.txt)

Same measure as round 3 (p95 image speed of the frame's points along a C1 path and image-travel timing; strict with
and without the region grid). With keys4 the cloud's points are the proof's one cloud and the 2017 office is sampled by
area as built in round 4 (path3.OFFICE4). Caps: 700 px/s, 8 deg/s.

| Leg | dt s | travel m | near A m | near B m | image travel px | mean px/s | peak px/s | peak yaw deg/s | peak pitch deg/s | flag |
|---|---|---|---|---|---|---|---|---|---|---|
| KF01->KF02 | 4.8 | 50 | 12.4 | 61.9 | 2219 | 462 | 692 | 6.9 | 4.3 | ok |
| KF02->KF03 | 2.7 | 94 | 68.7 | 338.6 | 279 | 103 | 169 | 4.5 | 5.5 | ok |
| KF03->KF04 | 3.3 | 2229 | 338.6 | 1149.9 | 1780 | 539 | 687 | 6.4 | 5.7 | ok |
| KF04->KF05 | 2.3 | 1472 | 1149.9 | 2624.7 | 578 | 251 | 332 | 4.1 | 3.3 | ok |
| KF05->KF06 | 7.1 | 2848 | 2624.7 | 550.2 | 1004 | 141 | 189 | 3.5 | 0.7 | ok |
| KF06->KF07 | 4.9 | 766 | 550.2 | 2202.3 | 1324 | 270 | 344 | 3.7 | 1.5 | ok |
| KF07->KF08 | 7.1 | 507 | 2202.3 | 2416.6 | 282 | 40 | 72 | 1.0 | 0.4 | ok |
| KF08->KF09 | 4.4 | 1132 | 2416.6 | 2245.9 | 387 | 88 | 155 | 0.9 | 1.0 | ok |
| KF09->KF10 | 3.3 | 1253 | 2245.9 | 78.5 | 1679 | 509 | 627 | 3.3 | 3.2 | ok |
| KF10->KF11 | 4.0 | 69 | 79.3 | 12.8 | 2222 | 555 | 588 | 5.5 | 2.5 | ok |
| KF11->KF12 | 1.3 | 3 | 12.8 | 13.3 | 541 | 416 | 459 | 5.5 | 0.8 | ok |
| KF12->KF13 | 2.9 | 6 | 13.3 | 13.5 | 1285 | 443 | 475 | 5.2 | 1.2 | ok |
| KF13->KF14 | 1.9 | 4 | 13.5 | 12.0 | 962 | 506 | 533 | 6.2 | 0.7 | ok |
| KF14->KF15 | 5.0 | 111 | 12.0 | 231.5 | 2869 | 574 | 689 | 7.9 | 0.9 | ok |
| KF15->KF16 | 3.4 | 182 | 231.5 | 461.1 | 520 | 153 | 229 | 3.8 | 2.8 | ok |
| KF16->KF17 | 4.8 | 494 | 461.1 | 410.1 | 1551 | 323 | 390 | 7.7 | 1.8 | ok |
| KF17->KF18 | 6.0 | 1141 | 410.1 | 1286.4 | 708 | 118 | 174 | 4.7 | 1.9 | ok |
| KF18->KF19 | 3.4 | 6664 | 1286.4 | 7126.4 | 769 | 226 | 248 | 5.4 | 5.4 | ok |
| KF19->KF20 | 3.0 | 14360 | 7126.4 | 19391.4 | 667 | 222 | 230 | 4.3 | 2.5 | ok |
| KF20->KF21 | 3.8 | 14913 | 19391.4 | 5126.7 | 910 | 239 | 302 | 4.2 | 7.6 | ok |
| KF21->KF22 | 4.8 | 7535 | 5126.7 | 85.9 | 2012 | 419 | 489 | 6.2 | 2.9 | ok |
| KF22->KF23 | 2.2 | 77 | 73.4 | 5.1 | 1236 | 562 | 590 | 7.6 | 11.3 | ok |
| KF23->KF24 | 4.0 | 5 | 4.8 | 1.5 | 2474 | 619 | 636 | 3.7 | 13.7 | ok |
| KF24->KF25 | 4.8 | 1 | 1.5 | 6.4 | 2613 | 544 | 672 | 1.0 | 8.9 | ok |
| KF25->KF26 | 4.0 | 4 | 6.4 | 4.8 | 398 | 100 | 163 | 1.6 | 2.4 | ok |
| KF26->KF27 | 4.4 | 1 | 4.8 | 4.7 | 360 | 82 | 101 | 1.6 | 2.1 | ok |
| KF27->KF28 | 4.6 | 1 | 4.7 | 4.9 | 612 | 133 | 151 | 2.1 | 0.7 | ok |
| KF28->KF29 | 5.0 | 3 | 4.9 | 4.3 | 880 | 176 | 185 | 2.7 | 4.2 | ok |
| KF29->KF30 | 4.4 | 39 | 5.5 | 32.1 | 718 | 163 | 213 | 5.6 | 6.6 | ok |
| KF30->KF31 | 4.2 | 540 | 407.7 | 289.7 | 1271 | 303 | 348 | 6.0 | 6.2 | ok |
| KF31->KF32 | 4.3 | 992 | 289.7 | 234.9 | 1764 | 410 | 443 | 4.9 | 3.3 | ok |
| KF32->KF33 | 4.1 | 412 | 235.1 | 126.7 | 1187 | 290 | 350 | 3.7 | 1.2 | ok |
| KF33->KF34 | 4.4 | 126 | 127.2 | 12.7 | 1962 | 446 | 478 | 5.3 | 1.0 | ok |
| KF34->KF35 | 2.2 | 5 | 12.7 | 10.0 | 993 | 451 | 490 | 4.9 | 2.4 | ok |
| KF35->KF36 | 4.0 | 61 | 10.0 | 62.7 | 2213 | 553 | 618 | 6.9 | 12.2 | ok |
legs 35, passing 35, failing 0

Forced by the path (numbers in the table): KF01's lens is 54 mm from 12.5 m (her about a quarter of the frame height):
at 60 mm the leg to KF02 peaked at 723 px/s, at 74 mm 802, at 90 mm 1,045 (KF02 is 4.8 s later and 25-40 m out). The
room frames KF11-KF13 are on 85 mm and KF14 on 70 (85 gave 809 px/s into KF15). The window approach KF23 -> KF24 ->
KF25 passes only with the title at recognition size (R4-S2: KF24 on 78 mm, 1.5 m from the printout, the title's true em 27 px) and the re-timed keys (R4-S3); KF25 is high (9.35 m) and looks down 10 deg so the pitch change out of the insert stays under the cap (at -4 deg the leg peaked at 725-735 px/s).

### R4.4 Per-frame results (checks from measure4/checks.json; self-scores are the builder's, at 1920 and 390 px, against a finished-film bar; not a review)

Text: em is the true em from the camera (sflib.em_factor sizing); contrast against the 2-6 px glyph ring (light type:
the reviewers' measure, p95 of the ring; dark board writing: ring median against the darkest third of the glyph mask,
because hand strokes 3-5 px wide leave no eroded core). Plain surface: the largest connected region whose 9x9 spread is
under 0.8 % of white, at 384x216. Streams: count and crossings on screen (0.0-0.92 of each path).

| KF | What the frame shows now, and what still holds it back | text | streams | largest plain | self |
|---|---|---|---|---|---|
| KF01 | tokens leave her laptop and rise out of the opening; she is about a fifth of the frame height (the path cap on KF01-KF02); the facade and shutters still take half the frame | - | 1, 0 crossing | 4 % | 4 |
| KF02 | her line on her mansard's slate, the cloud upper left, the river a diagonal, towers right; the slab tower stands close under the cloud's floor | hamburger near me? em 74, 8.5:1 | 2, 0 crossing | 0 % | 6 |
| KF03 | the six pieces read over the roofs (quiet stage behind them); their token streams are faint at 1080 and lost at 390 px; the city behind is bright haze ("ham" p99 3.9) | ham em 92, 5.1:1, 4 px bright within 16; bur em 92, 6.1:1; ger em 92, 4.3:1; near em 92, 4.4:1; me em 92, 4.4:1; ? em 92, 4.4:1 | 7, 0 crossing | 0 % | 5 |
| KF04 | low over the sea, the headland a dark foreground across the right, the cloud left over the city, the stacks and lighthouse above the headland; the headland is a smooth lump without rock detail | - | 1, 0 crossing | 3 % | 5 |
| KF05 | the 2024 cloud (1/333 by volume, 122 px) inside the faint silhouette of today's; stacks and towers as the ruler in the lower fifth; much sky | - | - | 1 % | 6 |
| KF06 | the strip forming at the cloud's foot and a city flow; the strip is small and the pages read as tokens, not paper | - | 1, 0 crossing | 0 % | 4 |
| KF07 | the strip as the cloud's lowest tenth, a warm translucent band; it reads as a thin band, the glint is faint | - | 1, 0 crossing | 0 % | 4 |
| KF08 | ten identical rows and a two-thirds row stacked up the cloud; they stand in front of the cloud as a list, not on its face | - | - | 0 % | 4 |
| KF09 | the rows raking along the cloud's south face with tokens along them; schematic | - | - | 1 % | 4 |
| KF10 | her mansard large lower right, streams from the cloud's base landing on roofs; her skylights small, streams faint | - | 2, 0 crossing | 1 % | 5 |
| KF11 | the neighbour on her balcony left, her window right with the answer above her laptop; the answer has the room lamp within 16 px (check fails) | Quay Diner em 68, 6.2:1, 73 px bright within 16; 400 m em 68, 8.7:1, 80 px bright within 16 | 1, 0 crossing | 2 % | 5 |
| KF12 | one set-up panned to the neighbour: "Running late." over her opening, her voice as tokens; her own window soft right | Running em 66, 7.1:1; late. em 66, 9.9:1 | 1, 0 crossing | 4 % | 5 |
| KF13 | room B: the summary in four lines inside the opening, the young man at his laptop, pages as tokens; people small | 12-month em 64, 10.0:1; lease, em 64, 8.9:1; 60 days' em 64, 7.4:1; notice em 64, 3.9:1, 679 px bright within 16 | 3, 0 crossing | 4 % | 4 |
| KF14 | pushed onto the grandfather: "I arrive on Tuesday." in the opening; the Spanish card line is partly hidden by the jamb | I arrive em 64, 10.6:1; on em 64, 10.5:1; Tuesday. em 64, 6.0:1, 251 px bright within 16; Llego el martes. (reco em 50, 3.9:1 | 1, 0 crossing | 3 % | 4 |
| KF15 | words rise from windows on both banks in depth along the river; words near the horizon sit on bright haze | - | 6, 0 crossing | 0 % | 5 |
| KF16 | one trunk leaves the cloud's base and branches like a delta to roofs: "one stream" reads | - | delta 3 branches | 0 % | 6 |
| KF17 | into the afterglow: the station backlit on the left (stacks, steam), the cloud right, its token arc to the port office; the electron line is faint and the steam reads as a column of balls | - | 2, 0 crossing | 1 % | 6 |
| KF18 | the climb: coast city, steam, the cloud; the land runs to a hazed horizon (no world edge) | - | 1, 0 crossing | 0 % | 5 |
| KF19 | region from 2.6 km over the sea: our coast, the station's plume, the cloud over the city; night has arrived (unscripted 3.4 s jump from KF18) | - | - | 9 % | 5 |
| KF20 | two stations' electron webs from the sea side, the one cloud over our city at its true size (about 140 px) | - | - | 17 % | 6 |
| KF21 | honey columns from the towns; too close to KF20 in look; the cloud large | - | - | 11 % | 4 |
| KF22 | the rewind on the lane: the ochre 2017 house among old fronts, the spire, the draining sky, one thread down to its window | - | 2, 0 crossing | 8 % | 5 |
| KF23 | the 2017 window from 4.5 m: plaster walls, shutters, two lit windows; still a flat wall with blown windows (no interior, no lane) | - | - | 59 % | 2 |
| KF24 | over his shoulder from the open window onto the printout: the title printed (27 px, recognition), two-column body; dark, his hand reads as a blob | Attention Is All You N em 27, 2.5:1 | - | 77 % | 3 |
| KF25 | the team, the board with three translations whole (47 px), dictionaries on the table | Le chat est sur le tap em 48, 4.1:1; Die Katze ist auf der  em 47, 4.1:1; The cat is on the mat. em 47, 3.3:1 | - | 20 % | 5 |
| KF26 | the sentence and "cup" in the blank (65/94 px), her marker hand at the right | She poured coffee into em 65, 4.0:1; cup em 94, 4.5:1 | - | 39 % | 5 |
| KF27 | the two stacks with the arc between, "attention" (64 px), her drawing | attention em 64, 4.1:1 | - | 36 % | 5 |
| KF28 | arcs from earlier words land on "cup" (70 px); the stacks above | She poured coffee into em 70, 3.9:1 | - | 36 % | 5 |
| KF29 | two streams of tokens pour in through the windows to the board, which glows; the team in its light | - | 6, 1 crossing | 17 % | 4 |
| KF30 | the T over the old roofs, motes from the 2017 window, the cloud re-formed; the house roof is a large flat slab; T contrast under 4.5 | T em 160, 3.4:1 | 1, 0 crossing | 9 % | 3 |
| KF31 | one stream lands on the lane and a second flow grows along the ground to roofs; the park reads as a flat green field | - | 3, 0 crossing | 13 % | 4 |
| KF32 | the harbour: crane, containers, the port office, threads to each job; the jobs are small in frame | - | 4, 0 crossing | 18 % | 4 |
| KF33 | her block lit on the right, the river running back to the old town and the spire, the cloud over it: the path of the series | - | 1, 0 crossing | 2 % | 6 |
| KF34 | the family at their table one floor below her (mother and son visible, the father half hidden); "Bus 12 at 7:40." off the boy's phone | Bus 12 em 66, 8.8:1; at 7:40. em 66, 6.0:1 | 1, 0 crossing | 8 % | 4 |
| KF35 | her at her window, "river" leaving her phone screen | river em 96, 11.0:1 | 1, 0 crossing | 11 % | 5 |
| KF36 | low over the river: "river" over the far bank, her lit window high right, the cloud's edge upper left; no reflection of the word | river em 112, 6.8:1, 3 px bright within 16 | - | 8 % | 5 |

Mean self-score 4.6 / 10 (round 3 self 4.8, round 3 review 3.67). Frames I would put at 6: KF02, KF05, KF16, KF17, KF20, KF33.
Checks that fail: KF03 "ham" (4 px bright within 16 px, ring p99 3.9); KF11 the answer has the room lamp within 16 px;
KF25-KF28 board writing 3.3-4.5:1 by my dark-text measure (below 4.5 except "cup"); KF30 the T 4.3:1; KF36 "river" 3 px
bright within 16 px; KF29 one stream crossing; KF24 the printed title is 27 px (recognition, by decision R4-S2);
KF23 0.59 and KF24 0.92 of the frame in one plain region (KF23 the wall; KF24 the dark jumper and room).

### R4.5 Honest doubts

- **The bar is still not met.** The look is now one look across all 36 frames (the proof's kit), and every camera was
  designed for its line, but most frames are not yet a finished, appealing film frame. Strongest: KF02, KF05, KF16,
  KF17, KF20, KF33. Weakest: KF23 (a flat wall with blown windows), KF24 (dark insert), KF30 (T over the cloud, a
  roof slab), KF06-KF09 (people's text as planar rows in front of the cloud, not on its face).
- **The path cap against people's size.** Under 700 px/s the window rooms cannot be framed as tight as the reviewers
  asked (35-45 % of the height): KF01 is on 54 mm from 12.5 m (she is about a fifth of the height), the room frames on
  70-85 mm. Tighter needs more time on the legs into and out of the rooms (a voice-timing change) or a cut-free
  "through the glass" move the path measure does not yet credit.
- **The 2017 title** is printed on the paper at recognition size (27 px), not must-read: no continuous move from the
  region reaches the 0.5 m a readable printed title needs (R4-S2). The narration speaks it.
- **The city mid and far ground** is still the proof's city kit (boxes with window grids) seen from new angles; the
  quiet-stage rule now unlights windows behind type, but the "skyline, not a sea of windows" note still bites in
  KF03, KF15, KF18 and KF32.
- **Tokens in stills** are 2.0-2.6 px streaks (the proof's token language): they read at 1080 and in motion, but at
  390 px most streams vanish; KF03's and KF10's streams are hard to see even at full size.
- **Colour script**: dusk (KF18) to night (KF19) happens in one 3.4 s climb and is not yet a scripted change; KF21
  (cognitive) is too close to KF20 in look.
- **Measures that are mine**: the dark-text contrast method (hand strokes too thin for the reviewers' eroded core),
  the plain-surface metric, and the stream gaps; none checked by a reviewer. No moving tests or in-betweens were
  rendered this round, so the legs are proven only kinematically (path3), not by eye.
- **Faces and tokens**: every token path starts 5-10 cm off its screen, phone or card and rises away from the face
  (by construction); this was not measured on the renders as the proof measured KF12.
- **Not rebuilt**: no .blend was saved this round (each frame is rebuilt by its script in 6-80 s); `keyframes.blend`
  and `measure.json` are round 2's, round 3's record is `measure3/`, round 4's is `measure4/` and the scripts.
- **Kit use**: no proof kit script was modified. `r4region.py` is a copy of the proof's `p_kf20.py` (changes listed
  in its header); `r4lib.py` re-implements P_KF02's city, ground, river, quay, tree and lamp sections as functions
  (same rules, camera-agnostic) and calls pkit, pfacade, ptowers, pcloud, pregion and pfigure read-only.

---

## R3. Round 3 (after the client's 10/100 on the visuals; Revision 8.4)

Round 3 rebuilds every key frame with the style bible's kit (Cycles, the bible's painted light: emission colour model plus
a Toon key for cast shadows, 16 spp, no denoiser, rendered at 1920x1080) and applies the production lead's Revision 8.4.
Scripts: `r3run.py` (driver), `r3lib.py` (kit), `r3frames.py` (per-frame overrides), `r3sets.py` (her block, rooms),
`hero3.py` (the hero cloud), `bpeople3.py` and `cloud2.py` (05-keyframes copies of the bible's scripts, changes stated in
their headers), `keys3.py` (cameras), `path3.py` (path measure), `text3.py` (text check), `sheet.py` (contact sheet).
Rebuild: `MESA_SHADER_CACHE_DISABLE=true python3.13 scripts/hero3.py --bake`, then
`RES=1920 scripts/r3batch.sh 1 2 ... 36`, `python3 scripts/text3.py`, `python3 scripts/sheet.py`, `python3 scripts/path3.py`.

### R3.1 Staging decisions (story director; keys3.py rows)

| Row | Frames | Decision | Why |
|---|---|---|---|
| S1 | KF01, KF02 | Her window from 12.5 m (was 4.7 m); the key at 0.8 s in the pre-roll | The 4.7 m start made the pull-back the film's fastest passage |
| S2 | KF11-KF14 | Two rooms, two people each, one 4.5 m move between them over 3.0 s | Four room keys in 7 s had four compositions to cross; two rooms are two set-ups |
| S3 | KF19-KF22 | The climb tops out at 8 km (was 25 km), the dive passes 1.1 km over the coast | The 25 km apex needed a 22 km dive in 3.8 s |
| S4 | KF23, KF24 | The 2017 window from 10 m, then 4 m outside the open window | The title lifts into the opening at a readable size without entering the room |
| S5-S7 | KF33-KF36 | Up the river from south-east of her block; the family one floor below; KF36 low over the water 50 m off her block (was 106 m) | Shorter legs for the closing crane |
| S8 | KF06 | Bearing 298 (296 in the first pass) | The 7.1 s turn from KF05 peaked at 8.0 deg/s under the strict measure |
| S10 | KF02 | Bearing 305, pitch +7, 24 mm (was 312, -1, 26) | The hero cloud stands up the river: its base edge and lit body in the top half, her window and the canyon below |
| S11 | KF07 | 35 mm (was 24) | The whole hero cloud at about 45 % of frame width so the strip at its foot reads as a tenth of the face |
| S12 | KF17 | 24 mm, pitch +9 (was 28, +4) | Station left, hero cloud right, both whole; the empty sea cut from 35 % to about 30 % |
| S13 | KF01, KF11-KF14, KF34, KF35 | Room keys on 85 mm (KF01 74, KF14 78) | The person who acts at 35-45 % of frame height; 85 mm put KF01->KF02 at 749 px/s and KF14->KF15 at 716, so those two ends ease the lens |
| S14 | KF21 | Pitch -9 (was -18) | The land to the horizon with each town's thread and cloud fills the frame; the built city seen from straight above (its street plates) stays out |

### R3.2 Path (path3.py; table in path3-r3-strict.txt)

The measure is at least as strict as round 2's path_check.py: the peak image speed is the 95th percentile of the screen
speed of the world points inside the frame, along a C1 path and a C1 timing through the keys. Each step takes the larger
p95 with and without the 1 km region grid (the grid's slow far points can only lower a p95). Round 3 makes it stricter:
- the hero cloud's own mesh points (40,000, from the bake) replace the old deck for every leg up to KF30;
- her block's south facade is sampled by area (0.5 m grid), not by vertex: a flat facade has few vertices, so at 85 mm
  the room keys' nearest surface had dropped out (near B read 414 m for KF34 instead of 14).

**Result: 35 of 35 legs pass.** Image speed under 700 px/s on every leg (highest: KF01->KF02 679, KF33->KF34 about 610,
KF10->KF11 650). Yaw under 8 deg/s on every leg (highest: KF05->KF06 8.0 rounded, 7.96 unrounded; KF01->KF02 7.5).
No leg needs the 10 deg/s orbit allowance.

### R3.3 The hero cloud (Revision 8.4; hero3.py)

- **R3-C1 Design.** One cumulus by stated masses, grown with the bible's rules (three generations of heads on each parent's
  exposed cap, SDF union, squash 0.8 about the 300 m base): a five-mass east face in two tiers, six body masses over the
  mid city and old town, two crown masses west of centre, two four-mass buttresses on the face. Measured on the mesh: x
  -3,296 to -581 m, y -1,057 to 1,986 m, base 300 m (pouches to 244 m), face top about 1,100 m, crown 1,724 m; base
  footprint 4.67 km2; 734,000 vertices, closed (0 boundary edges); baked once in 11 s to `bake/hero_cloud.blend`
  (44 MB, gitignored) and appended by every Act 1-3 frame (one mesh: one design).
- **R3-C2 Base.** At city scale the bible's base read as a slab under the cloud from the sea. Three causes, three fixes:
  the pouch sag pulled the foot band down as a vertical skirt shaded as a downward face (sag 0.08 r under a roll band
  of 0.18 r, so sag < band everywhere); the thin-edge lift made the whole underside lighter than the side's foot (base no
  lighter than the foot shade); the soft silhouette alpha let the warm sky through the base seen edge-on (a downward
  base is opaque: `cloud2.mat_cloud2(base_opaque)`). Glow pools at half strength (from below they drew long orange
  smears), the painted cleft at 0.02 (from under the base the third-generation heads drew rings).
- **R3-C3 Place.** First at the quay (face x 54): from her window and street the base was a lid overhead (KF02, KF10).
  Moved 700 m west and 500 m north: the face rises over the mid city's edge about 650 m west of her block, the cloud
  stands up the river ahead of every Act 1 camera (bearings 305-320), and from the thesis camera the station (bearing
  301) and the cloud's face (321) stand side by side. Threads to blocks outside the base arc in from its east edge (her
  skylights, KF10; the port office, KF17), one source and one destination each, never crossing.
- **R3-C4 Buttresses.** The strip (lines 6-8) and the column of ten and two-thirds rows (lines 9-11) run between two
  buttresses on the face (y 100 and 760): every row comes out of one and goes into the other, none ends in open sky.
- **R3-C5 One design everywhere.** May 2024 (KF05) is one small cumulus of the same design where the hero will stand:
  volume ratio from the meshes: hero 3.684 km3, the 2024 cloud 0.0111 km3 (384 m wide), ratio 333 (line 5: more than 300). The newborn seed (KF30, KF31), each town's cloud (KF21) and the steam
  wisps (KF17, KF18) are drawn with the same cloud rules (the layout's sphere clusters are gone). Act 4 keeps the
  spreading deck of big lobes (r3lib.deck) as the hero's grown state.

### R3.4 People (bpeople3.py)

- **R3-P3 Her design fixed once** (Revision 8.4): a jaw-length bob with side curtains over the ears and a turned-under end,
  a full back, a side-swept fringe crossing the cap; a slimmer neck, lashes, a rose lip line. The same mesh in every
  frame (CAST 'her'; 'mother' = her). Checked on a turnaround (`frames/her_test.png`): reads as a woman at every angle.
  Trousers taper with a knee; skirts A-line with a calf; the sleeve's root sits under the shoulder slope (a deltoid
  mass was tried first and read as shoulder pads; dropped).
- **R3-P4 She is the focal point**: in her rooms she takes the screen's and lamp's light a step stronger than the room
  (key 1.40 against 1.05, fill 0.42, a warm rim), and the rooms' walls are held at 0.58 of round 2's albedo.
- **R3-P5 Poses**: the 2017 team's seated reader holds the paper at chest height (it was over his face) and the chin hand
  is at the chin (it was on the crown).

### R3.5 Text (text3.py; measure3/text3.json)

- **R3-T1 True em.** Blender sizes a font so that its head-table yMax - yMin spans the size (sflib.em_factor: Lora 1.433,
  Liberation Serif Bold 1.311). Round 2 set the Blender size to the wanted em, so every must-read text was 30 % smaller
  than logged (a logged 70 px was a 49 px true em). S.txt now sizes a must-read text by em x em_factor and logs the true
  em; KF03's capsules re-sized (true em 6.6 m, 66 px) and padded.
- **R3-T2 Contrast** is measured on the 1920x1080 render as the reviewers do: glyphs by an Otsu split inside the text's box
  (light or dark text found per text), core eroded 2 px, ring 2-6 px out, the ring's 95th percentile toward the text,
  WCAG ratio; halo check ring median against the 6-14 px band. Behind cream text the rooms are held dark (R3-T2 in
  r3sets.room); no halo, plate or glow is drawn behind any text.

### R3.6 World fixes

- **R3-W1** The headland: a rocky point with a cliff rim in three rock values, a grass dome with gorse bands along the
  contour and a pale path to the light (was a 28 x 6 facet plate).
- **R3-W2** The station's steam: a short wisp at each stack (two long plumes were tried and crossed the hero cloud in
  every sea view, reading as a second stream into it).
- **R3-W3** Region lights as round soft dabs, not square tiles; our city's lights in their own meshes, shown only where
  the built city is hidden (KF20); the industrial grid drawn 4.5 px wide where it is (was a 260-600 m band: white roads
  near the lens).
- **R3-W4** KF21: each town's own cloud in the cloud design; no second thread and cloud over our city (its cloud is the hero).
- KF29's board glow in 28 eased steps from the wall's own value (six stepped frames before).
- A lamp-less room (the family's, KF34) no longer fails to build.

### R3.7 Per-frame changes and self-scores (builder's own, at 1920 px and 480 px; not a review)

Text: 18 must-read texts on 13 frames, all at a true em of 63 px or more, inside title-safe, 5.4:1 to 16:1 against
their ring, no halo (`measure3/text3.json`). Scores /10 (round 2's own in brackets).

| KF | Change this round | Self-score |
|---|---|---|
| 01 | Her bob and lit figure, room darker, text inside the opening (12.7:1), 74 mm | 5 (5): she is about 28 % of frame height, not 35 % |
| 02 | Re-aimed to the hero cloud (S10); text over its dark base (5.9:1) | 4 (5): the base still fills the top third as a dark mass |
| 03 | Capsules at a true 63-70 px, centred, padded (6.3:1) | 5 (5) |
| 04 | The hero cloud from the sea; new headland | 6 (6) |
| 05 | The 2024 cloud, 1/333 of the hero by volume | 6 (5) |
| 06 | Strip and page streams at the hero's face foot | 5 (5) |
| 07 | 35 mm, whole cloud, strip at its foot | 4 (6): "a tenth" reads weakly; the face is a cumulus flank, not a wall |
| 08 | The column between the buttresses | 6 (6) |
| 09 | Rows come out of one buttress, go into the other | 6 (5) |
| 10 | Three arcs from the base onto her skylights | 4 (5): the cloud is a dark band at the top edge |
| 11-12 | 85 mm, her lit, texts inside the opening (16:1, 13.5:1) | 5 (5) |
| 13 | 85 mm from -5.0, the fan clear of his face and the summary | 5 (5) |
| 14 | Postcard beside his face, text inside the opening | 5 (5) |
| 15 | Unchanged staging; kit look | 4 (4): the speech rings still read as icons |
| 16 | The one cloud raining on the roofs under it | 4 (5): the rain stops where the base ends; the near city has none |
| 17 | Station left, hero cloud right, one token arc to the port office (S12) | 6 (5): the film's best parallel so far; the sea foreground is still flat |
| 18 | Steam wisp; hero cloud over the coast | 5 (5) |
| 19 | Unchanged camera | 3 (4): the city reads as a tile on a dark plain |
| 20 | Round light dabs, grid 4.5 px | 3 (4): near town lights read as white flowers; no terrain |
| 21 | Town clouds in the cloud design, pitch -9, no thread over our city | 4 (4) |
| 22-23 | Kit look | 4 (5): the unlit old-town windows are flat grey plates |
| 24 | Kit look; title 6.9:1 | 5 (6) |
| 25-28 | Team poses fixed (paper at chest, chin hand) | 5 (5) |
| 29 | Glow in 28 eased steps | 4 (4): one team member sits on no chair |
| 30 | Seed in the cloud design | 4 (5): the seed is cut by the top edge |
| 31 | Seed in the cloud design: one thread to the lane, a branching flow | 6 (3) |
| 32-33 | Act 4 deck of big lobes | 5 (4) |
| 34 | The whole family in frame; the mother is her (bob), 3/4 to the lens (12.6:1) | 5 (4) |
| 35 | "river" over the dark curtain (12.9:1) | 5 (4) |
| 36 | "river" low over the water (5.4:1) | 4 (6): the facade fills the frame; the word sits low |

Mean self-score about 4.8 (round 2's about 5.0 on its own scale, but this round is judged against a finished-film bar:
the kit look is applied everywhere, so faults that the grey box hid now show).

### R3.8 Honest doubts

- **The bar is not met.** No frame reads as a finished, appealing film frame at the reference's level. The cloud, her and
  the rooms are closer; the city (boxes, flat ground plates, flat window quads), the region frames (19-21) and the night
  old town (22-23) still read as procedural layout. They need modelled districts, ground materials and a painted
  region before any of them can.
- **The face as "the wall".** A cumulus has no flat wall: the column of rows stands in a bay between two buttresses,
  and the crown rises 600 m above the rows' top line, so "ten and two-thirds rows = the month" reads only for the
  face, not the whole cloud (KF07, KF08).
- **Low base.** The base stays at 300 m for the scale story; from her street (KF02, KF10, KF16) it is still a dark mass
  near the top edge, now at an angle with its edge and sky, but not a cloud in the sky above the city.
- **Rooms**: she is the brightest figure in her rooms but not 35-45 % of frame height in KF01 (28 %); the facade still
  takes about half of each room frame.
- **Render**: Cycles at 16 spp shows grain in the darkest night frames at full size; the Toon key's shadows are hard.
- **Not rebuilt**: `keyframes.blend` and `measure.json` are round 2's; round 3's record is `measure3/` and the scripts.

---

## R2. Round 2 (after review-keyframes-v1: 27/100)

### R2.1 Geography changes and why

| # | Decision | Why |
|---|---|---|
| G12 | Her block moves to the river mouth (north bank, block x -26..29, her window x 0, the four room windows 4.5 m apart west of it) | Lines 1-5 become one retreat straight back from her window out over the sea (along the view axis, never sideways past a facade); Act 4 ends at the harbour beside her block, so 2017 -> today is one move downstream. |
| G13 | Deck footprint: west edge ~2.8 km inland, south edge ~2.6 km south, face at x 60 running 40 km north; edges are rounded noses (ZC base+130, top radius 650, base radius 320) lit by the afterglow | Every westward city frame keeps the cloud's edge and a gap of sky in view (the review's "literal cloud" rule); from the sea the face still has no end. |
| G14 | Underside massing: cumulus cells at 190 m spacing, 55 m deep plus a ripple, smooth per-vertex shading, cells fading within ~770 m of the edge | v1's underside was a flat blotched ceiling with stair facets; the review's 35% rule. The surface itself is the art team's redesign; this is a placeholder with real massing. |
| G15 | Three breaks in the deck (lobed ellipses over the old and mid city) | Sky through the cloud in the high city frames; a cloud, not a lid. |
| G16 | A feeder pole line from the station to the port office on the quay (replaces v1's G6 underground ending, rejected by the review) | Line 22 needs one block fed by both streams; line 36 reuses the same block. One continuous electron path: stacks, substation, feeder, office. |
| G17 | The column of ten and two-thirds rows sits flush on the face, its top on the wall's top line; cloud heads trimmed behind it | v1's column floated in front of the wall. |
| G18 | Skyline: a harbour tower at the face's foot, a new-town tower cluster with set-back crowns, a mid-city dome hall, an old-town church spire, a town hall with clock tower; per-district grain (old town 46x40 m blocks and 9 m streets, mid-city courtyard blocks with trees, new town 72x60 m) | The review's "skyline of districts and landmarks"; v1 read as a sea of boxes. |
| G19 | The station moves onto the coast (turbine hall x -120..10, y -835..-777, stacks at x -145), coal yard inland, jetty and collier | Line 22 seen from the sea: station, feeder and rain in one frame. |
| G20 | The strip exists only for lines 4-11; after line 11 it and its copies have "passed into the cloud" and are hidden | Lines 12-40 never show the strip again; it would compete with the city. |
| - | Railing 0.9 m above the floor; lower floors' lit windows dimmed (22% lit) | The review: the railing hid the action; the hero floor must lead. |

Path rule this round: legs are measured by the image speed of what is in frame (`scripts/path_check.py`, p95 over the frame's sampled world points, cap 700 px/s) and peak yaw (8 deg/s target, 10 only for an orbit around a centred subject).

Depth range fix (found this round): frames with a 0.02 m near clip and a 30 km far clip lost sky faces (the dark "flag" triangles in v1 KF16/KF32/KF33). Near/far is now 0.02/15 km in the office, 0.2/30 km for low exteriors, 0.5/60 km above 60 m; under the horizon the sky takes the horizon colour so a far land seam never shows dark.

### R2.2 Per-frame changes and self-scores (builder's own scores, full size and 480 px; not a review)

| KF | Line | What changed in round 2 | Self-score | What still holds it under 7 |
|---|---|---|---|---|
| 01 | 1 | Her window at the river mouth, 35 mm, railing below her hands; query em 84 | 6 | Grey-box figure, no face acting; flat pier. |
| 02 | 2 | Pull-back over the mouth facing 298: her line rises, words leave windows on both banks | 6.5 | Words small at 480 px; facade repetitive. |
| 03 | 3 | Capsules under the cloud's lowest lobes, the line splitting into tokens (em 64) | 5 | The lip is a large dark mass; the split is small in frame. |
| 04 | 4 | Out at sea: the face runs north into haze, headland and lighthouse foreground | 6.5 | Cloud surface placeholder. |
| 05 | 5 | May 2024 as a thin bright film three tower-heights over the coast, the 300x growth as the film's thickness | 5 | The film still reads as a line until it swells in motion. |
| 06 | 6-7 | Seven parallel page streams rise from coastal windows to the strip's front (no crossings) | 4.5 | Still a band layout; the strip dominates the sky. |
| 07 | 8 | Whole wall at 3/4, top row inside, strip at its foot | 6.5 | Wall surface placeholder. |
| 08 | 9-10 | Ten and two-thirds copies flush on the face, top on the wall's top line | 6.5 | Strip text below 63 px on the far half (texture text). |
| 09 | 11 | Along the rows; a cumulus swallows the rows' far end | 6 | The swallowing cloud is a sphere cluster. |
| 10 | 12-13 | Her roof: hero threads land on three skylights; the far rim under the cloud's edge | 6 | Her roof among many; threads thin at 480 px. |
| 11 | 14 | Her room closer, answer in the opening (em 115), railing under the desk | 6 | Figure rigidity. |
| 12 | 15 | Next door: she speaks at the railing in profile; rings then words (em 101) | 6 | Rings read as a symbol. |
| 13 | 16 | Lower angle: lease pages leave past the window head (em 81) | 5.5 | Page stream reads as a column of cards. |
| 14 | 17 | He holds the card to the light (pose card_up); Spanish lifts, English forms (em 148) | 6 | Seated figure blocky. |
| 15 | 18-19 | Lifting off: rings become words along the north bank | 5 | Busy mid-ground; words small. |
| 16 | 20-21 | Over the mouth: one cloud raining on every roof, far rim lit, gap of sky; sky seam fixed | 5.5 | The far rain is a curtain of hairlines. |
| 17 | 22 | From the sea: station on the shore, feeder line and pulse into the port office, rain shaft into the same roof | 5 | The underside still reads as a lid from sea level; the hero block is small. |
| 18 | 23 | Climbing: the wall over city, harbour, station, ships | 6.5 | The climb's "humanity below" is small. |
| 19 | 23-24 | Above: the deck along the coast, its edge, a break, lights beyond | 5 | Deck top reads as sand (art team's cloud). |
| 20 | 25 | The industrial grid as blue-white lines between towns at night; this pass removed a flat 4.5x40 km plate (the local hill ridge, now hidden at region scale) and every grid segment that crossed open water | 5.5 | Town lights are blocky clusters; one grid line ends at the frame edge without a visible town. |
| 21 | 25 | "Cognitive": honey threads rise from every town to its own small cloud, visibly unlike the blue grid | 5.5 | Small clouds are sphere clusters. |
| 22 | 26 | The rewind: comet threads climb away; one stays on the 2017 building | 6 | Comet threads thin. |
| 23 | 27 | The lane: the thread into the two lit windows, ochre front among brick | 6.5 | Window small for the brightest point. |
| 24 | 28 | Over his shoulder: title (em 64), his thumb, a pencil mark | 6 | Paper layout generic. |
| 25 | 29 | The room: she writes the third translation, marker tip at its full stop (fixed this pass); the team reacts | 6.5 | Translations em ~45 px (recognition text, not must-read). |
| 26 | 30 | `reach` puts her marker on the "p" of "cup" (em 83) | 6.5 | Faces. |
| 27 | 31 | The attention motif first, then the stacks; she draws at the second stack's top block | 6.5 | Faces. |
| 28 | 32 | Arcs from "poured", "coffee", "her" land on "cup"; the ellipse 0.6 em clear of the words; her hand at the arc's end (em 63.3) | 6.5 | The sentence em is at the floor (63.3). |
| 29 | 33 | The board glows; words stream in over their heads | 6 | Incoming words compete with the board. |
| 30 | 34 | The motes and the stack glyph rise into a newborn cloud; a thread lands on a present-day flat with an unbranded chat window | 6 | The chat window is small. |
| 31 | 35 | One thread to the lane, then a branching flow to hand-picked roofs north of it (no crossings); turned to 294 for the path | 5 | The new cloud is a sphere cluster. |
| 32 | 36 | Re-sited over the water south-east of the harbour (24 mm, 322): threads land on the port office's checklist screen, crane 3 lifting a box over a truck, a truck at the open gate, a train pulling out west; skyline and cloud edge behind | 5.5 | Each job is small; the checklist screen ~70 px. |
| 33 | 37 | Up the river from the mouth (turned to 300): her block near and lit, the old town far | 5.5 | Empty water band at the foot of the frame. |
| 34 | 38 | Her neighbours at dinner; text moved off the lamp (em 95) | 6 | Figures. |
| 35 | 39 | Her, closer: one word typed, "river" (em 174) | 6 | Figure. |
| 36 | 40 | From the south quay: "river" rises over the water (em 81) | 5.5 | Her window small; the word is the only event. |

Builder's tally: 0 of 36 at 7 (v1 review: 0 of 36). Mean about 5.8. Every must-read text is em >= 63 px and inside title-safe (`measure.json`).

### R2.3 Path feasibility (round 2, `python3 scripts/path_check.py`)

| Leg | dt s | travel m | peak m/s | near A m | near B m | peak yaw deg/s | peak pitch deg/s | image speed p95 px/s (peak) | flag |
|---|---|---|---|---|---|---|---|---|---|
| KF01->KF02 | 3.4 | 57 | 33 | 4.7 | 63.1 | 8.3 | 3.3 | 875 | yaw img |
| KF02->KF03 | 3.0 | 270 | 177 | 63.1 | 412.0 | 4.1 | 5.3 | 463 | ok |
| KF03->KF04 | 4.0 | 2421 | 798 | 412.0 | 1116.8 | 7.9 | 1.8 | 503 | ok |
| KF04->KF05 | 2.0 | 1077 | 861 | 1116.8 | 1738.9 | 5.2 | 3.5 | 631 | ok |
| KF05->KF06 | 7.4 | 3100 | 500 | 1738.9 | 1468.6 | 5.7 | 0.5 | 357 | ok |
| KF06->KF07 | 4.9 | 2296 | 702 | 1468.6 | 2205.8 | 8.2 | 1.3 | 356 | yaw |
| KF07->KF08 | 7.1 | 995 | 279 | 2205.8 | 2705.2 | 1.9 | 0.9 | 160 | ok |
| KF08->KF09 | 4.4 | 2506 | 685 | 2705.2 | 484.2 | 7.9 | 3.5 | 318 | ok |
| KF09->KF10 | 3.8 | 905 | 311 | 484.2 | 55.1 | 8.1 | 5.5 | 880 | yaw img |
| KF10->KF11 | 3.1 | 52 | 33 | 55.1 | 3.9 | 10.5 | 2.8 | 2252 | yaw img |
| KF11->KF12 | 2.0 | 4 | 2 | 3.9 | 4.9 | 8.7 | 4.1 | 1307 | yaw img |
| KF12->KF13 | 2.0 | 5 | 3 | 4.9 | 5.2 | 3.5 | 9.8 | 1307 | img |
| KF13->KF14 | 2.6 | 6 | 4 | 5.2 | 3.3 | 6.7 | 12.8 | 975 | img |
| KF14->KF15 | 4.1 | 82 | 40 | 3.3 | 78.4 | 8.8 | 4.9 | 674 | yaw |
| KF15->KF16 | 3.6 | 166 | 59 | 78.4 | 237.1 | 4.4 | 1.4 | 265 | ok |
| KF16->KF17 | 5.4 | 1117 | 271 | 237.1 | 689.3 | 1.7 | 2.3 | 585 | ok |
| KF17->KF18 | 6.0 | 1153 | 383 | 689.3 | 1206.8 | 1.7 | 3.0 | 123 | ok |
| KF18->KF19 | 3.4 | 8188 | 4559 | 1206.8 | 8410.8 | 1.6 | 10.8 | 381 | ok |
| KF19->KF20 | 3.4 | 41328 | 18156 | 8410.8 | 49091.4 | 2.5 | 4.1 | 304 | ok |
| KF20->KF21 | 3.6 | 34799 | 18328 | 49091.4 | 14489.2 | 5.9 | 2.8 | 231 | ok |
| KF21->KF22 | 4.8 | 17023 | 7066 | 14489.2 | 268.3 | 3.4 | 2.2 | 1952 | img |
| KF22->KF23 | 2.6 | 362 | 242 | 268.3 | 20.7 | 4.8 | 5.3 | 801 | img |
| KF23->KF24 | 2.8 | 22 | 15 | 20.7 | 0.5 | 4.3 | 5.3 | 5605 | img |
| KF24->KF25 | 4.4 | 1 | 1 | 0.5 | 5.3 | 3.8 | 2.8 | 4027 | img |
| KF25->KF26 | 5.0 | 3 | 1 | 5.3 | 3.8 | 3.6 | 0.9 | 179 | ok |
| KF26->KF27 | 4.4 | 0 | 0 | 3.8 | 4.1 | 2.3 | 0.2 | 136 | ok |
| KF27->KF28 | 4.6 | 1 | 0 | 4.1 | 4.7 | 3.2 | 0.4 | 253 | ok |
| KF28->KF29 | 5.0 | 3 | 1 | 4.7 | 3.2 | 7.5 | 1.7 | 446 | ok |
| KF29->KF30 | 4.4 | 36 | 16 | 3.2 | 34.6 | 2.9 | 4.8 | 914 | img |
| KF30->KF31 | 4.2 | 587 | 180 | 34.6 | 396.7 | 5.4 | 2.7 | 241 | ok |
| KF31->KF32 | 4.3 | 911 | 270 | 396.7 | 232.9 | 8.5 | 4.4 | 747 | yaw img |
| KF32->KF33 | 3.7 | 414 | 161 | 232.9 | 243.1 | 9.5 | 2.9 | 669 | yaw |
| KF33->KF34 | 5.0 | 295 | 117 | 243.1 | 3.3 | 8.8 | 3.1 | 5162 | yaw img |
| KF34->KF35 | 1.8 | 4 | 4 | 3.3 | 3.4 | 8.0 | 3.4 | 2921 | yaw img |
| KF35->KF36 | 4.6 | 105 | 34 | 3.4 | 105.5 | 3.3 | 6.0 | 1303 | img |

Reading it: 17 of 35 legs pass both caps. Yaw: 7 legs are over 8 deg/s; 6 are 8.0-9.5 (inside the 10 deg/s orbit allowance only where the subject is centred: 31-34 are turns around the harbour and her block), and one is over 10 (KF10->KF11, 10.5, the drop from her roof to her window). Image speed fails in three families:
- **The room truck (KF11-KF14)**: 4.5 m between windows in 2.0-2.6 s with people at 35-45% of frame height is 975-1307 px/s whatever the path; fixes are geometric (two rooms per window pair, or a slower truck with KF12/KF13 merged) and need the story team's nod because they change what each line shows.
- **Pushes that end on a near surface** (KF10->11, 23->24, 24->25, 33->34, 34->35): the last metre into a window or the paper. Under 700 px/s needs either more time on the leg's end or a dissolve-free "through the glass" move; not solved this round.
- **The long dive** KF21->KF22 (1952): 17 km in 4.8 s ending 270 m from roofs.
KF05->KF06 and the sea legs are now comfortable; the v1 yaw spikes (17, 14, 12.5 deg/s) are gone.

### R2.4 Honest doubts

1. The underside still reads as a lid from sea level (KF17) and the cloud tops as sand from above (KF19-KF21); both wait for the art team's cloud surface.
2. Half the legs fail the image-speed cap; the room truck and the push-ins need geometry or timing changes beyond this frame pass.
3. KF06 is still a band layout; KF31's and KF21's clouds are sphere clusters; KF32's jobs read only at full size.
4. People are rigid placeholder figures: no faces, hands or acting. No frame can reach 7 on that alone.
5. KF20/KF21 were fixed late in this pass (a stray plate, a line over the sea); KF21's honey threads cross the deck's end at the right.
6. All scores are the builder's self-scores; a fresh reviewer should score before layout locks.

---

## 1. Geography decisions (v1 record: what changed from the shot plan, and why)

The one world is built by `scripts/geo.py` (numbers) and `scripts/world.py` (shapes). Every key frame sits in it; nothing is staged per shot except the people's poses, the texts and the moving characters (rain, words, pages, motes).

| # | Decision | Old plan | Why |
|---|---|---|---|
| G1 | **Deck base 300 m, top 1,100 m** (800 m thick; strip row 75 m and the 2024 film 2.4 m unchanged) | base 600 m | The wall frames (lines 7-10) need the whole wall, its strip and the city under it in one readable frame; at 600 m the city and base never fit with the wall at a size the strip text survives. A 300 m base is a real low stratocumulus over a coast; the hero line's climb is half as long (lines 1-3) and the ceiling reads as a ceiling over the city, with perspective, in every street-level frame. |
| G2 | **Her block faces the river** (south facade on the north embankment, top-floor window centre 21.5 m, x -150) | faced east over the quay | The opening crane rises up a real canyon (river below, two embankment fronts converging to the afterglow) instead of past a blank facade; the final word rises over the river she names. The river is the film's spine. |
| G3 | **French windows on her floor** (sill 0.45 m, slim railing, casements folded back inside) | 0.85 m sill, leaves open outward | People read from the waist up through the opening (hands, laptop, phone, dish); outward leaves read as a second row of windows. |
| G4 | **The 2017 building on the same (north) bank, 1.2 km upstream** (x -1350), its office on the second floor facing south over a riverside lane; an ochre plaster front among brick neighbours, door case, sign plate, bikes, lamp; a small square in front (no trees) | east-facing brick office, separate lane | Act 4 can travel downstream from 2017 to today along one bank; the building has an identity on the lane; trees no longer block the lane view. |
| G5 | **Power station on the coast south of the harbour** (turbine hall x -420..-290, y -835..-777, two 140 m stacks, coal heaps, tanks, collier jetty, a cooling-water canal to the sea), under the deck's edge | on the old town's south edge | The thesis frame can be shot from the sea with the station as a large foreground subject, its canal as the leading line, its lines running into the city under the rain; the climb of line 23 then starts beside the cliff face, not under the deck. Its plume stays under 260 m (base 300 m). |
| G6 | **Pylon lines end at substations on the city's south edge**; inside the city the current runs underground and on the lamps | three corridors into the city | Wires crossed the river canyon's vanishing point in the opening frames. |
| G7 | **No break in the deck**; line 23 climbs beside the cliff face | a break over the meadows | A hole in the ceiling showed as a pale blob in the opening frames; the climb beside the wall shows "this scale" directly. |
| G8 | **A rocky headland with a lighthouse** south of the harbour (x ~470, y -1780), a ferry on the bay approach | breakwater light only | A near foreground plane and a human-scale object for the sea frames (lines 4-5). |
| G9 | **Deck footprint organic** (west edge ~9-12 km inland on a wavering line, south edge ~-15 km, north edge on the bay shore at ~8 km), its land and bay edges taper down to the base over 1.4 km | rectangle to 25 km inland, bay at 3 km | From above (lines 23-25) it reads as one cloud field over this coast, not a slab; from the sea the east face still runs past both frame edges. |
| G10 | **City variety**: districts with their own heights, colours and roofs (old brick gables and chimneys, mid-city plaster, new-town stone with set-backs and roof plant), four landmark towers, river trees, bridges, lamps, harbour cranes and containers, meadows with paths | uniform grey boxes | The client's skyline note; the review's detail list (section 3). Far blocks still lack signs, awnings, cars; see section 5. |
| G11 | **Rain: one faint shaft per large roof within 1 km, beads only near**; far rain left to haze | a thread per roof everywhere | Thousands of bright threads made a bead curtain that competed with every subject. Layout keeps this density rule; style frames decide the far curtain. |

These change numbers the shot plan, boards and style frames rely on (base height, word law, rain fall time, the strip's height above the quay, the plant's place). Layout should adopt them or say which it rejects; the style frames SF1, SF2 and SF4 were made at the 600 m base.

---

## 2. The key frames (v1 record; round-2 changes in R2.2)

Common to the four room frames (KF01, KF11-KF14, KF34-KF35): camera 6.9 m off the facade, 25° off its normal from the south-east, 21.75 m up (0.3 m over the sitter's eye), 30 mm, the window right of centre; the near pier is the right frame edge, the next window to the left is the soft second plane; texts sit in the opening's upper half at em 64-71 px, inside title-safe. Text em values are measured from the render (`measure.json`).

### Act 1: the fact

**KF01, 0:01.2, line 1 "Did you know?"** (pre-roll from 0:00.0)
- Idea: one person types one question.
- Subject: her, at her laptop in her lit room; her question lifting into the opening.
- Camera: (-148, 50, 21.8), bearing 336, pitch -5, 30 mm.
- Composition: her window right of centre (right third), facade lines converging left to the neighbours' windows; foreground the near pier (right edge) and the string course; mid her room; background the next room. 
- Moves: her hands typing; "hamburger / near me?" (em 66 px) rising off the screen into the opening; lamp, plant.
- Scale: the railing, the desk, the next windows.
- People: her, seated facing the window, laptop light on her face; she reads, then lifts her eyes as the line leaves.
- Dressing needed: mug, book, plant on the sill, shelves on the east wall, picture, lamp, the lower-floor windows (curtains, plants, different lamps), the cafe sign below (unreadable).
- Connection: the camera is already easing back and left; it swings out over the river and turns 47° left to KF02 while the line rises (2.8 s; see section 3).

**KF02, 0:04.0, line 2 "Three point two quadrillion tokens are processed every month."**
- Idea: her one question is one drop among words rising from every window into one immense ceiling.
- Subject: the hero line "hamburger near me?" (em 64 px), upper middle third.
- Camera: (-133, 24, 24) over the river's north half, bearing 288, pitch +7, 24 mm.
- Composition: one-point river canyon; her block's front as the right foreground wall, the south bank as the left wall, converging to the afterglow under the far base (lower-left third); the underside fills the top 45 % and recedes; small words rise from windows on both banks (mid-ground, 20-40 px).
- Moves: the line rises (crane up with it), other words rise, trees sway; the camera cranes up behind the line.
- Scale: windows, trees, bridges receding, the landmark tower.
- Dressing: embankment lamps, cars on the quay road, boats moored, lit windows with life, bridge arches.
- Connection: crane up along the line, exponential (0.61/s in log height) to KF03 (3.6 s).

**KF03, 0:07.6, line 3 "A token is a word, or a piece of one."**
- Idea: at the cloud a word comes apart into its pieces.
- Subject: six honey capsules "ham bur ger near me ?" (em 64 px), upper middle.
- Camera: (-63, -97, 215), 40 m under the base, bearing 315, pitch +7, 24 mm.
- Composition: the underside recedes in perspective from the frame top to the afterglow band (lower third); the city's lights and river below the band; neighbouring words arrive at their own pockets (mid-ground, smaller).
- Moves: the split; the capsules rise into a glow pocket; other words arriving.
- Scale: the city below, the river's curve.
- Dressing (style): a lit glow pocket above the capsules; the underside's seams.
- Connection: one exponential pull-back east and down, out from under the cliff's edge (camera faces back west-north-west the whole time), to KF04.

**KF04, 0:11.0, line 4 "And that number is Google alone, by Google's own count."**
- Idea: the whole cloud is one company's month, and its end cannot be seen.
- Subject: the deck's cliff face, towering at left and receding north along the coast to the horizon.
- Camera: (840, -2080, 28) over the sea by the headland, bearing 345, pitch +10, 24 mm.
- Composition: the wall's top and base lines are two diagonals converging right of centre; foreground the headland (lower left) with its lighthouse; mid the harbour, cranes and the city under the base; background the wall running into haze; the underside a dark band beneath the wall.
- Moves: the pull-back; the ferry; the lighthouse.
- Scale: lighthouse (30 m), cranes, towers under a 800 m wall.
- Connection: the pull-back continues, rising and widening out to KF05 (2.6 s). KF03 to KF05 is one exponential move (section 3).

**KF05, 0:13.6, line 5 "Its monthly processing grew by more than three hundred times in two years."**
- Idea: May 2024's month was a thin bright film; it swells into today's wall over the line.
- Subject: the 2024 film, a thin bright sheet at 300 m over the whole coast, receding north; the empty sky above it is the room it will fill.
- Camera: (1500, -3400, 130), bearing 342, pitch +5, 28 mm.
- Composition: the film's edge a long diagonal from upper left to the horizon at right of centre; the headland and the lit coast under it; sea foreground.
- Moves: over the line the film swells upward in one continuous growth to the full wall (the KF04 silhouette); the camera keeps backing slowly.
- Scale: towers and the lighthouse under the film; once grown, the wall is 32 tower heights.
- Doubt: the 2.4 m film is under a pixel; it must be drawn as a bright lit edge (style frame).
- Connection: truck north-west along the coast and in, 2.6 km in 7.4 s, to KF06 (0.35/s against the face).

**KF06, 0:21.0, lines 6-7 "To understand the scale, consider this: the usable public text written by people is estimated at three hundred trillion tokens."**
- Idea: everything people have written in public rises from real windows and gathers into one band.
- Subject: hundreds of pages leaving the coast's windows and drifting up to the cliff's foot, where the strip's band is forming.
- Camera: (1000, -900, 230), bearing 318, pitch +1, 32 mm.
- Composition: the face's foot with the strip band as a strong diagonal across the top third; the underside dark above the city; the coast and its lit facades along the bottom third; the pages as a rising diagonal field between.
- Moves: pages rising (each from a window), the band's fill front travelling along the coast, its top feathering (the estimate).
- Scale: page (6-11 m at height) against facades and windows.
- Connection: rise to the wall's mid-height and pull back, 1.2 km in 4.9 s, to KF07.

**KF07, 0:25.9, line 8 "That's about a tenth of Google's monthly volume."** (hero frame)
- Idea: people's text is one tenth of the wall's height.
- Subject: the whole wall, top silhouette and base in frame, with the strip at its foot catching a glint along its top edge.
- Camera: (1700, -1720, 700), mid-height of the wall, 40° off its normal, bearing 311, level, 24 mm.
- Composition: wedge perspective, the wall's top and base converging to the right; the strip along the bottom of the wall, its snippets (Ishmael, новости, 2 cups flour, мир, x = 42;, λόγος, STORM HITS, ...) large at left and receding; the city a band below.
- Moves: the glint runs along the strip's top; the camera drifts north.
- Scale: the city's towers under the wall's foot.
- Text: recognition only (strip em 40-70 px across the frame; the near half over 63).
- Connection: drift north 1.2 km in 7.1 s (0.24/s) to KF08 while the copies climb.

**KF08, 0:33.0, lines 9-10 "Let me say that again. Every month, Google alone processes more than ten times the estimated usable public text written by people."** (hero frame)
- Idea: the month holds ten and two-thirds copies of all public text.
- Subject: one column of 10 identical strips plus two-thirds, standing on the face from the base to the top, beside the untouched cloud face.
- Camera: (1500, -520, 700), bearing 305, level, 22 mm.
- Composition: the column fills the left-centre two-thirds at 3/4; untouched face to the right; the original strip runs on along the coast at the foot; the city below. The rows are identical, so the same snippet stands in a vertical line (counting is easy).
- Moves: copies climb as one fill front (0:28.1-0:34.9); camera keeps drifting.
- Connection: push in along the column, 1.15 km in 4.4 s (0.87/s against the face at the end; ease out), to KF09.

**KF09, 0:37.4, line 11 "The same words, passing through again and again."**
- Idea: it is the same words coming round, not new text.
- Subject: the rows at very oblique angle: "flour", "мир", "x = 42;", "λόγος", "STORM HITS" repeating row on row, converging right.
- Camera: (520, 60, 560), bearing 330, pitch +6, 28 mm.
- Composition: the column fills the left 80 %, its rows as converging leading lines; the cloud face beyond at right; the sea horizon.
- Moves: the push carries the rows past; snippets slide.
- Connection: the camera descends below the base and turns west under the deck's edge to KF10 (0.74/s in log height).

### Act 2: what it means now

**KF10, 0:41.2, lines 12-13 "And here is what it does: every token of it goes to work."**
- Idea: the cloud starts to rain, and the rain lands on a real roof: hers.
- Subject: her block's roof with its skylights in the lower right; the first shafts arriving on it and its neighbours.
- Camera: (-112, 22, 34) over the river by her block, bearing 310, pitch +4, 24 mm.
- Composition: her roof as the right foreground plane, the river's north quay as a diagonal into the left; new-town roofs receding to the landmark tower; the underside's ceiling in the top 40 % with the afterglow band under it.
- Moves: beads sliding down the shafts; skylights warming as they land.
- Scale: skylights, roof plant, trees on the quay.
- Connection: exponential approach down to her floor (0.74/s), 3.1 s, turning 25° right to KF11.

**KF11, 0:44.3, line 14 "A search comes back as a written answer."**
- Idea: her question comes back answered.
- Subject: her; "Quay Diner / 400 m" (em 66 px) formed in the opening above her.
- Camera: room recipe at her window. People: she looks up from the screen to the answer and smiles (needs the face rig).
- Connection: truck west 4.5 m in 2 s (0.4/s against the facade) to KF12.

**KF12, 0:46.3, line 15 "A voice becomes text;"**
- Subject: the woman next door, standing at her French window, phone at her ear, mouth moving; three sound rings rising to the opening become "Running / late." (em 66 px).
- Dressing: her kitchen counter and cupboard behind, a lamp. Connection: truck west to KF13.

**KF13, 0:48.3, line 16 "a long document, a summary."**
- Subject: the young man at his desk; ten lease pages lifting off his laptop one after another and fanning up into the opening; the two-line summary "12-month lease, / 60 days' notice" (em 65 px) above.
- Connection: truck west to KF14 (2.6 s).

**KF14, 0:50.9, line 17 "Words written in one language are read in another."**
- Subject: the older man in his armchair holding a handwritten postcard toward the window light; "Llego el martes." (handwriting, recognition) lifting off it and, above, "I arrive / on Tuesday." (em 71 px).
- Dressing: bookshelf, side lamp, framed photos, tablet on his knee.
- Connection: the camera lifts and backs out across the river, turning left, to KF15 (4.1 s; 0.5/s).

**KF15, 0:55.0, lines 18-19 "And it all adds up: millions of hours of speech become text."**
- Idea: the four rooms multiply into every window on both banks.
- Subject: the north bank's fronts at 3/4, many windows with speech arcs (cream) and small rising words.
- Camera: (-112, -8, 46), bearing 298, pitch -10, 26 mm.
- Composition: her block's front as the right foreground; the river and both quays as diagonals into the left; towers and bridges receding; the ceiling in a band at the top.
- Connection: rise and back out over the river mouth to KF16 (3.6 s, 0.35/s).

**KF16, 0:58.6, lines 20-21 "Billions of searches are answered in written words. One stream does all of this."**
- Idea: one ceiling feeds every roof in the city.
- Subject: the whole city along the river under one ceiling, shafts on every roof.
- Camera: (150, -15, 165) over the river mouth, bearing 271, pitch -4, 24 mm.
- Composition: the river as the central leading line to the afterglow; both banks' roofs receding; the ceiling the top third with the bright band of the far gap under it.
- Doubt: "one stream" is shown as one ceiling, not one source point; the far rain needs the style frames' curtain treatment.
- Connection: descend and slide south over the sea toward the station, exponential (0.54/s), 5.6 s, to KF17.

**KF17, 1:04.2, line 22 "If the electron stream was a general form of energy, the token stream is a general form of intelligence."** (hero frame)
- Idea: two utilities side by side: the station's current and the cloud's rain both reach the same block.
- Subject: the power station (brick turbine hall with lit windows, two stacks, plume bending away under the ceiling), left third, 37 % of frame height; its pylon lines running right into the city; in the right two-thirds the rain under the ceiling; one block centre-right lit by the current (blue feeder from the substation) with a bright honey shaft on its roof.
- Camera: (115, -835, 8) low over the sea at the canal mouth, bearing 289, pitch +5, 28 mm.
- Composition: the cooling-water canal leads from the bottom into the station; the wires make the diagonal from the station to the block; sea foreground, station and city mid, rain and ceiling behind.
- Moves: pulses along the wires (blue-white), the plume, beads in the shafts; on "the token stream" the hero shaft brightens.
- Scale: tanks, coal heaps, collier, pylons (46 m).
- Connection: rise straight up beside the cliff face while turning north, exponential (0.78/s), 5.8 s, to KF18.

**KF18, 1:10.0, line 23 "And so humanity, with its machines, is now processing language at this scale."**
- Idea: this scale: the whole wall beside us, the city a sliver under it.
- Subject: the cliff face from end-on, running north along the coast; the sea to the right.
- Camera: (420, -1500, 720), bearing 357, level, 24 mm.
- Doubt: a passing frame (5.5/10); see section 4.
- Connection: exponential climb (0.63/s) above the deck to KF19.

**KF19, 1:13.4, lines 23-24 "...at this scale. Think about it."**
- Idea: from above, the deck is one cloud field over our coast; the bay and its lit towns beyond.
- Camera: (5000, -13000, 6200), bearing 335, pitch -17, 18 mm.
- Composition: the deck lower left, its east edge a diagonal along the coast; the bay's shore with towns upper middle; the limb and the afterglow band at the top.
- Connection: keep climbing and backing to 25 km (0.41/s).

**KF20, 1:16.8, line 25 (first half) "If the industrial revolution multiplied humanity's physical power,"**
- Idea: electric light spread across the land.
- Subject: blue-white town clusters along the coast, rivers and roads to the limb; our coast and its deck small, centre right.
- Camera: (16000, -42000, 25000), bearing 324, pitch -22, 18 mm.
- Connection: the climb turns over into the descent (no hold).

**KF21, 1:21.2, line 25 (second half) "...a cognitive revolution, an era that multiplies humanity's cognitive power."**
- Idea: honey lights grow inside the same towns.
- Camera: (7000, -19000, 9000), bearing 336, pitch -22, 18 mm, descending.
- Connection: the descent toward the old town, tracking the last thread, 1.2/s in log height (section 3).

### Act 3: how it started

**KF22, 1:24.6, line 26 "What set this in motion?"**
- Idea: time runs back: the deck breaks up and lifts, the rain climbs back, one thread stays.
- Subject: the one bright thread descending into the old town by the river.
- Camera: (-1000, -120, 150), bearing 288, pitch -14, 30 mm; cooler light, the sky opening.
- Composition: the river as the leading line from the bottom into the old town; meadows left; the thread at the centre-right; cloud remnants at the top.
- Connection: descend along the thread to the lane, 2.2 s (1.28/s, tracking class).

**KF23, 1:26.8, line 27 "The trail leads back to a paper from twenty seventeen:"**
- Idea: one building, one lit window, in 2017.
- Subject: the ochre 2017 building on its lane at 3/4, its two lit second-floor windows (the team visible), the thread entering the east one.
- Camera: (-1326, -24, 9) on the riverside lane at lamp height, bearing 298, level, 35 mm.
- Composition: the lane and the old town's brick fronts recede to the left (leading lines); the building right; lamp posts mark depth.
- Dressing: door case, sign plate (texture), three bikes, lit windows in the neighbours (the sources of line 33's text), 2017 cars and signs.
- Connection: dolly into the window and over his shoulder, 3.4 s, braking (exponential, ~1.05/s).

**KF24, 1:30.2, line 28 "Attention Is All You Need."**
- Subject: the paper in his hands, the title (em 64 px) over the author block and the two columns.
- Camera: over his left shoulder, 0.7 m from the paper, 85 mm. His head and shoulder soft in the right foreground.
- Dressing: lamp, coffee mug with a ring, pen, margin notes. Cheat: the title is set 2.3 x its real size so it reaches 63 px without a macro lens (noted).
- Connection: rise and pull back, widening 85 to 22 mm, 4.4 s.

**KF25, 1:34.6, line 29 "By then, building AI models that could understand and translate language had long been a holy grail."**
- Subject: the room opening up: the reading table of dictionaries (open and stacked), a colleague reading with his chin on his hand, the third at the board with three translations.
- Camera: from beside the east window, (-1350, -7, 8.9), bearing 300, pitch -6, 22 mm.
- Composition: his desk and shoulder foreground; the long table a diagonal; the board at the far end in the left third.
- Connection: glide toward the board 4 m in 6 s.

**KF26, 1:40.6, line 30 "And learning to predict the next word offered a way into the patterns of language."**
- Subject: she writes "cup" (honey) into the blank of "She poured coffee into her ___" (em 68 px); the translations above.
- Camera: 3.6 m from the board, 30° off it, 35 mm.
- Dressing: marker tray and markers, eraser, ghosting, printout under a magnet; a real mug on the table.

**KF27, 1:44.6, line 31 "So a team at Google built a new architecture around attention."**
- Subject: the team at the board: she draws two stacks of blocks and the arrow between them; he points; the third watches from his laptop.
- Camera: 4.7 m from the board, 26 mm.

**KF28, 1:49.6, line 32 "It could learn which earlier words mattered, and pay more attention to them when predicting the next word."** (hero frame)
- Subject: the callout: the sentence (em 71 px) with honey arcs from "coffee" and "poured" to "cup"; her hand drawing the last arc.
- Camera: 2.9 m from the board, 25° off, 38 mm.

**KF29, 1:54.0, line 33 "The Transformer was born: a model of language that could learn from vast collections of text."**
- Subject: the board glowing honey, the light on the team's faces; words from the lane's windows streaming in past the lens toward the board.
- Camera: near the west window, (-1355, -7, 8.7), bearing 316, 24 mm.
- Connection: back out through the west window and across the lane, 4.4 s (0.6/s), turning right 45°.

**KF30, 1:58.4, line 34 "Today, it is the T in ChatGPT."**
- Subject: motes rising off the building (lower left) on a diagonal into a newborn flat-based cloud (upper right).
- Camera: (-1318, -62, 10) over the river, bearing 0, pitch +21, 16 mm.
- Doubt: "today" and "ChatGPT" have no picture of their own here (section 5).

### Act 4: the invitation

**KF31, 2:02.6, line 35 "In this series, we will learn how one ability grew into another:"**
- Subject: the newborn cloud grown into a cumulus over the mid city; the motes' line feeding it; downstream on the horizon, today's towers.
- Camera: (-1400, -190, 70), bearing 52, pitch +16, 24 mm.

**KF32, 2:06.6, line 36 "how predicting the next word became agentic systems doing jobs."**
- Subject: the deck spreading east over the whole city, its rain going to work on every roof to the coast; the harbour at the far end.
- Camera: (-1060, -40, 185), bearing 86, pitch -4, 24 mm.
- Doubt: "agentic systems doing jobs" is only rain on roofs here (5.5/10); see section 5.

**KF33, 2:11.2, line 37 "We will trace how it matured from twenty seventeen to today..."**
- Subject: trucking east along the north bank: mid-city plaster gives way to new-town stone and towers (time read as architecture).
- Camera: (-600, -90, 62), bearing 20, pitch -6, 24 mm.

**KF34, 2:15.3, line 38 "how to use it, and how to live through it."**
- Subject: her neighbours at dinner (room 2): the mother passes a dish to the father; the son reads his phone, whose reply "Bus 12 / at 7:40." (em 69 px) forms in the opening.
- Camera: room recipe at room 2. Her room (lit) just right of frame.

**KF35, 2:17.6, line 39 "And we'll begin with a simple question:"**
- Subject: her again, on her phone; "Meet me by the river / at six." (em 64 px); the family a second plane to the left.

**KF36, 2:21.6, line 40 "how could a computer turn a word into numbers, and still keep its meaning?"** (hero frame)
- Idea: one word rises toward the cloud over the river it names; the question stays open.
- Subject: "river" (em 74 px), upper middle; the real river below leading to the afterglow.
- Camera: the opening's canyon frame (KF02) repeated later in the evening: (-133, 24, 23), bearing 288, pitch +2, 24 mm, more lit windows, fainter rain.
- Connection: the camera pulls back over the river and turns 47° left from KF35 (4.0 s), then cranes with the word into the fade.

---

## 3. Can one camera pass through all of them? (v1 record; round 2 in R2.3)

`scripts/path_check.py` measures each leg between consecutive frames: time, straight-line travel, mean speed, a rate against the nearer frame's nearest surface, heading rate, pitch rate, and the log-height rate (an exponential move's rate). Caps quoted from shot plan §2.5: lateral 0.5/s, axial 0.7/s, tracking 1.4/s, yaw 8°/s.

| Leg | dt s | travel m | mean m/s | rate /s vs nearest | heading deg/s | pitch deg/s | log-height /s |
|---|---|---|---|---|---|---|---|
| KF01->KF02 | 2.8 | 30 | 11 | 1.94 | -17.0 | +4.2 | 0.04 |
| KF02->KF03 | 3.6 | 237 | 66 | 3.65 | +7.5 | -0.1 | 0.61 |
| KF03->KF04 | 3.4 | 2187 | 643 | 22.97 | +8.7 | +0.9 | 0.60 |
| KF04->KF05 | 2.6 | 1479 | 569 | 20.32 | -0.9 | -1.7 | 0.59 |
| KF05->KF06 | 7.4 | 2551 | 345 | 2.65 | -3.3 | -0.6 | 0.08 |
| KF06->KF07 | 4.9 | 1176 | 240 | 1.04 | -1.4 | +0.1 | 0.23 |
| KF07->KF08 | 7.1 | 1217 | 171 | 0.24 | -0.9 | -0.0 | 0.00 |
| KF08->KF09 | 4.4 | 1147 | 261 | 0.87 | +5.8 | +1.0 | 0.05 |
| KF09->KF10 | 3.8 | 823 | 217 | 3.94 | -5.3 | -0.4 | 0.74 |
| KF10->KF11 | 3.1 | 47 | 15 | 2.76 | +8.2 | -2.8 | 0.14 |
| KF11->KF12 | 2.0 | 4 | 2 | 0.41 | +0.0 | +0.0 | 0.00 |
| KF12->KF13 | 2.0 | 4 | 2 | 0.41 | +0.0 | +0.0 | 0.00 |
| KF13->KF14 | 2.6 | 4 | 2 | 0.31 | +0.0 | +0.0 | 0.00 |
| KF14->KF15 | 4.1 | 80 | 19 | 3.54 | -9.2 | -1.4 | 0.18 |
| KF15->KF16 | 3.6 | 288 | 80 | 1.78 | -7.3 | +1.8 | 0.35 |
| KF16->KF17 | 5.6 | 836 | 149 | 18.65 | +3.1 | +1.5 | 0.54 |
| KF17->KF18 | 5.8 | 1021 | 176 | 22.00 | +11.8 | -1.0 | 0.78 |
| KF18->KF19 | 3.4 | 13537 | 3982 | 8.85 | -6.5 | -4.6 | 0.63 |
| KF19->KF20 | 3.4 | 36269 | 10667 | 1.72 | -3.1 | -1.5 | 0.41 |
| KF20->KF21 | 4.4 | 29428 | 6688 | 0.74 | +2.7 | +0.1 | 0.23 |
| KF21->KF22 | 3.4 | 22333 | 6569 | 43.79 | -14.3 | +2.4 | 1.20 |
| KF22->KF23 | 2.2 | 368 | 167 | 9.29 | +4.7 | +6.5 | 1.28 |
| KF23->KF24 | 3.4 | 30 | 9 | 12.74 | -0.4 | -2.7 | 0.03 |
| KF24->KF25 | 4.4 | 1 | 0 | 0.35 | +0.7 | +0.6 | 0.02 |
| KF25->KF26 | 6.0 | 4 | 1 | 0.23 | -0.2 | +0.8 | 0.01 |
| KF26->KF27 | 4.0 | 1 | 0 | 0.09 | -0.3 | -0.8 | 0.00 |
| KF27->KF28 | 5.0 | 2 | 0 | 0.15 | +1.1 | +0.9 | 0.00 |
| KF28->KF29 | 4.4 | 1 | 0 | 0.09 | +3.0 | -0.9 | 0.00 |
| KF29->KF30 | 4.4 | 66 | 15 | 4.99 | +10.0 | +5.6 | 0.03 |
| KF30->KF31 | 4.2 | 163 | 39 | 0.86 | +12.5 | -1.2 | 0.46 |
| KF31->KF32 | 4.0 | 389 | 97 | 1.39 | +8.3 | -4.9 | 0.24 |
| KF32->KF33 | 4.6 | 479 | 104 | 1.68 | -14.3 | -0.5 | 0.24 |
| KF33->KF34 | 4.1 | 471 | 115 | 19.14 | -10.9 | +0.2 | 0.26 |
| KF34->KF35 | 2.3 | 4 | 2 | 0.36 | +0.0 | +0.5 | 0.00 |
| KF35->KF36 | 4.0 | 30 | 7 | 1.36 | -11.9 | +1.6 | 0.01 |

Reading it:
- **Every leg can be one eased move with no stop.** Where the straight-line rate looks impossible (KF03-KF05, KF16-KF17, KF17-KF18, KF21-KF23, KF33-KF34), the move is an exponential change of distance from the nearest surface, so it is slow near surfaces and fast far from them; its true rate is the log-height column, between 0.24 and 1.28/s.
- **Over the axial cap (0.7/s):** the pull-back KF03-KF05 (about 0.6 in height, about 0.9/s in distance from the face; it leaves from under the deck), KF17-KF18 (0.78), KF21-KF22 (1.2) and KF22-KF23 (1.28). The last two are descents that track the thread (tracking class, cap 1.4) and pass. KF03-KF05 needs about 0.6 s more: start the pull-back during line 3's tail, or move KF04 to 0:11.6.
- **Over the yaw cap (8°/s):** KF01-KF02 (17°/s: a 47° turn while craning with the line), KF17-KF18 (12), KF21-KF22 (14), KF29-KF31 (10-12.5), KF32-KF34 (11-14), KF35-KF36 (12). Each is a turn around a centred subject (the line, the thread, the motes, her window, "river"). I recommend layout keep them as orbits with the subject held centred and allow 15°/s at the peak; if the reviewers hold 8°/s, the fixes are: KF02 at 0:04.6, KF36 at 2:22.0, KF33 facing 345 instead of 20, and KF30 turned 20° less.
- **Room frames** (KF11-KF14) are a truck of 4.5 m per room at 0.3-0.4/s against the facade: comfortable, never still.
- **Office** (KF24-KF29): 1-4 m moves over 4-6 s each: slow; the stillness gate needs the people and the drawing to carry those stretches, plus a slow drift.
- **Height range:** 8 m to 25 km. Above 2 km the city geometry is hidden and the region mesh shows; layout should keep the same split.

---

## 4. Self-review (v1 record; round 2 in R2.2)

| KF | Score | Why not higher |
|---|---|---|
| 01 | 6.5 | Good 3/4 and size; her face cannot act in grey box; the near pier is a flat plane (needs reveal, drainpipe, sill plants). |
| 02 | 7 | Defensible: canyon leading lines, line on the third, words from both banks. |
| 03 | 6.5 | Readable split; the underside is a placeholder look; needs the glow pocket. |
| 04 | 6.5 | Strong recession and foreground; the city under the base is small. |
| 05 | 5.5 | The 2024 film is sub-pixel; reads only once the swell runs. |
| 06 | 6 | The strip band dominates as a slab; pages read. |
| 07 | 6.5 | The tenth reads; wall surface placeholder. |
| 08 | 7 | The column of ten reads at a glance. |
| 09 | 7 | Same words row on row. |
| 10 | 6 | Her roof is a roof among roofs; needs a stronger hero shaft and skylight glow. |
| 11-14 | 6.5-7 | Rooms read with people, objects and texts; faces and hands are the next step. |
| 15 | 6 | Speech arcs read near; mid-ground busy. |
| 16 | 6 | Big and clear, but the far rain is noise. |
| 17 | 6 | Composition right (station, canal, wires, rain); the hero block is small (36 px) and the sea foreground empty. |
| 18 | 5.5 | A passing frame; the wall end-on is abstract. |
| 19-21 | 5.5-6 | Land, lights and limb read; the deck from above reads as sand (a look item: style frames). |
| 22 | 6 | The one thread reads; the rewind needs the cool light and lifting threads made visible. |
| 23 | 6.5 | Lane, identity, lit window; the window is small for the brightest point. |
| 24-28 | 6.5-7 | The office reads: title, room, team, board, arcs; faces needed. |
| 29 | 6.5 | Glow reads; the incoming words compete with the board. |
| 30-31 | 6-6.5 | Motes and the cloud's birth read; sky dominant. |
| 32-33 | 5.5-6 | Clear but generic; "agentic jobs" and "2017 to today" need their own images. |
| 34-35 | 7 | Family and her read. |
| 36 | 7 | The bookend works. |

Twelve frames reach 7 by my own bar (02, 08, 09, 12, 13, 24, 25, 26, 28, 34, 35, 36); twenty-four are under it. Most of the gap is what a grey box cannot carry (faces, the cloud surface, light); the composition faults I still see are listed in section 5. A fresh cinematographer should score these frames before layout locks.

---

## 5. Honest doubts and open items (v1 record; round 2 in R2.4)

1. **Base 300 m** is the biggest change; it ripples into the boards, the word law, the style frames and the rain timing. If the team rejects it, lines 4-10 need a new composition (the whole wall and the city do not fit together at 600 m with readable strip text).
2. **Strip text size:** in the whole-wall frames (KF07, KF08) the strip's em is 40-70 px across the frame; only the near half reaches 63 px. It is recognition text, not must-read, but the client gate might be applied to it.
3. **Line 34 "Today, it is the T in ChatGPT"** and **line 36 "agentic systems doing jobs"** have no picture of their own. Candidates: for 34, a lit window across the lane in today's light where someone types to a chat, as the motes rise; for 36, the deck's rain landing on the harbour cranes, a hospital's windows, a moving train, each starting to work.
4. **Turn rates** (section 3): six legs exceed 8°/s; they are orbits around a centred subject, but they need checking in layout motion, not stills.
5. **The deck from above (KF19-KF21)** reads as sand at region scale in flat light; this is the style frames' "deck top as cumulus" test, unchanged.
6. **Detail not yet in the world** (from review §3): cars and the bus on the quay roads, shopfront signs and awnings, cafe tables under her block, curtains and plants in windows, cats, boats on the river, the bridge's identity, 2017-era cars and signs in the old town, the paper's real layout, sticky notes and a second board in the office, jackets on chairs. They are listed per frame above as dressing; they belong in the assets stage.
7. **People** are rough rigid figures; faces, hands and expressions (her smile, mouths moving, the dish passed) are needed before any score above 7.
8. **No review by a fresh cinematographer yet**; my scores are the builder's.
