# r3 asset audit (2026-11-28)

**Rule:** nothing carries over from r1 or r2 by default. Every asset was judged against the r3 scenes in `PLAN.md` and the rules in `STANDARDS.md` (I1 image assets, I6 scenes, A6/A7 audio). An asset is kept only when it fits its new scene and passes those rules; the reason is written next to it. Everything else is retired and replaced with a new asset made for r3.

## Existing assets

| Asset | Decision | Reason |
|---|---|---|
| All 43 SVG drawings (U1 `arc-two-years`; U2 devices, engines, loads, circuits, city, region, building; U3 dictionary, stamp, tiles, blocks, layers, paper sheet, fallbacks; U4 chalk drawings, eraser, board fallback) | **Retire** | Vector line drawings of physical objects, with strokes below L2. Each is replaced by an image asset or by chalk drawn as handwriting. |
| `03-origin/img/desk.jpg` | **Retire** | A bare top-down wood plane that read as a flat brown fill. r3's desk sits inside a library reading room, lamp-lit, with objects on it. |
| `03-origin/img/library.jpg` | **Retire** | A top-down ring of shelves. Its look, lighting and perspective don't match the r3 reading room, so the pull-out at the end of Unit 3 gets new plates made in the same light and perspective as the new desk. |
| `03-origin/img/paper.png` | **Retire** | It's RGB with no alpha, so it can't be a cut-out. It's replaced by a paper cut-out lit to match the lamp. |
| `04-board/img/board.jpg` | **Retire** | A slate crop with no room around it. r3 needs a classroom: room plate, blackboard with frame and rail, desks, window light. |
| `02-work/img/landmask.png` (and fallback) | **Retire as visual** | The r2 globe was drawn dots. r3 uses a real night-Earth image with city lights. The mask may stay as data only (where cities are), not as something seen. |
| `assets/audio/narration/master.wav` | **Keep**, except for changed lines | It's the published voice master (Hadi's cloned voice). L01 needs a new take ("Did you know 3.2 quadrillion tokens…"), and so does L13 (respelled "red" for past-tense "read"). The other lines are kept unless their transcript changes. |
| Retakes L04, L07, L20, L22, L23 | **Keep** | Approved transcript lines. Each take will be re-checked for pronunciation under explainer-audio-mix §3. |
| Agent voices A1–A4 | **Keep the takes, redo all processing** | The words are approved. The radio processing, cuts and channel changes are rebuilt (review points 1–2). The blind listen is still open. If a line stays unclear after processing, a new take is requested. |
| Synthesized `music.wav`, `fx.wav`, `radio.wav` (all units) | **Retire** | Synthesized effects failed identification (the chalk read as crumpling paper), and the Unit 3 bed was a noise bed (A6, A7). They're replaced by generated or recorded effects and an instrumental music track. |
| Fonts: Inter, InterDisplay SemiBold, Crimson Text | **Keep** | They meet T7 at the r3 sizes. |
| `Montserrat-VF.ttf` on the board | **Retire for chalk** | It renders Thin by default, and a typed font isn't chalk handwriting (L4). It's replaced by stroke-path chalk lettering, or a handwritten chalk face drawn along its strokes. |
| Mono fonts (Anonymous Pro, DejaVu Sans Mono) | **Re-judge per shot** | They're kept only where a shot shows a screen or code, and only at T1 sizes. |

## Codex's existing library

Codex's M3 manifest lists about 750 images (calendar leaves, banks, opening words, washes and so on), built for its own scenes. Before requesting anything, each r3 asset is checked against that library. A match is reused only if it fits the r3 scene's place, light and perspective. Most of that library was made for Codex's dark-field staging, so most r3 scene plates are expected to be new.

## New assets for r3 (first pass; the final list comes with the shot plan)

Every image is a PNG or WebP. Layered pieces have alpha. Each is lit to match its scene's light direction and time of day.

