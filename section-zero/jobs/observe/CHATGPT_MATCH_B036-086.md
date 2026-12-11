# OBSERVE: ChatGPT match, Beats 036–086

Observe job bc36d5ac · 2026-12-10 · read-only, no video edits.
Sources:
- Cut `review-cut-2e35928.mp4` (md5 9302c465…, the 12:16 master).
- Beat start times from `assets-intake/INTAKE.md` §3b (cut clock, not the scene JSON clock).
- Narration and notes from the scene JSON `beats[35:86]`.
- Earlier audit `polish/AUDIT.md` (Doc comments #15–#32).
- Intake packages.

Method: 3 frames per beat from the cut (start +0.35 s, middle, end −0.35 s), one contact sheet per ~10 beats, plus a scene-change scan over 238–566 s at 128×72 with a 0.12 threshold. That scan found only one hard picture jump: the B040 white flash at 4:25.1. Small splice pops below that threshold (for example 7:27.4) come from AUDIT.md frame checks.

Contact sheets (columns: start, middle, end):
- [sheet_B036-045.jpg](sheet_B036-045.jpg)
- [sheet_B046-055.jpg](sheet_B046-055.jpg)
- [sheet_B056-065.jpg](sheet_B056-065.jpg)
- [sheet_B066-077.jpg](sheet_B066-077.jpg)
- [sheet_B078-086.jpg](sheet_B078-086.jpg)

Single frames are in `frames/B0xx{a,m,z}.jpg`.

## How ChatGPT built this part (matters for our rebuild)
- **B036–048, workshop "third direction" (unit U04):** blurred window room plate (`workshop/window-plate.png`, 1280×720), the tilted tray, 3D arrows and nameplates. Only the speedboat and houseboat are objects: ceramic, from `glaze|flower|spatial/scene/{speedboat,houseboat}.blend`, with spinning views 00–18. The speedboat views are 420×280; the houseboat views are 360×250. The other 11 vessels are arrows plus labels only. B045–048 also exist as separate clips (`entry/Beat-45..48.mp4`), and B046–047 also as `voidblend/picture46/47.mp4` with `Purpose-and-cottage.blend` and `Vessel-plot.blend`. B048 travels to the CRT: `workshop/crt.blend`, `stage.jpg`, `room-extension.jpg` (3400×1070).
- **B049–086, inside the computer (U05–U06):** everything was drawn procedurally by ChatGPT's Python: `computer/render.py`, `reveal.py`, `concept_map.py`, `home_space.py`, `language_space.py`, `local_surface.py`. No per-object assets exist, except:
  - 15 wireframe vessels `computer/fleet/*.png`, all **210×105**;
  - 4 ceramic props `computer/ceramics/{cruise-ship,houseboat,stone-manor,timber-cabin}.png`, 449–535 px wide;
  - snapshots `Radial-map-snapshot.png` (1132×517) and `Radial-3D-snapshot.png` (1280×720);
  - `Computer-void-start.png`.

  The geometry lives as **data**: `pins.json` (12 vessels), `world.json` (13 lifted points, camera, projection), and the coordinate tables inside `home_space.py` / `language_space.py` / `concept_map.py`.

  For our system this section becomes a generic **3D line/arrow layer**: arrows, cones, faceted fans, labels and camera driven entirely by JSON. The coordinates must be ported from those data files, reading them as text and never running the scripts. This is the biggest build item in the whole video. The computer README and `revision-review.md` record Hadi's chosen quality reference for this section: the 4:00.233 computer-entry review, commit 5d8a6e24.
- **Voice:** every line has a clean file (INTAKE §3b). B037 and B038 must be cut from `mix/voicework/clean-dialogue.wav`. B068 uses `comment/cont-takes/68`, and B079 uses the loose dry WAV. B069 and B070 are not in the cut (archived).
- **Score:** the real score `workshop-score.mp3` (262.03 s) is aligned in INTAKE §4 only up to stem ~224–228 s, which is about cut 4:00–4:03. After that, the cut "moves to later material". **No matching score source is identified for B036/037 onward.** This is open (see gaps).

## Per-beat rows
Columns: what ChatGPT shows · sources available · problems we must not copy · what our rules change. "Ceramic" means the stage-2 material.

| Beat (cut) | ChatGPT shows | Sources | Problems in ChatGPT (don't copy) | Our rules change |
|---|---|---|---|---|
| 036 3:58.0 | 2D tray map clears; camera lowers to the oblique tray; speedboat + houseboat with `[6, 2, …]` badge | glaze/flower .blend + views; window-plate | Camera stalls mid-move then stops 8→0 (13 speed jumps, AUDIT #15); the 2D map's faint axis labels | One monotone eased camera curve in JSON; refined-3D stage starts here (glass/fine glaze = Hadi's taste) |
| 037 4:03.9 | Boats lift above a "reference grid"; SPEED axis | clean-dialogue cut needed | Tray grid vanishes in ~6 frames (4:04.0); reference grid barely visible; the notes' "pulse" isn't visible (#16) | Visible plane, 15-frame fade, one ripple on "grid" (pulse rule) |
| 038 4:10.7 | Speedboat rises, amber footprint ring + dashed guide | clean-dialogue cut | Footprint shrinks to a ~6 px dot after 4:15, easy to miss (#17) | Keep the full mark; pulse on "mark" |
| 039 4:19.9 | Full 3D radial map builds: 13 arrows + nameplates | flower/38.wav | Labels small (~9 px at 1280) on a busy blurred window, low contrast | Contrast plates under labels (WCAG); stage-3 objects or labels only for the other 11 (open) |
| 040 4:24.9 | Shutter + white flash; 2nd print beside the 1st | workshop/voice/snapshot.wav; camera-shutter.oga | Flash is a full-frame white-out (scene score 1.0), harsher than B033's; ChatGPT's shutter was dropped from the mix | Shutter sound = the one allowed effect (Hadi 21:35); flash matched to B033's level |
| 041 4:27.7 | Holds the map while the viewer searches; prints visible | flower/39-search | Prints fade out by the end, though the notes say they stay; ~33 s near-static stretch starts (4:27.7–5:00.9, #18) | Keep the prints; gentle motion budget per STANDARDS |
| 042 4:31.8 | Houseboat + cutter isolated | flower/39-pair | Other labels dimmed to ~35% and **become illegible ghosts** over the window (the same fade class as Hadi's B030 flag); amber/teal identities hard to tell at phone size | Dim the rays, not into unreadable ghost text: either hide the labels or keep them legible |
| 043 4:34.1 | `[size, history, speed]` tag fades in | workshop/voice/cutter | Only the tag moves; static frame (#18) | Light size→history→speed one word at a time, each with a tip nudge |
| 044 4:40.9 | Ceramic houseboat shown ~2.5 s, cabin window warms | home.wav | Prop tiny (≈60 px) and brief | Bigger prop, hold through "home" |
| 045 4:45.2 | Houseboat moves along each axis | moves.wav | Tip moves only a few px inside the cluster; only "speed" changes colour | A visible move along each axis with a ghost trail + return |
| 046 4:51.6 | Tag gains a 4th slot "?" | fourth.wav; voidblend clips | Static; labels still ghosted | — |
| 047 4:55.4 | Recalls the three axes, perpendicular | perpendicular.wav | Barely changes from B046; the axes aren't emphasised in the frame | Show the three axes + right-angle marks (notes say so) |
| 048 5:00.9 | Pan to the CRT, through the glass into the dark void, one dot | entry.wav; crt.blend; stage/room-extension | Approved push (B048 is the smoothness reference); hard cut-ish handoff to the void | Keep; JSON camera; 3D-photoreal travel = the GLB/stills route |
| 049 5:07.9 | Tiny tray card → film-strip photo of the 2D map → fan of coloured rays | review/voice/49; Radial-map-snapshot | Fan small (~25% of the frame) in a huge black field; photo has a film-strip border not used anywhere else | Fan sized for phone; material stage 4 (lines) begins |
| 050 5:17.6 | Speed photo (3D) recalled; fan rotates | computer/voice46; Radial-3D-snapshot | Photo labels tiny; rays thin | — |
| 051 5:24.9 | size/history/speed axis cues | review/voice/51 | Axis labels ~6 px tall at 640 = illegible; comment #20 still "Mixed" | Label size + contrast per STANDARDS |
| 052 5:32.6 | Origin recedes, tips hold | review/voice/52 | Dark wedge artefact under the fan at the end frame (z) | Check in our render |
| 053 5:39.1 | Rays rotate into the side view; wireframe fleet ribbon at the top | five/053.wav; fleet/*.png | Wireframes **210×105, blurry when shown**; the ribbon is cut off at both frame edges | Re-render wireframes at ≥2× (from .blend where they exist; otherwise remake) |
| 054 5:47.7 | Long shared travel, small tip spread; ribbon scrolls | voice49a | Ribbon cropped at the edges; 4 thin rays read as one line | — |
| 055 5:54.2 | Average arrow = "boatness" | voice50 | Label small purple on black (contrast ~3:1) | Contrast ≥4.5:1 |
| 056 6:02.9 | Look down the shaft → the 3D-photo pattern returns | voice51 | Two wireframes left behind at the top-left, then removed | — |
| 057 6:10.9 | Houseboat/cutter plates; axes now "age" | voice52 | **Naming drift: "history" (tray) → "age" (here)** while the narration says "age"; labels tiny | Pick one term, or show the change deliberately |
| 058 6:17.1 | Wireframe cutter + "patrol" cue | voice53 | The houseboat "home" wireframe from the notes isn't visible in the frames; cue tiny | — |
| 059 6:24.6 | Holds the three properties | voice53a | Fully static ~7 s | Motion budget |
| 060 6:31.3 | Regroup by purpose: Patrol/Sport/Staying aboard/Transport lists | voice54 | Word lists ~5 px at 640: illegible at phone size | Larger list type or fewer words |
| 061 6:37.7 | Ceramic cruise ship appears | voice54a; ceramics/cruise-ship.png | **Ceramic object inside the computer** breaks material progression (stage 4 = lines/wireframe) | Wireframe or line version (Hadi to discuss at this unit) |
| 062 6:46.3 | Houseboat step from the boatness tip | review/voice/62 | "houseboat" label starts as a grey ghost | — |
| 063 6:54.2 | Dashed step copied to the origin | voice56 | Clean (AUDIT) | Comment #23 answered: common origin is correct |
| 064 7:01.4 | Copy grows toward "house" | grounded voice57 | House shaft runs off the frame bottom-left (end frame) | Keep the shafts inside the frame |
| 065 7:08.3 | House cluster resolves | voice58 | Shaft runs out of frame at the start | — |
| 066 7:14.5 | Local map: timber cabin + stone manor, floor area/age | voice59; ceramics | Manor image touches the top edge; ceramic houses (material) | — |
| 067 7:21.5 | Question about a third property | voice60 | Static 6 s | — |
| 068 7:27.5 | Material colours + cost axis on "price" | comment/cont-takes/68 | **Splice at 7:27.4**: vignette brightness step, doubled "floor area (sq m)" for one frame then a 10 px jump, units style changes (AUDIT §18); "material cost" label faded | One label style; no splice in our build |
| 069–070 | (removed from the cut) | cont-takes 69/70 unused | — | Keep removed (#24 closed) |
| 071 7:33.7 | Pull back; fan contracts | voice63 | End frame: rays exit at the frame top-left | — |
| 072 7:40.1 | House + boatness back to a shared origin | voice63a | Start/middle frames: rays cut by the frame edges | — |
| 073 7:48.2 | Cutter question | grounded voice64 | — | — |
| 074 7:55.8 | Cutter step → patrol | voice65 | Cluttered; small "cutter" label | — |
| 075 8:01.6 | Sport + transport open | voice65a | "transport" label ghost-grey in the middle frame | — |
| 076 8:06.9 | Cabin + manor recalled at the house tip | voice66 | Ceramic houses again; placed at the left edge away from their arrow | — |
| 077 8:13.8 | Wood/brick/stone directions | voice66a | Cabin/manor fade to ghosts (middle frame) | — |
| 078 8:20.7 | size/age/location/speed rays | voice67 | Labels small | — |
| 079 8:27.4 | Concept-space chart | selected_dry_079 | Right-edge callouts ("house · floor area · age · material cost", "boatness · size · history · speed") crowd the fan and touch the frame edge; "history" and "age" both present | — |
| 080 8:34.5 | "Directions learned from text" | grounded voice167 | Callouts fade to ghosts before the narration ends | — |
| 081 8:43.1 | Families: Found in nature / Things we make / Properties | grounded voice68 | Sub-labels ~5 px at 640; family titles faint at first | — |
| 082 8:50.5 | "Things we do" completes 4 families | voice69 | Static ~6 s (Doc rates "Weak") | — |
| 083 8:56.9 | English fan shrinks → 12-language reveal | review/voice/83 | Middle frame nearly empty (one tiny fan) | — |
| 084 9:03.9 | Zoom to English + Spanish; boat/barco | review/voice/84 | "Swahili/German" labels cut at the top edge; gold rays thin (#28) | — |
| 085 9:10.6 | Close-up holds | review/voice/85 | **~9 s static** (9:07.4–9:16.4); "same direction" not shown (#28) | Brighten/thicken both gold rays + a dashed link on "still recognizable" |
| 086 9:17.9 | Pull back to the 12-language map; words clear | review/voice/86 | Identical 12 mini-fans; why twelve (#29); richness (#30) | Optional: each language lights its word for boat (translations need checking) |

## Issues ranked by severity
1. **The computer section (B049–086) has no reusable assets: it was all drawn by ChatGPT's Python.** Rebuilding it means a generic JSON-driven 3D line/arrow/fan/label layer, with coordinates ported from `pins.json`, `world.json`, `home_space.py`, `language_space.py` and `concept_map.py` as data. This is the largest single item in the video.
2. **Label legibility everywhere after B039:** labels are about 5–9 px tall at phone scale. Labels are dimmed to illegible ghosts in B042–047, B062, B068, B075, B077 and B080. Purpose/family word lists (B060, B081) can't be read. This is the same defect class Hadi flagged at B030.
3. **Splice glitch at 7:27.4 (B067→068):** one-frame brightness step, doubled label, 10 px jump, units style change.
4. **Music gap:** the real score (`workshop-score.mp3`, 262 s) is aligned only to about cut 4:00–4:03 (INTAKE §4). The cut's music after that has no identified clean source. Ask ChatGPT (HQ) for the score it used from about 4:00 onward (computer section included), or decide to extend the bed per bar-line editing.
5. **Long static stretches:** 4:27.7–5:00.9 (~33 s, B041–047), B059 (~7 s), B067 (~6 s), B082 (~6 s), B085 (~9 s).
6. **B036 camera stall and abrupt stop** (13 speed jumps against 4 in the B048 reference).
7. **Low-res objects:** wireframe fleet 210×105; houseboat views 360×250. They are visibly soft when large.
8. **Material progression breaks:** ceramic cruise ship (B061), houseboat (B044) and cabin/manor (B066, B076–077) appear inside the computer. There is no refined-3D quality step at the B036 lift, and no transition from ceramic to wireframe (boats vanish at B048, wireframes appear at B053).
9. **Framing:** shafts and labels run off the frame edges (B053–054 ribbon, B064–065, B071–072, B084 top labels, B079 right callouts, B066 manor).
10. **Weak cues:** B037 grid has no visible ripple, B038 footprint shrinks to a dot, B040 flash is a full white-out, B085 gold rays thin and "same direction" isn't drawn.

Lower: naming drift "history" vs "age" (B057, B079); B049 film-strip border style used only here; B052 dark wedge artefact; identical 12 mini-fans (#29/#30).

## Asset gaps (what we must make or obtain)
- **Score after ~4:00–4:03** (B036/037–B107): no aligned source in the intake (INTAKE §4). Request it from ChatGPT through root HQ.json (the cut has music there).
- **Voice:** none missing. B037 and B038 need cutting from clean-dialogue.wav.
- **Objects for the 11 non-ceramic vessels** in B039–047, if Hadi wants objects rather than labels. Only the speedboat and houseboat have .blend files; the cutter has a wireframe PNG only.
- **Refined stage-3 renders:** speedboat and houseboat re-rendered from .blend at full resolution in the refined material (Blender, scripts off).
- **Wireframes at ≥2× resolution** for 15 vessels. The current ones are 210×105. Sources: .blend where available, otherwise remake.
- **Generic 3D line layer + JSON geometry** for B049–086 (port data, never run code).
- **Contrast-safe label style** for the void (dark background) and for the window room. The window room needs a plate or outline behind labels.
- **Multilingual "boat" words** (B086, optional): translations checked by a native source.
- **Shutter at B040:** `workshop/camera-shutter.oga`, already being integrated for B033.

## Notes for the planning coordinator
- Use the cut clock (INTAKE §3b) for frame look-ups. The scene JSON beat times differ by about +2.1 s around B036.
- Doc comments in range: #15–#18 picture polish; #19, #20, #22–#27, #31, #32 mostly closed; #23 answered (common origin is correct); #28–#30 decide/polish.
- ChatGPT's own next-step notes (`computer/next-session.md`) list what comes after B086: the boatness phrase → tokens of a named tokenizer → context combination → word equations → text calculator. Bank examples are reserved for Attention, the unfinished "muddy…" sentence for Prediction, and the window-to-river transition is still a later editorial decision.
