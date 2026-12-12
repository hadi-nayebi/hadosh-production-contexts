# KNOWLEDGE INDEX — Section Zero condensed standards (one line per doc: topic, the key numbers, file)

| Topic | Key numbers | File |
|---|---|---|
| 1) Pauses and pacing | Between-line gaps 0.6–1.2 s (target 0.8–1.0 s); 1.5–2 s at unit boundaries; density ≤75%; running ≤140 wpm (flag >170) | `plans/knowledge/PACING.md` |
| 2) Animated events per beat, visual density | ≤3–4 new elements per beat; ≥0.5 s between attention-demanding events (≤2/s); one pulse per onset | `plans/knowledge/DENSITY.md` |
| 3) Elements in one frame, visual clutter | ≤4 items at a glance; ≤8 chunks and ≤6 labels per frame; ≤4–5 moving objects; ≥1 cap-height label spacing; >12 chunks = defect | `plans/knowledge/CLUTTER.md` |
| 4) Audio-visual sync offsets | Pulse peak −40..0 ms vs stressed onset (target −20 ms); lip-sync detect +45/−125 ms, accept +90/−185 ms; shutter click ±33 ms of flash; entries start ≥0.2 s before the word; err late, never early | `plans/knowledge/SYNC.md` |
| 5) Motion principles | Spline for multi-key moves, 0 interior stops; duration ~√distance, 0.15–1.0 s (camera 0.8–2.0 s); peak ≤6 px/frame; entries decelerate, exits accelerate, moves ease in-out; ζ 0.7–0.8, overshoot ≤5%; camera moves are the cut's only | `plans/knowledge/MOTION.md` |
| 6) Text legibility on phone | Labels cap ≥34 px target / 27 px floor at 720p; contrast 4.5:1 floor / 7:1 target (solid plaque); captions ≤17 CPS target / 20 cap, ≥0.83 s on screen, ≤42 chars/line (≤25 in 9:16), ≤2 lines; labels ≤3 words / ≤20 chars, ≥0.83 s on screen | `plans/knowledge/LEGIBILITY.md` |
| 7) Music under narration | Ducked music 10–14 LU under the voice (≥8 LU floor; 20 dB AAA stretch); duck attack 20–50 ms (target 40), release 300–800 ms (target 500–750), hold through gaps <1 s; every score edit on a downbeat, loops of 4/8/16 bars; master −14 LUFS ±1, TP ≤−1 dBTP; LRA ≤8 LU | `plans/knowledge/MUSIC.md` |
| 8-HQ) Attention + end screens | 1–2 sentences/beat flag ≥4; 1 head+1 layer+≤8 tokens, weights sum 1; end screen last 5–20 s, 2 elements; cards ≤2 within 5 s of mention | `plans/knowledge/ATTENTION.md` |
| 8) Transitions and holds at scene changes | Hard cut default (Murch, cut 1–2 frames before the blink); dissolve 0.5–2 s standard, <0.33 s as a dissolve = mistake (pop-in, not a dissolve); fade to black 1–2 s structural only; beat 2–10 s target, >10 s flag without an internal camera/visual change; ≥0.5 s event-free on at least one side of a boundary, both sides <0.5 s = flag (6 of 20 fail: B009/B012/B013/B016/B017/B019); J-cut audio ~2 s before picture | `plans/knowledge/TRANSITIONS.md` |
| 9) Explainer story structure | Unit ≤6 min (540 s hard cap); hook (question + viewer role) ≤30 s; 1 advance organizer per unit in its first beat (≤1 sentence); ≥1 signpost per beat, spoken or visual (0 spoken + 0 visual = REVIEW); every named setup has a payoff beat, gap 60–180 s; ≥1 recap beat per unit; payoff becomes the next setup; motifs pay off ≥2× | `plans/knowledge/STORY.md` |
| 10) 3D data/space readability | 3D only for true 3D data; 13 arrows, 5–8 labels; rays ≥10 px, axes ≥4 px, leaders ≥4 px at 720p (≥1 px phone); ≥2 depth cues; 0 labelled occluded; FOV in JSON | `plans/knowledge/SPACE3D.md` |
| Voice: fal cloned voice | fal only for Hadi-approved final wording; pace 4.8–5.4 syl/s; in-take gaps 0.4–0.7 s; never time-stretch; exaggeration 0.62, cfg 0.30, temperature 0.70 | `plans/knowledge/VOICE_FAL.md` |

| 11) Narration speed for learning | Running 110–140 wpm over ≥30 s window (flag >170, hard >190); speech 140–170 wpm; voice 4.8–5.4 syl/s; density ≤75%; new term ≤140 + ≥0.6 s pause | `plans/knowledge/NARRATION.md` |

| 12) Colour and emphasis | Categorical ≤6 target / ≤8 hard per frame; 1 accent hue/unit; colour never alone (2nd cue or lightness ≥3:1); meaningful graphics ≥3:1 vs bg; dim context opacity 0.25–0.45, 1 highlighted group; palette in JSON | `plans/knowledge/COLOUR.md` |

Rotation exhausted 2026-12-11 (12/12). Next: re-open doc with weakest sources / lowest uptake / most breaches. 2026-12-11 23:40 re-opened SPACE3D (line-weight arithmetic, see LEARNING_LOG); As of 2026-12-12 00:39 census: COLOUR 2, NARRATION 4, VOICE_FAL now counted (was invisible to census); lowest uptake is timing as STD-B019/B020 run.
