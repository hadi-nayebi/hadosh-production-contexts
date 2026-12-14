# LAYER-B107-5 (row 3611) — B107 voice pace

STATS: gaps_closed=0 json_writes=0 sourced_bullets=4

## CLAIMS
- Already-fixed, zero duplicate credit: TX-U14-LOCK (row 12840) replaced the old bank-question line (voice93, 5.79 syl/s, plans/context/B107.md:58) with locked Unit 14 wording "That design was the birth of transformers, the language models behind today's chatbots." (21 syl) in staging b102-109.json B107 compartment (timing.src [1177.267462, 1182.107545], pause_after 0.2, clip voice-b107 {beat: B107, at: 0.25}); checked in work/3593-root, whose b102-109.json git blob ac823dfc equals stage state.json rem for that path, with no queued copy in STAGE_QUEUE.
- Re-measured asset ravi-b107 (B107_ravi.wav, sha256 3201b5d6…795d re-hashed = JSON): ffprobe 4.640083 s; silencedetect -35dB d=0.05 silences sum 0.728625 s (10 gaps, none ≥0.15 s); speech-only 3.911458 s; 21/3.911458 = 5.369 syl/s, inside 4.8–5.4 band. Never time-stretched (tts speed 115 per asset note).
- Validators on that tree: validate_compartments 0 errors / 15 warnings; validate_scene --no-smooth 24 errors / 50 warnings, pre-existing alt-u01 missing assets, none B107; no JSON change made, nothing enqueued. Deep link ?t=B107.
- Reviewer check: re-run the silencedetect arithmetic above on B107_ravi.wav; verdict on pace only.
