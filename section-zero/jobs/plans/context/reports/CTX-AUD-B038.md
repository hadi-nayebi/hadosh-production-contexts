# CTX-AUD-B038 — B038 audio: voice, words, pauses, pace, pulses, gaps, music

Job: CTX-AUD-B038, row 1543 (attempt 3, dispatcher C). Start 19:11, end 19:17 EST. OBSERVE only, json_writes=0. Rows pasted into context/B038.md ## AUDIO (before ## PASSES) + PASSES line.

## Method
- Cut: review-cut-2e35928.mp4, audio 247–263 s → 16 kHz mono. Live: voice asset assets/audio/voice/placeholder-ravi/B038_ravi.wav (md5 e7094b67…, identical in every local worktree) placed at film 264.455175 by b036-040.json blob d36ccde9 (local copy jobs/FIX-6R/wt) audio_runs.audio-8[voice-b038]; file 8.562 s = run length, so live film = file t + 264.455175. No live mix render used (voice-only for timing; music from root JSON).
- Starts/ends/pauses: 10 ms RMS scan, threshold peak −35 dB, pause = ≥120 ms below threshold. Words: faster-whisper base.en on numpy arrays → jobs/AUD-B038/words.json. Stressed onsets: steepest 30 ms rise near ASR start. Syllables word by word.

## Findings
1. Voice span: cut 250.81–259.12, live 264.53–272.96. CLOCK.md cut start 250.64 is 0.17 s early; cut ASR 0.51 s early (music bed), live ASR 0.07 s early.
2. Pace 34 syllables: cut 7.43 s speech → 4.58 syll/s; live 7.78 s → 4.37 (4.55 if the 0.29 s rise→Its dip counts). Both below 4.8–5.4.
3. Pauses: cut 0.42 (rise→Its) + 0.46 (put→Speed); live none counted at rise→Its, 0.50 at put→Speed, 0.15 inside "is perpendicular".
4. Gaps: before cut 0.86 ✓ / live 0.59 ⚠; after cut 1.19 / live 0.94 ✓.
5. Pulses: all 3 live pulses are 2.08–2.14 s before their words (≈ space clock 2.1333): speed 265.7419 vs "Speed" 267.82; axis 267.7019 vs "axis" 269.84–269.96; directions 269.6019 vs 271.68 (and target houseboat, not tray axes). Speedboat mention (264.88) has no pulse; "mark" object not in live.
6. Music: live score edit bars 69–74 at film 261.2307 (outro) under B038, downbeats 264.760/268.290/271.820, no join inside the beat; cut bed −54…−58 dBFS in pauses vs −7.8 peak (approved gap).

STATS new_items=13 sourced_items=13 events_added=6 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

CLAIMS:
1. Live B038 speech spans film 264.53–272.96 and cut 250.81–259.12 — src: 10 ms RMS scan of B038_ravi.wav (offset 264.455175, b036-040.json audio_runs.audio-8[voice-b038]) and review-cut-2e35928.mp4 247–263 s.
2. Live pace 4.37 syll/s (34 / 7.78 s), cut 4.58 (34 / 7.43 s), both below 4.8–5.4 — src: jobs/AUD-B038/words.json + scan pauses (live 267.14–267.64, 270.52–270.67; cut 252.25–252.67, 253.80–254.26).
3. Live "Speed" is at 267.82–267.88 while cue say-speed-b038 = 265.7419 — src: b036-040.json cues{say-speed-b038}, jobs/AUD-B038/words.json live "Speed" 267.88.
4. Live "axis" 269.84 (asr) vs cue say-axis-b038 267.7019; "directions" 271.74 (asr) vs say-directions-b038 269.6019 — src: same.
5. Root score edit {bars [69,74], at 261.2307} covers B038 (bar_s 3.529739), no edit inside 264.205–273.217 — src: section-zero-b001-035.final.json music.edits (local copy jobs/FIX-6R/wt/system/scenes).
completeness 19:19: B038 72.7% (was 63.6%), audio met, plan_ready no — needed_missing frames; ceremony assets, handoff
