# TRANSITIONS — cuts, dissolves, fades and holds at scene changes

Condensed rules, topic 8 of the learning rotation (2026-12-11). Sources:
Murch, *In the Blink of an Eye* (2nd ed., 2001); Smith & Henderson (2008)
*J. Eye Mov. Res.* 2(2):6 (edit blindness); Cutting (2016, 210 films);
Bordwell, *The Way Hollywood Tells It* (ASL 8–11 s → 4–6 s); Salt (1974–);
Follows (2026, 8,770 films, median ASL ~4.7 s); dissolve/fade practice
guides (genvidatlas, domer.io, orelon.ai, flashboards). Full notes + film
numbers: `plans/knowledge/obs/OBS_transitions_2026-12-11.md`.
Measure with `plans/knowledge/obs/transitions_census.py`.

## Rules

| Rule | Number (min / target / max) | How to measure from the JSON |
|---|---|---|
| Cut is the default | Hard cut at every beat/scene boundary unless the story needs time passage or a comparison → dissolve. Cut on motion / on the thought finishing, 1–2 frames *before* the blink, never in the middle of it (Murch Rule of Six: emotion 51%, story 23%, rhythm 10%, eye-trace 7%, 2D 5%, 3D 4%) | Count boundaries vs dissolves in transitions_census.py: film is 36 hard cuts / 2 dissolves of 38 boundaries |
| Dissolve duration | 0.5–2 s standard (12–48 frames @24 fps); 0.08–0.25 s = soft cut; 1.5–3 s = memory/emotion; >3 s = a statement, once per film. **<0.33 s presented as a dissolve reads as a mistake** — a sub-0.33 s opacity ramp is a pop-in (a cut by another name), never call it a dissolve | Opacity ramps in node tracks (transitions_census.py): film median 0.30 s, 120 pop-like <0.33 s, 56 in the 0.5–2 s band, 20 slow fades >2 s |
| Fade to/from black | 1–2 s, structural only (unit/act break); never mid-scene; dip to black is punctuation, never a scene-to-scene connector | Search node opacity ramps to/from 0 across the whole frame: film has **none** in live B001–B039 — decide at the arc, do not add one now |
| Beat duration (one idea per beat) | 2–10 s target; **>10 s flag** — the beat must contain an internal camera or visual change or it is a dead hold; <2 s flag (too short to read) | Beat start→end (transitions_census.py): film median 7.47 s, max 13.10 s (B035); >10 s: B035, B027, B032, B030 |
| Hold at a scene change | ≥0.5 s without a new attention-demanding event on **at least one side** of the boundary (settle or entry); **both sides <0.5 s = flag** — the viewer gets no re-orientation breath (DENSITY ≥0.5 s event spacing applies across the boundary too) | Cue-based holds in transitions_census.py (root cues cover B001–B020): **6 of 20 boundaries fail** — B009, B012, B013, B016, B017, B019. Raw-keyframe holds are a floor only (sampled tracks compress them toward 0); B021+ cues live in fragment signals, not scored yet |
| Audio leads the picture | J-cut: next scene's sound ~2 s before its picture; L-cut: previous sound lingers over the new image; hard cuts land 1–3 frames after the action peaks | Audio runs vs beat starts (audio_runs in the fragment JSON); no J/L-cut measurement exists yet — eye-check at PLAN |
| Shot length (context) | Modern-film ASL ~4.3–4.7 s (Cutting, Follows); dialogue ≤6 cuts/min, action ~25 cuts/min (Murch). Our beats run longer (median 7.47 s) because one beat = one idea and the camera moves *inside* the beat — judge a beat by its internal movement, not by ASL alone | Beat durations above; a >10 s beat with no internal camera move is the breach, not the length itself |

## What the film measures (2026-12-11)

- 38 boundaries: 36 hard cuts, 2 in-band dissolves (B021→B022 tint 1.07 s +
  size-column 1.33 s; B038→B039 chip-galleon 0.52 s). Dissolve choice: no breach.
- 120 sub-0.33 s opacity ramps are pop-ins, not failed dissolves — but any
  ramp *meant* as a dissolve must be ≥0.5 s.
- Watch items (not breaches): beats >10 s (B035 13.10 s, B027 12.33 s,
  B032 11.23 s, B030 10.42 s) — check each has an internal camera/visual
  change; 6 boundaries with no re-orientation breath (B009/B012/B013/B016/
  B017/B019); no fade-to-black exists for the unit breaks the arc will need.
