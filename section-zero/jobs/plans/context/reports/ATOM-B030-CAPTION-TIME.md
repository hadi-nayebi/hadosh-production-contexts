# ATOM-B030-CAPTION-TIME (row 6973) producer report — 2026-12-14 12:29 EST

STATS: staging head 091ef268, stage queue 0; b026-030.json blob cf1ac2b0 == stage state rem; B030 caption 163 chars, compartment 10.503 s, take-30 at 0.5373, ravi-b030 8.626 s; rendered cues (live.js fallback) 3.458 / 5.187 / 2.107 s, CPS 15.33 / 15.42 / 13.29; onset-model cues 3.010 / 3.600 / 2.230 s; validate_compartments 0 errors; validate_scene 24 pre-existing errors untouched; json_writes 0 (no legitimate JSON lever); legibility_census crashes on compartment form (KeyError 'start'), cues replicated from live.js captions().

CLAIMS:
- Caption_time already fixed: every rendered chunk inside the 0.83–7 s band under both the live.js fallback model and the word-onset model; the breached 8.79 s was the whole beat counted as one cue (163 chars / 18.5 CPS speech span).
- CPS residual named, not hidden: onset-model middle cue 22.22 CPS (over 20 cap) if spec.words is wired; live-tree census rendered CPS 18.8 (over 17 target, under cap). No caption-span/cue field exists in staging JSON; fix needs player cue logic, gated on row 7027 ATOM-PLAYER-CAPTION-MINHOLD (pending). No fake word times, no wording change, no live edit.
- Row flipped done-unreviewed with full evidence in jobs/ctx/6973.md RESULT.
