# CTX-AUD-B039 — B039 audio (voice, words, pauses, pace, pulses, gaps, music)

Job CTX-AUD-B039, row 1544, dispatcher C. Start 19:11, end 19:21 EST. OBSERVE only, json_writes=0. Rows pasted into context/B039.md `## AUD` (14 rows) + 1 GAPS line + 1 PASSES line.
Heading is `## AUDIO` (completeness.py:176 counts AUDIO rows). completeness.py after this pass: B039 audio=met, score 63.6→72.7, plan_ready=no, needed_missing=[frames] (P screen-position frames); ceremony assets, handoff.

## Method
- Cut: ffmpeg cut 257–268 s of review-cut-2e35928.mp4 → 16 kHz mono (jobs/AUD-B039/cut.raw). Live: voice asset system/scenes/assets/audio/voice/placeholder-ravi/B039_ravi.wav placed at film 273.467133 by live b036-040.json@d36ccde9 audio_runs.audio-8[voice-b039] (local copy jobs/RV-B039/wt, hash verified d36ccde9).
- Starts/ends: 10 ms RMS level scan, active > p90−20 dB, runs merged across <80 ms. Words: faster-whisper base.en on numpy arrays (jobs/AUD-B039/run.py, words_cut.json, words_live.json). Pause method: silences ≥0.15 s subtracted from speech span. Syllables counted word by word.

## Findings
1. Voice: cut 260.31–263.86, live film 273.91–277.41 (B039_ravi.wav has 0.44 s lead silence). CLOCK.md cut start 260.14 is 0.17 s early. film−cut by voice = 13.60 (not 13.33).
2. Pace: 18 syllables. Cut 3.36 s speech-only → 5.36 syll/s (in band). Live 3.32 s → 5.42 syll/s, 0.02 over 5.4 (5.72 if "every" = 3 syllables).
3. Gaps: cut B038→B039 1.19 s, B039→B040 1.04 s (B040 cut onset 264.90 by scan; CLOCK.md 264.60 / ASR 264.50 are early). Live B038→B039 1.00 s; no B040 in live, film ends 278.907 (1.50 s after voice end).
4. Pulses: none in live B039 (signals only the three B038 pulses). Targets for objects named on screen (peak = onset −20 ms): map 274.15, vessel 275.71, speed 276.97 (speed only if a speed label/axis is still on screen — axis prims[61] fades out 273.767–274.267).
5. Music: no join inside B039; live score = outro edit bars 69–74 at 261.2307, bar 74 downbeat 278.88 ≈ film end 278.907. Duck is clip-span based (preroll 0.12) → begins 273.35, 0.56 s before audible voice. Cut music in gaps −49…−59 dB RMS vs voice peaks −12…−16 dB.

STATS new_items=14 sourced_items=14 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

CLAIMS:
1. Cut B039 voice 260.31–263.86 by 10 ms level scan — src: jobs/AUD-B039/cut.raw (review-cut-2e35928.mp4 257–268 s), scan method above.
2. Live B039 voice 273.91–277.41 film; clip 273.467133–277.707466 — src: b036-040.json@d36ccde9 audio_runs.audio-8[voice-b039]; B039_ravi.wav scan (lead silence 0.44 s).
3. Live pace 5.42 syll/s (18 syll / 3.32 s, pause 274.91–275.09 removed); cut 5.36 (18 / 3.36 s, pause 261.42–261.61 removed) — src: jobs/AUD-B039 level scan + words_*.json.
4. No B039 pulse in live: signals = pulse-speed-b038, pulse-axis-b038, pulse-directions-b038; cues 265.7419/267.7019/269.6019 — src: b036-040.json@d36ccde9 signals, cues.
5. Live music in B039 = edit bars 69–74 at 261.2307, bar_s 3.529739, no join in 273.217–278.907; duck depth −6 dB preroll 0.12 — src: section-zero-b001-035.final.json music.edits[2], music.grid, music.duck (jobs/RV-B039/wt).
