# CTX-CLK-B044 — CLK pass, B044 (ARC-4), row 2349 — start 18:44 end 18:46
- Pasted 9 rows into context/B044.md ## CLOCK (above ## STABLE): ASR voice, audio-level voice (10 ms RMS + silencedetect), ASR-vs-audio verdict, final_clock/spec window, gaps before/after, NOT-LIVE, placeholder film times (F5 wt + BA-B044 keys), planned−cut deltas, OPEN pace.
- Dispatcher check: ASR+0.10 onset 280.74 is 0.22 s EARLY vs audio onset 280.96; end agrees (284.02 ASR vs 283.94 audio). Cut voice = 280.96→283.94. CLOCK.md:14 needs 280.96 (not edited).
- final_clock "44" 280.933→285.167 matches audio (−0.03 start; end = B045 onset 285.18). B045 ASR onset also 0.24 early.
- Placeholder film: beat 295.187→299.037, voice "But" 295.487 → delta +14.53; BA keys beat start 295.137 vs F5 295.187 = OPEN 0.05 s.
STATS new_items=9 sourced_items=9 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
playbook defect: CLOCK.md +0.10 ASR rule under-corrects onsets (B042, B044, B045 0.22–0.3 s early) — CLK should use audio level for onsets.
CLAIMS:
1. ASR "but" 280.64, "up?" end 283.92 — src: plans/jobs/CLK-ALL/words.json; context/CLOCK.md:14
2. Audio onset 280.96 (−53→−38 dB), end 283.94 (−32→−40 dB), pause 282.79→283.19 — src: ffmpeg -ss 279 -t 7 review-cut-2e35928.mp4, 16 kHz RMS 10 ms; silencedetect −30 dB
3. final_clock "44" = 280.933→285.167; spec beats.44 start 4:37.567 — src: assets-intake/review/final_clock.json, spec.json
4. Placeholder beat B044 295.187→299.037, TEMP true — src: plans/jobs/F5/wt/system/scenes/section-zero/b041-045.json beats[3]
5. Placeholder voice 295.387→298.788, "But" 295.487, "Where" 298.047 — src: plans/jobs/BA-B044/keys.json voice, words_film
