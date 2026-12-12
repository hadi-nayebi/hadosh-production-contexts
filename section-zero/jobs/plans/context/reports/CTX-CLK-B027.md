# CTX-CLK-B027 — B027 on one clock (2026-12-11 21:53-21:55 EST)
Cut speech 172.12-174.03 (sentence 1 only); speech-bounded window 171.64-174.47, no measured cut beat boundary, CLOCK.md has no B027 row.
spec 27 164.530-169.180 (start -7.59 vs cut onset); final_clock 27 165.067-169.700 (-7.05); final_script start 172.31 (+0.19, src est, 11.4 s planned expansion, NOT cut time); ours B027 167.212-171.046 (beat -4.91, voice-027 clip 168.246 = -3.87) + B027a to 179.545.
Neighbours verified: offsets non-constant (B026 spec -8.66/final_clock -8.13/ours speech -4.98; B028 spec -5.29/final_clock -4.77/final_script +9.24/ours +5.08, sign flip = B027a 8.499 s insert; 179.545-8.499=171.046 = -3.42 vs cut B028 onset).
Rows pasted into context/B027.md ## CLOCK (8 rows incl. 2 NEIGHBOURS CLK edges) + 1 PROPOSED ARC-3 clock-anchor-rule; clock gap narrowed to cut-boundary/CLOCK.md-row only.
STATS new_items=9 sourced_items=9 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut speech 172.12-174.03, gaps 0.48/0.44 — src: context/B027.md ## AUDIO (CTX-AUD-B027 -35/-40 dB scan)
2. spec beat 27 = 2:44.530-2:49.180, line "...each boat" — src: assets-intake/review/spec.json beats["27"]
3. final_clock "27" = 165.067-169.700 — src: assets-intake/review/final_clock.json key "27"
4. final_script B027 start 172.31 dur 11.4 src est kind changed; B028 start 183.71 — src: .sz_jobs_base/jobs/P062-full-video/final_script.json id B027/B028
5. Ours B027 167.212-171.046, B027a 171.046-179.545, voice-027 clip [168.246,171.046], voice-028 179.685 — src: b026-030.json:beats[id=B027/B027a/B028]+audio_runs (local wt plans/jobs/SPLIT-P051/wt)
