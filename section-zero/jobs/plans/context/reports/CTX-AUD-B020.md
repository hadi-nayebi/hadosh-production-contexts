# CTX-AUD-B020 B020 AUD observe 21:24-21:28 EST
10 ms RMS scan review-cut-2e35928.mp4 103-129 s, fixed -35 dBFS cross -40, pause >=0.20 s; voice-20.wav + score-20.wav same scan; PACING.md loaded.
Voice 112.78-119.38 (112.78-115.00 / 115.76-119.38), internal pause 0.76 s, lead gap 0.94 s in target, tail gap 2.46 s over unit-boundary band (untagged).
33 syllables, pace 5.7 syl/s speech-only (above 4.8-5.4), density 71%, 153 wpm; cut voice = voice-20.wav at +112.60 unretimed; final_script/P-pass clock +3.46 s vs measured voice flagged OPEN.
Rows pasted into context/B020.md AUDIO/GAPS/PROPOSED/PASSES first.
STATS new_items=14 sourced_items=13 events_added=3 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Voice span cut 112.78-119.38, B019 ends 111.84, B021 starts 121.84 — src: review-cut-2e35928.mp4 10ms scan -35/-40 dBFS
2. Internal pause 0.76 s, lead gap 0.94 s, tail gap 2.46 s vs PACING bands — src: same scan; knowledge/PACING.md:8,10-11
3. 33 syllables, 5.7 syl/s speech-only, density 71% — src: .sz_jobs_base/jobs/P062-full-video/final_script.json:193-199; scan spans; knowledge/PACING.md:14,16
4. voice-20.wav speech 0.18-2.41/3.16-6.78 matches cut at +112.60 = unretimed — src: assets-intake/oned/assets/closing-question/voice-20.wav scan
5. final_script start 116.24 is +3.46 s vs measured 112.78; timeline beat-20 112.23-120.47 agrees with scan — src: final_script.json:199; assets-intake/oned/timeline.json:602-607
