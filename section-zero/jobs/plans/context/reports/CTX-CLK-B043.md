# CTX-CLK-B043 — CLK pass, B043 (ARC-4), row 2348 — start 18:42 end 18:45
- Pasted 10 rows into context/B043.md ## CLOCK (above ## STABLE): cut voice + word onsets, final_clock 43, cue-base identity, spec warning, cut pauses, NOT-LIVE, planned film (BA-B043), planned−cut deltas, OPEN pause gaps, audio-level onset/offset check.
- Level check (dispatcher C ask): onset 274.10 vs ASR 274.06 (0.04 early); offset 280.32 vs ASR 280.26 (0.06 early); B044 onset 280.96 vs ASR 280.74 (0.22 early). Corrected cut pauses 0.56 before / 0.64 after.
- final_clock 43/44 starts = ChatGPT ending-cues takes.cutter/home starts + one base 264.1867 s → final_clock is reliable here.
- Planned film (Ravi placeholder, not live): voice 288.177–294.936; delta +14.22 start / +14.56 "size" / +14.24 end; drift band B041–B043 13.87–14.56.
- OPEN: B042 planned voice end missing in job files (before-pause unmeasurable in planned film); planned after-pause 0.99 s vs cut 0.64 s.
STATS new_items=10 sourced_items=10 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
playbook defect: CLOCK.md ASR +0.10 rule leaves B044 onset 0.22 s early; CLK passes should level-check onsets (10 ms RMS, voice band).
CLAIMS:
1. Cut "this" raw 273.96, "speed," raw end 280.16 — src: plans/jobs/CLK-ALL/words.json; context/CLOCK.md:13
2. final_clock "43" = 274.0667 → 280.9333 — src: assets-intake/review/final_clock.json key "43"
3. ending-cues takes.cutter start 9.88, takes.home start 16.7467 (base 264.1867) — src: assets-intake/workshop/ending-cues.json
4. Planned beat start 287.927, voice 288.177–294.936, "size" 292.857 — src: plans/jobs/BA-B043/keys.json
5. Level onset 274.10 / offset 280.32 / B044 onset 280.96 — src: review-cut-2e35928.mp4, 300–3400 Hz band, 10 ms RMS, threshold −45 dB
