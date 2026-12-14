# ATOM-B029-CAPTION-TIME (row 6972) producer report — 2026-12-14 12:29 EST

STATS: staging head 091ef268; b026-030.json blob cf1ac2b0 == stage state rem; B029 caption 132 chars renders as 4 sentence cues 1.990 / 1.359 / 3.101 / 1.890 s (band 0.83-7 s, longest 3.101 s; was one 8.83 s chunk), CPS 15.58 / 16.19 / 13.87 / 17.46 (all under 20 cap); validate_compartments 0 errors; validate_scene 24 pre-existing errors untouched; json_writes 0 (already split, no legitimate JSON change); legibility_census crashes on compartment form (KeyError 'start'), measured from word onsets per live.js captions().

CLAIMS:
- Caption-time breach already fixed: captions() flushes at each of B029's 4 sentence ends, every rendered chunk inside the 0.83-7 s band and under the 20 CPS cap, wording/voice unchanged.
- 17 CPS target residual on cue 4 (+0.46) has no JSON-only fix: written.caption is text only, no cue-timing field in staging JSON; fixing needs fake word times or wording/voice change (forbidden). Gated on row 7027 player minhold (9.333 s compartment has linger room after cue end 8.731).
- Row flipped done-unreviewed with full evidence in jobs/ctx/6972.md RESULT. Deep link ?t=B029.
