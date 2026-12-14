# LAYER-B106-5 (row 3605) — B106 voice pace

STATS: gaps_closed=0 json_writes=0 sourced_bullets=4

## CLAIMS
- Already-fixed/stale, zero duplicate credit: old bank-line pace breach fixed by ATOM-B106-VOICE-PACE row 6162 (5.48→5.03 syl/s, reviewed effective yes); wording then replaced by TX-U14-LOCK row 12840 with locked Unit 14 line (plans/context/units/unit-14/TRANSCRIPT_LOCKED.md:9). Siblings 3601–3604 parked on AUDIO-BASE-100/plan_ready block visual layers, not this measurable audio pace.
- Current staging (fresh pristine work/3358-pristine, stage head abd8033 2026-12-14 11:57 EST, queue 0 b102-109 entries): b102-109.json B106 narration matches locked line, timing.src [1145.408941, 1151.713462], pause_after 0.2, clip voice-b106 {beat: B106, at: 0.25}, asset ravi-b106 sha256 c4d2b7e653f3969dfdd91aae54c42c26b73cb2557ca9354546fdda2c0a34cd03 re-hashed == JSON, tts speed 115, never time-stretched.
- Re-measured B106_ravi.wav: ffprobe 6.104521 s; silencedetect -35dB d=0.05 silences 0.461125+0.062979=0.524104 s → speech-only 5.580417 s. Hand count 27 syl → 4.838 syl/s; JSON/pace.json count 29 → 5.197 syl/s; both inside 4.8–5.4 band.
- Validators on that tree: validate_compartments 0 errors/15 warnings; validate_scene 24 errors/50 warnings, all 24 pre-existing alt-u01-2/alt-u01-3 missing assets, none B106; no JSON change made, nothing enqueued. Deep link ?t=B106.
