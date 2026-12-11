# OBS — transitions and holds (topic 8), 2026-12-11

Research + measurement for the learning loop. Sources below; film numbers
from `plans/knowledge/obs/transitions_census.py` on the live JSON
(`pipeline/wt/system/scenes/section-zero/*.json`, B001–B039, 39 beats,
21,306 keyframes, 30 fps).

## What the research says

- **Cut is the default.** Murch, *In the Blink of an Eye* (2nd ed., 2001):
  Rule of Six — emotion 51%, story 23%, rhythm 10%, eye-trace 7%,
  2D plane 5%, 3D continuity 4%. Cut 1–2 frames *before* the blink, never
  in the middle of it; cut on motion / on the thought finishing, not after it.
  https://strobofactory.net/en/blogs/blog/why-film-cuts-go-unnoticed-blink-editing
- **Edit blindness.** Smith & Henderson (2008), *J. Eye Mov. Res.* 2(2):6 —
  viewers miss cuts when attention is gathered on a face or a moving hand
  and the next shot's key element sits where the eye already is; cuts on
  motion and on action are the most invisible.
  https://en.wikipedia.org/wiki/External_rhythm (summary) — primary: Smith &
  Henderson 2008.
- **Dissolve durations converge across practice guides** (24 fps):
  2–6 frames soft cut; 12–24 frames (0.5–1 s) standard passage of time;
  12–48 frames (0.5–2 s) full standard band; 36–72 frames (1.5–3 s)
  memory/emotion; >3 s a statement, once per film. Under ~8 frames
  (0.33 s) reads as a rendering mistake, not a choice.
  https://genvidatlas.com/transition-types/ ·
  https://domer.io/blog/smooth-video-transitions-professional-editing-guide ·
  https://orelon.ai/blog/cinematic-video-transitions-guide ·
  https://flashboards.yaroflasher.com/learn/editing/dissolve/
- **Fades are structural.** 1–2 s fade to/from black = act or chapter break;
  a 2 s fade mid-scene is a mistake. Dip to black/white is punctuation,
  never a scene-to-scene connector. (domer.io, orelon.ai)
- **Audio leads the picture.** J-cut: next scene's sound arrives ~2 s
  before its picture; L-cut: previous sound lingers over the new image.
  Hard cuts land best 1–3 frames after the action peaks. (orelon.ai)
- **Shot length (ASL).** Cutting (2016, 210 films hand-counted): 10.5 s
  (1930–55) → 4.3 s (1990–2015). Bordwell: 8–11 s pre-1960 → 4–6 s recent.
  Salt: 9.3 s (1959) → 5.5 s (1999). Follows (2026, 8,770 films, automatic
  cut detection): median ~4.7 s today, flat since ~2003. Murch: action
  ~25 cuts/min, dialogue ≤6 cuts/min.
  https://www.bransfordmedia.com/research/are-videos-cutting-faster/ ·
  https://stephenfollows.com/p/how-many-shots-are-in-the-average ·
  http://cinemetrics.uchicago.edu/article/5dcb488e-0f5c-4a5c-824b-a052518861ba
- **Holds.** Animation practice (Thomas & Johnston, *The Illusion of Life*):
  a moving hold — the figure keeps breathing/micro-moving — reads alive;
  a dead hold reads as a freeze. In our film a "hold" is a stretch with no
  new keyframed event while narration carries; the PACING.md gap band
  (0.6–1.2 s between lines) is the audio side of the same rule.

## What our film actually does (transitions_census.py, B001–B039)

- **Beat durations (our shot lengths): median 7.47 s**, min 2.17 s (B004),
  max 13.10 s (B035). 13 beats 2–6 s, 26 beats >6 s, 0 beats <2 s.
  Longest: B035 13.10 s, B027 12.33 s, B032 11.23 s, B030 10.42 s.
  Longer than modern-film ASL (~4.7 s) — expected: one beat = one idea,
  and the camera moves inside the beat instead of cutting. The risk is a
  beat >10 s with no internal camera/visual change, i.e. a dead hold.
- **Opacity ramps (217, ≥0.5 swing): median 0.30 s.** 120 pop-like <0.33 s
  (instant appearances — the film's pop-in style, effectively cuts);
  21 soft-cut 0.33–0.5 s; **56 standard-band dissolves 0.5–2 s**;
  20 slow fades >2 s, including the B031 chip/ray set fading 1.0→0.0
  over ~79 s across B031–B039 (a deliberate slow fade-out, not a beat
  transition).
- **Beat boundaries: 38. 36 are hard cuts; 2 use a dissolve, both in-band:**
  B021→B022 (tint-history 1.07 s fade-in + size-column 1.33 s fade-out
  across 139.25 s) and B038→B039 (chip-galleon 0.52 s fade-in across
  273.22 s). Three sub-0.33 s pops happen to straddle a boundary
  (handoff-rest-shadow 0.18 s, speed-label 0.30 s, tipdot-galleon 0.15 s) —
  element appearances, not beat dissolves. **No fade to black anywhere in
  live B001–B039; no end-screen zone yet** (see ATTENTION.md).
- **Holds at boundaries (keyframe gaps; sampled tracks compress medians
  toward 0, so read the tails, not the median):** settle median 0.06 s,
  entry median 0.04 s — the picture changes right up to and right after
  most boundaries. Long real holds: settle B010 7.15 s, B038 6.04 s,
  B034 2.67 s, B012 2.38 s; entry B012 4.42 s, B013 4.20 s, B034 3.23 s,
  B020 2.80 s, B010 2.08 s, B016 2.07 s — picture static while narration
  carries. 28/38 settles and 25/38 entries are <0.5 s.
- **Holds at boundaries, cue-based (the rule's measurement; root cues
  cover B001–B020 only, 156 cues): 6 of 20 boundaries have a cue <0.5 s
  on BOTH sides — B009, B012, B013, B016, B017, B019** — a new event
  fires immediately before AND after the beat change, no re-orientation
  breath. B021+ cues live in fragment signals, not the root dict, so the
  census cannot score them yet (method gap, not a pass).

## Judgement

- The film is cut-driven (36/38 hard cuts) with dissolves rare and
  in-band — that matches the grammar. No breach in dissolve choice.
- The 120 sub-0.33 s opacity ramps are not breaches either — they are
  pop-in appearances (cuts by another name). The rule they must satisfy:
  any ramp *meant* as a dissolve must be ≥0.5 s; a 0.08–0.33 s ramp
  presented as a fade reads as a mistake.
- Open watch items, not breaches: B035/B027/B032/B030 beats >10 s (check
  each has an internal camera or visual change — if the picture is static
  for >10 s it is a dead hold); the 25 boundaries with <0.5 s entry hold
  (the next beat's first visual event fires almost immediately — check the
  viewer has time to re-orient, DENSITY.md ≥0.5 s event spacing applies
  across the boundary too); no fade-to-black exists for the unit breaks
  the film will need (U01→U02 etc.) — decide when the arc lands, do not
  add one now.
