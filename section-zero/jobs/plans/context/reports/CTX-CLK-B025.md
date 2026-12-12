# CTX-CLK-B025 — B025 on one clock
Start 21:52, end 21:55 EST. Rows pasted into context/B025.md ## CLOCK FIRST (10 rows + SOURCES READ + 1 PROPOSED ARC-3 + gap closed + PASSES).
Cut window 150.500–157.967, speech 150.89–158.08 (tail 0.11 s past window into B026, no overlap); spec 149.960–157.440 (−0.540); final_script 156.71 est>cut = +6.210 vs window, non-constant across B024 (+5.110)/B026 (+7.243), never cut time.
Ours beat 152.645–160.112 = cut+2.145 on BOTH ends, verified from fragment (not assumed from B017–B021); B024 join also +2.145, B026 ours contiguous 160.112. Ravi onset on grid (+2.146), tail crosses boundary like cut. Yacht pulse scene 158.380 = cut 156.235. +0.6333 rejected; 2.133 is node-local only.
STATS new_items=12 sourced_items=12 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut window 150.500–157.967 contiguous B024/B026 — src: assets-intake/review/final_clock.json keys "24"/"25"/"26"
2. Cut speech 150.89–158.08, tail +0.11 past window — src: context/B025.md ## AUDIO (CTX-AUD-B025 scan) + final_clock.json key "26"
3. Spec 149.960–157.440, −0.540 vs final_clock — src: assets-intake/review/spec.json beats["25"]
4. final_script 156.71 dur 8.5 est>cut = window+6.210, non-constant B024–B026 — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json id B024/B025/B026
5. Ours 152.645–160.112 = cut+2.145 both ends, Ravi 153.0358–160.2423 — src: plans/jobs/SPLIT-P051/wt/system/scenes/section-zero/b021-025.json beats[id=B025] + audio_runs["audio-5"][id=voice-025]
