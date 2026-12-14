# ATOM-B015-CAPTION-CPS (row 6844) producer report — 2026-12-14 12:25 EST

STATS: staging head 04107bbb; b011-015.json blob b21cc5fe == stage state rem; B015 narration 209 chars, take 11.9525 s, raw 17.49 CPS; rendered cues 17.77 / 15.08 / 17.72 CPS (max under 20 hard cap, was 21.9); validate_compartments 0 errors; validate_scene 24 pre-existing errors untouched; json_writes 0 (no legitimate JSON lever); legibility_census crashes on compartment form (KeyError 'start'), measured from word onsets per live.js captions().

CLAIMS:
- Original 21.9 CPS hard-cap breach already fixed by locked-wording retake (TX-B015-ARITH row 8954): every rendered cue <= 17.77 CPS < 20 cap.
- 17 CPS target residual on cues 1/3 (+0.72-0.77) has no JSON-only fix: no caption-span field in staging JSON, captions derive from word onsets; split worsens CPS, span extension needs fake word times/time-stretch/wording change (forbidden). Gated on row 7027 player minhold (fixes cue 3, cue 1 clamps) or a slower-retake decision.
- Row flipped done-unreviewed with full evidence in jobs/ctx/6844.md RESULT.
