# NARRATION — narration speed for learning (wpm, syl/s, density)
Knowledge doc · source study `plans/knowledge/obs/OBS_narration_2026-12-11.md` (learning loop topic 11, 2026-12-11). PACING.md owns gaps; VOICE_FAL.md owns take pace. This doc owns the *rate the viewer must absorb*.

## Rules (numbers first)
| # | Rule | Band |
|---|---|---|
| 1 | **Running rate** (words ÷ film time, pauses in), judged over a **≥30 s window**, never one short beat: target **110–140 wpm**, flag >170, hard flag >190 sustained | 110–140 / flag 170 |
| 2 | **Speech rate** (words ÷ speech time): **140–170 wpm** ordinary explainer; comprehension decline begins ~275 wpm audio-only — never design near it | 140–170 |
| 3 | **Voice pace** (Hadi band, wins): **4.8–5.4 syl/s** speech-only; >5.5 = re-take, never time-stretch | 4.8–5.4 |
| 4 | **Density** speech ÷ film **≤75%** (PACING rule 7); fix with pauses, never slower voice | ≤75% |
| 5 | **New/hard term** (first naming, numbers, equations): slow the *window* — term + ≥0.6 s pause after, running rate of that beat ≤140 wpm | ≤140 |
| 6 | **Variation**: rate may burst to ~190 wpm for familiar/connective lines if the 30 s window stays ≤140 and a ≥0.6 s pause follows | burst ≤190 |
| 7 | Second-language / older / driving listeners: design to the low end, **110–130 wpm** running | 110–130 |

## Film status (2026-12-11, narration_census.py on STD bullets B001–B012)
Running wpm per beat n=11, median 182, 6/11 >170 flag (B001 182, B003 216, B005 208, B008 212, B010 204, B012 206) — but beats are 2–10 s, so rule 1's 30 s window is the verdict, not these; PACING's whole-film median was 171 wpm, density 82% — both over band. Voice pace n=7, median 4.56 syl/s (clip-span method understates; speech-only runs ~0.5 higher), B005 6.0 breach. B001–B010 Hadi-approved: informational.

## How to measure
`python3 plans/knowledge/obs/narration_census.py` (parses std.pacing bullets); for a window, sum words + beat durations over ≥30 s from scene JSON. STD writes std.narration.* (window_wpm, speech_wpm, density, new_term_rate). Single-beat running_wpm = informational, never BREACH (2026-12-12: B017 186 / B019 178 / B020 154 were labelled BREACH on 7–9 s beats, contradicting rule 1).

## Sources
- Robinson et al. (1997) Contemp Educ Psychol 22:260–267 — 100 wpm lecture > 150/200 on comprehension + importance — https://bpb-us-e1.wpmucdn.com/websites.uta.edu/dist/f/5265/files/2025/05/1997RSSR.pdf
- Tauroza & Allison (1990) via Griffiths (1992): average speech 125–160 wpm; learners comprehended 127 >> 188/250 wpm — https://iread.education/resources/storytellers/how-to-narrate-a-story-for-language-learners
- Murphy et al. (2022) Appl Cogn Psychol 36:69–82; Murphy, Hoover & Castel (2023) Memory 31:802–817 — little loss to 2× (~315 wpm) immediate, delayed + older-adult cost; decline ~275 wpm (Foulke & Sticht 1969) — https://thedebrief.org/science/speed-learning-is-possible-but-up-to-a-point
- Guo et al. (2014) edX mean 156 wpm (PACING.md); Verhagen (1994) ≤140 wpm, ~2/3 density (PACING.md)
## Loaded by
STANDARDS.md §13 · STD.md · CTX.md · WORKER_BRIEF.md · OBSERVE.md · REVIEW.md · PLAN.md
