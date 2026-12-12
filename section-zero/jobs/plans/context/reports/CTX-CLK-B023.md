# CTX-CLK-B023 — clock B023 (row 1896)
Start 21:49 end 21:51 EST. Rows pasted into context/B023.md ## CLOCK first, PROPOSED idea + 2 clock GAPS closed + PASSES line. json_writes=0.
Cut window 137.100-144.600 (final_clock "23"), speech 137.33-143.78 lead 0.23 tail 0.82 (AUD scan), spec -0.540, final_script 142.21 = +5.110 NOT cut despite src "cut", ours 139.245-146.745 = cut+2.145 exact both ends (verified B022/B024 too), Ravi onset 139.470 = cut onset+2.140, AUD 2.09 word-onset offset ~55 ms off beat clock, Noema +0.6333 rejected at B023. ARC-3.
STATS new_items=11 sourced_items=11 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut window 137.100-144.600 contiguous B022/B024 — src: assets-intake/review/final_clock.json keys "22"/"23"/"24"
2. Speech 137.33-143.78, lead 0.23 tail 0.82 — src: context/B023.md ## AUDIO (CTX-AUD-B023) + final_clock.json key "23"
3. Spec 136.560-144.060, -0.540 vs final_clock — src: assets-intake/review/spec.json beats["23"]
4. final_script start 142.21 dur 7.50 = +5.110 vs cut window, not cut time — src: .sz_jobs_base/jobs/P062-full-video/final_script.json id B023 + final_clock.json key "23"
5. Ours beat 139.245-146.745, voice-023 139.180-146.475, Ravi 139.470-146.1385, ours-cut +2.145 — src: plans/jobs/SPLIT-P051/wt/system/scenes/section-zero/b021-025.json beats[id=B023] + audio_runs["audio-5"][id=voice-023]
