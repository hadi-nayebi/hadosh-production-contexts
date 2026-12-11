# CTX-CLK-B045 — CLK pass, B045 (ARC-4), row 2350 — start 18:44 end 18:45
- Pasted 9 rows into context/B045.md ## CLOCK (above ## STABLE): RMS voice start/end, pauses before/after/inside, RMS word onsets for the 5 gesture words, anchor check, not-live note, shell film times, cut→film delta, OPEN pacing gap.
- Cut voice by waveform 285.19–290.90 s (5.71 s). CLOCK.md:15 says 284.94–290.74 and ASR "Move" 284.84: start 0.25/0.35 s early, end 0.16/0.26 s early — same defect as B042.
- final_clock "45" 285.167 within 0.02 s of waveform → use as beat start; spec.json 281.800 is 3.39 s early.
- Not live. TEMP shell F5: beat 299.037–305.748, voice 299.237–305.548 → delta +14.05 start / +14.65 end; BA-B045 keys start 298.987 (0.05 off F5).
- OPEN: shell pause B044→B045 0.45 s vs cut 1.25 s (PACING target 0.8–1.0).
STATS new_items=9 sourced_items=9 events_added=5 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
playbook defect: CLOCK.md (CLK-ALL) start AND end times both early by 0.16–0.35 s at B045; EVENTS table in B045.md built from CLOCK.md/ending-cues is offset — re-anchor EVENTS to RMS onsets (size 286.40, history 288.56, lift 289.46, speed 290.37).
CLAIMS:
1. Cut RMS (10 ms) ≤340 from 283.94 to 285.17, 2,308 at 285.19; last energy 290.86–290.90, silent until 291.64 — src: ffmpeg -v error -ss 283 -t 10 -i polish/review-cut-2e35928.mp4 -ac 1 -ar 16000 -f s16le
2. CLOCK.md:15 B045 284.94 / 290.74, "Move" 284.84 → "changes." 290.64, final_clock 285.167 (+0.23), spec 281.800 — src: context/CLOCK.md:15
3. final_clock.json "45" = 285.1667–291.6333 — src: ~/workspace/section-zero/assets-intake/review/final_clock.json key "45"; spec.json:223–226 "4:41.800"–"4:48.267"
4. F5 shell B045 beat 299.037–305.748 TEMP true; voice-b045 [299.237258, 305.547675]; voice-b044 [295.386633, 298.787258] — src: plans/jobs/F5/wt/system/scenes/section-zero/b041-045.json beats[id=B045], audio_runs.audio-9
5. words.json [284.84,285.28,"Move"], [289.58,289.58,"lift"], [290.16,290.42,"speed"], [290.42,290.64,"changes."], next [291.66,291.68,"To"] — src: plans/jobs/CLK-ALL/words.json
