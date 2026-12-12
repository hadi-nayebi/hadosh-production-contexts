# CTX-CLK-B021 — clock B021 (row 1894)
Start 21:45 end 21:47 EST. Rows pasted into context/B021.md ## CLOCK first, PROPOSED idea + 2 GAPS closed + PASSES line. json_writes=0.
Cut window 121.433-129.367 (final_clock "21"), speech 121.84-128.77 lead 0.41 tail 0.60 (AUD scan), spec -0.533, final_script 125.21 = +3.777 NOT cut, ours 123.578-131.512 = cut+2.145 exact both ends, Ravi onset 123.980 = cut onset+2.140, B021-025 2.133 is node-local (12 ms correction), twodrev 120.467-128.633 mapped +0.966/+0.734 speech-anchor, Noema +0.6333 rejected at B021. ARC-3.
STATS new_items=11 sourced_items=11 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut window 121.433-129.367 contiguous B020/B022 — src: assets-intake/review/final_clock.json keys "20"/"21"/"22"
2. Speech 121.84-128.77, lead 0.41 tail 0.60 — src: context/B021.md ## AUDIO (CTX-AUD-B021) + final_clock.json key "21"
3. Spec 120.900-128.840, -0.533 vs final_clock — src: assets-intake/review/spec.json beats["21"]
4. final_script start 125.21 dur 8.80 = +3.777 vs cut, not cut time — src: .sz_jobs_base/jobs/P062-full-video/final_script.json id B021 + final_clock.json key "21"
5. Ours beat 123.578-131.512, voice-021 123.775-131.365, Ravi 123.9801-130.913, ours-cut +2.145 — src: plans/jobs/SPLIT-P051/wt/system/scenes/section-zero/b021-025.json beats[id=B021] + audio_runs["audio-5"][id=voice-021]