| Unit | Scene plates | Cut-outs and props |
|---|---|---|
| 1 Scale | Dark room at dusk: wall, window frame (foreground layer), sill. City skyline at dusk in three depth layers (far skyline, mid buildings, sky with clouds). | An old radio with a glowing dial and a tuning needle. Starling silhouettes in 6–8 wing poses for the flock. |
| 2 Work | The city at night: street-level plate, building faces in two depth layers, rooftop and aerial plates, a region at night, Earth at night with city lights. Power lines and pylons; data-cable runs. | Window interiors for each example (someone searching, translating a notice, reading a document, asking a question). Distinct physical-power images (steam engine, loom, locomotive, factory, printing press) and distinct cognitive-power images (a doctor reading a scan, a scientist at a whiteboard, a translator, an engineer at a drawing). |
| 3 Origin | Library reading room at night (shelves receding, warm lamp light). A desk surface plate from above in the same light. Pull-out plates of the room from higher viewpoints, all in matching perspective. | A green banker's lamp; the "Attention Is All You Need" paper (folded, then open); a dictionary (closed, then open); a cup; a pencil; word tiles; a rubber stamp and its ink mark. |
| 4 Board | Classroom in the morning: a room plate with window light falling across desks, and a blackboard with wooden frame and chalk rail as its own layer. | Chalk stick, felt eraser, chalk dust; chalk handwriting as stroke paths. |
| Audio | — | Instrumental music (licensed or generated) with attribution. Effects: radio tuning sweeps and static bursts, a chalk tap and scratch, an eraser swipe, paper and page sounds, a stamp thud. |

Requests go to Codex through `HQ.json` together with the r3 shot plan, with one prompt per asset (subject, angle, lighting, size, alpha).

## Intake log

| Date | Asset | Check | Result |
|---|---|---|---|
| 2026-11-28 | A1, L01, L13 takes (Codex f90ab83) | 48 kHz WAVs; speech measured with `tools/beats.py --take`. A1 is the single clause "Forty-page contract red." (1.66 s). L01 opens with "Did you know" (4.52 s). L13 is 2.69 s, with "red" measured at 2.12 s. | **Accepted.** Timeline regenerated with `tools/timeline.py` (film end 149.6 s). The pronunciation still needs a human listen (explainer-audio-mix §2). |
| 2026-11-28 | U1-room, U1-window-frame, U1-radio, U1-radio-dial-glow, U1-radio-needle, U1-sky-dusk, U1-skyline-far, U1-skyline-mid, U1-clouds, U1-starling-sheet (Codex 2f03519) | Every size matches the request. Alpha is a real channel wherever requested: the room's window opening is transparent, and the skylines' and clouds' skies are transparent. The dial glow and needle are registered to the radio's dial window. Light is dusk throughout. | **Accepted, all 10.** One note: the tuning needle is very thin in the image, so the build gives it a slight glow so it reads at phone size (I9). |
| 2026-11-28 23:05Z | A1, L01, L13 takes | Human listen by Hadi: "they seem right to me. You can use them." Note: Codex says A1 is the first clause of the original agent take. Hadi heard it and approved it. | **Approved by Hadi.** The pronunciation check is closed. |
| 2026-11-29 02:30Z | From the Drive folder `R3 production assets` (protocol: AGENTS.md): 47 images for U2 (24), U3 (20, including U3-block-1…3) and U4 (5); Kalam Regular and Bold with their OFL licence; music-r3 plus its keys, pad and pulse stems (150 s, 32 kHz); 21 effect files (3 tuning sweeps, 2 whooshes, 6 chalk phrases, 3 chalk taps and singles); audio credits | Moved in with `tools/intake.py`. Every image matches its requested size, and every cut-out has a real alpha channel. Opaque plates came as JPEG, as the handoff allows, so their PNG placeholders were removed. U3-lamp-cone and U3-dictionary-open have coloured fringes, but only in fully transparent pixels; on dark and grey grounds they composite cleanly. Effects are 24 kHz mono; their levels vary by up to 10 dB (sweep 3 is the loudest), so builders set each gain from the measured level (`lib.wav_level`, `wav_peak`), never one shared value. The music's level is flat at about −17 dBFS per second, with the requested stop at 80.2–81.9 s; the swell into L01 is shaped in the mix (it enters with the narrator). | **Accepted**, except: **U3-paper-half** has a readable invented title, authors and headings ("A Study on Algorithmic Generalization…"); the request asked for unreadable texture. **Redo requested.** **U3-dictionary-open** has readable entries with garbled words; also asked to redo as unreadable texture (lower priority). Used meanwhile with depth-of-field blur. |
| 2026-11-29 02:30Z | U2-facade-A, U2-facade-A-lit, U2-earth-night | Over the connector's 10 MB download limit | **Waiting**: asked for `-L`/`-R` halves (HQ s-claude-012). Placeholders stay. |
