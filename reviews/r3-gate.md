# Review gate, round 3 (delivery candidate)

Render: `renders/quadrillion-claude-scale.mp4` (not committed: over GitHub's 100 MB file limit; rebuild with the README).
151.0 s, H.264 1920×1080, 30 fps, 4,530 frames; AAC 48 kHz stereo, 320 kb/s.
Made from the round 2 full render plus three re-rendered stretches (79.2–87.5 s, 91.0–101.93 s, 118.13–139.17 s),
cut and joined at the source's keyframes with no re-encode. At every join the frame-to-frame change matches the
source to 0.1 grey levels, so there is no visible seam.

## What rounds 1 and 2 found, and what changed

| Round | Finding | Fix |
|---|---|---|
| 1 | Two 2 s still frames (76.1–78.4, 126.1–128.1) | slow lean-in through "think about it" (u2) and a slow push (u4) |
| 1 | Window establishing shot small (88–90 s) | camera framing 0.92 → 1.32 at "the" |
| 1 | Attention threads 3 px | base 6 px; weights 4–16 px |
| 1 | 10 s per frame render in U1 | blur filter on soft motes removed (no visible change) |
| 2 | 0.53 s rests at 81.3 and 126.1 s | a slow drift on "physical power"; one continuous settle in U4 |
| 2 | Third job card slid out of frame while being read (135 s) | the hold keys in the U4 camera had been lost in a code comment; restored |
| 2 | Labels printed on objects were checked at one camera only | new `tools/qa/drift.py` follows every such label through the real camera at every frame |
| drift | Paper authors line 46.7 px while the camera pushes in (91.5 s) | stage size 48 → 52 (now ≥ 50 px throughout) |
| drift | "2017" still fading as the pan to "today" moved it 14 px past title-safe | fades out before the pan starts |
| drift | "today" appeared 0.08 s before the pan landed, 30 px past title-safe | appears 0.1 s after the word, as the pan lands |

## Step 1: measured checks

| Check | Limit | Measured | Result |
|---|---|---|---|
| Primary text size | ≥ 63 px | min 64 px (44 labels) | pass |
| Secondary text size | ≥ 48 px | min 48 px (21 labels) | pass |
| Title size | 80–120 px | 80–110 px (8 labels) | pass |
| Title-safe while visible | 96–1824 × 54–1026 | all labels at authoring; 23 object-printed labels followed every frame (`drift.py`) | pass |
| Contrast | 4.5:1, titles 3:1 | 70 of 70 labels pass on rendered frames; lowest 5.16:1 (series line) | pass |
| Strokes | any ≥ 2 px; secondary ≥ 4; primary ≥ 6 | thread base 6 px, attention weights 4–16 px; dashed thread 6 px | pass |
| Overlaps, lines across text | none | layout.py: 0 problems in all 4 units | pass |
| Labels at once | ≤ 6 | max 6 (14.2 s, 104.2 s) | pass |
| Subject size while discussed | ≥ 50% width or 60% height | read on contact sheets: cube, boards, paper, tokens, cards | pass |
| Voice vs music | ≥ 20 dB (22 target) | 22.0–29.4 dB per line (L16 has no music) | pass |
| Voice vs effects | ≥ 20 dB within 0.3 s of speech | no effect within 0.3 s of speech | pass |
| Effect in a gap | ≥ 10 dB under narration | one effect (86.05–87.55 s): −12.0 dB, 0.33 s from the nearest word | pass |
| Effect over black | none (S9) | under the effect the darkest frame has p95 luma 90/255 and 27% of pixels above 40 | pass |
| Noise beds | none | music is the only layer under speech | pass |
| Loudness | −14 LUFS, ≤ −1 dBTP | −14.0 LUFS integrated, −1.3 dBTP, LRA 4.1 LU (on the delivered MP4) | pass |
| Still stretches | none unintended > 0.5 s | 0 | pass |
| Single-frame repeats inside motion | none | 0 | pass |
| Render seams | no jump | 17 shot changes on `seams.jpg`: whips, push-throughs, rack focus; the 3 splice joins match the source | pass |

Listening on a phone speaker and headphones: no human listener was available to this session; the measurements above stand in, and the listen is pending.

## Step 2: the film, shot by shot

Contact sheets at 1 frame per second (`contact-00..03.jpg`), phone width (`phone-00..03.jpg`), seams (`seams.jpg`).

| Shot | Time | Place | Smells found |
|---|---|---|---|
| Token keyboard pull-out | 0–5 s | key caps, Blender | none |
| Cube over the city, ×330, public text, ×10 ring | 5–40 s | city at dusk, Blender | none |
| Street boards: weather, message, summary | 40–53 s | night street, Blender | none |
| Street pull-back: millions, billions | 53–59 s | night street | none |
| Translation boards | 59–63 s | night street | none |
| Electron and token streams | 63–71 s | avenue, power line | none |
| Cube over the factory grid: think about it, physical and cognitive power | 71–86 s | industry plate under the city | none |
| Push through the window | 86–90 s | office window at night | none |
| Paper: Attention Is All You Need | 90–95 s | lamp-lit desk | none |
| Translation cards | 95–102 s | desk | none |
| Next-word tiles, attention threads | 102–118 s | desk, close | none |
| Transformer and the flock | 118–125 s | desk, stack | none |
| Ruler 2017 to today, job cards | 125–139 s | desk | none |
| Out through the window to the city, promise line, end title | 139–151 s | city | none |

## Step 3: Hadi's points

Dec 13 messages:

| Point | Status | Evidence |
|---|---|---|
| Same transcript, at most 20% changed | resolved | 5 of 345 words changed (≈1.5%); `plan/DIRECTOR.md` |
| Section Zero system: video-agnostic HTML compiler, JSON with every decision, asset folder | resolved | `engine/`, `video.json`, `units/*/direction.json`, `assets/` |
| Can be iterated by changing JSON and assets | resolved | this round's fixes were JSON-only edits and partial re-renders |
| Nothing objectively incorrect | resolved | this file; every check above passes |
| Style and personality, nothing random | resolved | one place per unit, one palette, one easing; reasons in `plan/DIRECTOR.md` |
| Pauses and element counts based on research | resolved | labels ≤ 6, holds for reading time, 22 dB music rule; sources in the plan and skills |
| Motion graphics with depth, not PowerPoint | resolved | Blender plates in three planes, parallax camera, flocks; contact sheets |
| Voice not robotic | resolved | Hadi's own recorded narration; two cloned-voice retakes (L01, L13) |
| Assets rendered well in Blender | resolved | `tools/blender/`, plates in `assets/` |
| Work on its own, come back only when done | resolved | this delivery |

Earlier review points that still apply (from the Nov 28 review of the old cut):

| Point | Status | Evidence |
|---|---|---|
| P3, S1, S7 effects never compete with speech | resolved | one effect, in a gap, −12 dB |
| P6 "think about it" pause | answered | 1.2 s after "it" (77.24 → 78.44 s), the same as the film's other paragraph gaps (0.6 s within a thought, 1.2 s between, 2.0–2.2 s at unit changes), so the beat lands without stalling; a slow lean-in carries it, and this cut has no effect there |
| P7 "read" said as "red" | resolved | L13 cloned retake |
| P8 "Did you know" opening | resolved | L01 from 1.54 s |
| P9–P12, P21 sizes and strokes | resolved | size and stroke rows above |
| P13 ×10 shown in frame | resolved | 32.5–39.5 s, "more than 10×" in frame throughout |
| P14 stream labels in frame | resolved | 64.5–70.5 s |
| P15 frame use, no lines across words | resolved | layout.py 0 problems; 102–118 s |
| P16 flocks | resolved | ×10 ring (30–40 s), transformer flock (118–125 s), agents on the job cards (133–135 s) |
| P17 distinct physical and cognitive images | resolved | industry plate (80–82 s), cube and city grid (84–86 s) |
| P18 no purposeless dots | resolved | every particle is a token on a path |
| P19, P20 real scenes and assets | resolved | shot table above |
| S9 no effect over black | resolved | measured row above |
| S10 nothing delivered unless every file is final | resolved | `tools/qa/preflight.py` PASSED (340 asset files) |
| P1, P2, P4, P5, P22, S2–S6 radio, room tone, chalk, blackboard | answered | none of these exist in this cut |

No point is open.

## Step 4: craft scores

| Category | Score | Weakest shot |
|---|---|---|
| Direction | 4 | 125–133 s: the job cards stay blank while the tokens travel the ruler |
| Motion craft | 4 | 40–46 s: the boards are still while the tokens arrive |
| Visual assets and depth | 4 | street boards are plain panels |
| Legibility | 4 | source notes in mono at the 48 px minimum |
| Transitions | 4 | whips between the street plates |
| Audio | 4 | the human listen is pending |

No category is at 2 or below.

## Evidence

`reviews/r3-evidence/` (contact sheets, phone view, seams, still-stretch scan), `reviews/contrast-table.md`,
`reviews/audio-table.md`, and the output of `tools/qa/layout.py`, `load.py`, `drift.py` and `preflight.py`.

## Verdict

Deliver. No blockers.
