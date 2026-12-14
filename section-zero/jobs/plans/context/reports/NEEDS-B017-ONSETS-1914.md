# NEEDS-B017-ONSETS-1914 — producer report (Learning learn2113-1213, 2026-12-13 21:20 EST)
STATS new_items=4 sourced_items=4 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=yes
CLAIMS:
1. Word onsets voice-17.wav file clock: galleon 0.340 era 2.300 size 3.940 line 4.200 (faster-whisper small.en word_timestamps, transcript exact 19/19) — src: assets-intake/oned/assets/era-question/voice-17.wav.
2. Film clock galleon 92.152 era 94.112 size 95.752 line 96.012 = run start 91.812 + onset, ±0.1s — src: b016-020.json audio_runs voice-17.
3. RMS scan agrees sentence bounds; oned cues ±0.1s not exact — src: voice-17.wav scan + timeline.json:397.
Check: grep -c NEEDS-B017-ONSETS-1914 plans/context/B017.md = 5 (run 21:20 EST).
