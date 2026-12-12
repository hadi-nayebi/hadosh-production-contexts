# CTX-CLK-B020 — clock B020 (row 1893)
Start 21:45 end 21:45 EST. Rows pasted into context/B020.md ## CLOCK first, NEIGHBOURS B020>B021 amended in place, PROPOSED + GAPS closure + PASSES line. json_writes=0.
Cut window 112.467-121.433 (final_clock "20"), speech 112.78-119.38 (AUD scan), spec -0.517, final_script 116.24 = +3.773 NOT cut (P events re-time -3.773, chip [8,-5] true cut ~119.97-120.47 in B020 tail), ours 114.612-123.578 = cut+2.145 exact both ends, Ravi onset = cut onset+2.145, Noema +0.6333 rejected at B020. ARC-2.
STATS new_items=10 sourced_items=10 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut window 112.467-121.433 — src: assets-intake/review/final_clock.json key "20"
2. Speech 112.78-119.38, lead 0.31 tail 2.05 — src: context/B020.md ## AUDIO cut voice span (CTX-AUD-B020) + final_clock.json key "20"
3. Spec 111.950-120.900, -0.517 vs final_clock — src: assets-intake/review/spec.json beats["20"]
4. final_script start 116.24 dur 8.97 = +3.773 vs cut, not cut time — src: .sz_jobs_base/jobs/P062-full-video/final_script.json id B020 + final_clock.json key "20"
5. Ours beat 114.612-123.578, voice-20 114.745-121.825, Ravi 114.9249-121.5319, ours-cut +2.145 — src: plans/jobs/SPLIT-P051/wt/system/scenes/section-zero/b016-020.json beats[id=B020] + audio_runs[id=voice-20]
