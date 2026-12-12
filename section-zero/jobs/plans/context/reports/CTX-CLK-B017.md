# CTX-CLK-B017 — clock row B017 sourced (2026-12-11 21:40-21:42 EST)
Rows pasted FIRST into context/B017.md ## CLOCK (8 rows + 1 PROPOSED ARC-2) + PASSES line.
Clock: cut 89.633-96.733 (7.100 s), speech 89.84-95.42 (own -35 dB re-scan agrees), B018 onset 96.98. Ours beat 91.778-98.878 = cut +2.145 s constant (speech +2.15), no in-beat drift; tag mapping explains P-pass +2-2.5 s. final_script start 93.27 = final_clock +3.637 (B016/B018 same) — era offset, not cut time. Spec 89.100-96.200 = -0.533 vs final_clock. Noema +0.6333 matches none of these at B017 — rejected here. CLOCK.md is B036-B050 only; beat-file row is the B017 clock.
STATS new_items=9 sourced_items=9 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut window 89.633-96.733 — src: assets-intake/review/final_clock.json key "17"
2. Cut speech 89.84-92.37 / 93.01-95.42, B018 96.98 — src: review-cut-2e35928.mp4 10 ms RMS -35 dB scan 88-98 s this pass; context/B017.md ## AUDIO
3. Ours 91.778-98.878, voice-17 91.812-97.932, offset +2.145 — src: plans/jobs/SPLIT-P051/wt/system/scenes/section-zero/b016-020.json beats[id=B017] + audio_runs[id=voice-17]
4. final_script B017 start 93.27 dur 7.1 = final_clock +3.637 (B016/B018 same) — src: .sz_jobs_base/jobs/P062-full-video/final_script.json id B016/B017/B018; final_clock.json keys "16"/"17"/"18"
5. Spec 89.100-96.200, -0.533 vs final_clock; CLOCK.md B036-B050 only — src: assets-intake/review/spec.json beats["17"]; context/CLOCK.md:1
