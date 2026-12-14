# ATOM-B027-CAPTION-TIME (row 6971) producer report — 2026-12-14 12:30 EST

STATS: staging head 091ef268; b026-030.json blob cf1ac2b0 == stage state rem (root de81bf6b, live.js 8ad0ea51 also == rem; queue 0 b026-030); B027 compartment 12.333 s, take 10.210375 s, narration 188 chars/3 sentences; rendered cues 2.593 / 3.620 / 4.248 s (band 0.83-7, was 10.79 single chunk); legibility_census.py B027 cue_s 4.25, rcps 18.2; validate_compartments 0 errors/15 warnings; validate_scene 24 pre-existing errors untouched; json_writes 0 (no legitimate JSON lever).

CLAIMS:
- std.legibility.caption_time already fixed on staging: live.js captions() flushes per sentence, every B027 chunk 2.59-4.25 s inside the 0.83-7 s band.
- CPS residual 17.19-18.23 (over 17 target, under 20 cap) has no JSON-only fix: no caption-span field in staging JSON (only "caption" text), split worsens CPS, span extension needs fake word times/time-stretch/wording change (forbidden). Gated on row 7027 player minhold or a slower-retake decision (6844 precedent).
- Row flipped done-unreviewed with full evidence in jobs/ctx/6971.md RESULT. Deep link ?t=B027.
