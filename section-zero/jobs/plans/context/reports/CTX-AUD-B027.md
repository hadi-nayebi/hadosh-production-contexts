# CTX-AUD-B027 — B027 audio+pulse (OBSERVE)
Start 21:25 end 21:29 EST. Cut level scan (10 ms RMS, -35 dB, -40 cross-check, pause >=0.2 s): B027 speech 172.12-174.03 (1.91 s), sentence 1 only vs final_script 3 sentences; 12 syl = 6.3 syl/s (above 4.8-5.4); gaps 0.48 s before / 0.44 s after (below 0.6 floor); no internal pause >=0.2 s; no PULSE_ONSETS B027 row; arrows pre-drawn ~169.75.
Rows pasted FIRST into context/B027.md ## AUDIO (12 rows) + SOURCES READ + 1 PROPOSED ARC-3 + 1 OPEN gap + PASSES line.
STATS new_items=14 sourced_items=14 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Cut speech 172.12-174.03 at -35 dB, 172.12-174.06 at -40 dB — src: review-cut-2e35928.mp4 audio scan 165-190 s (10 ms RMS)
2. final_script B027 kind=changed, 3 sentences, 48 syl, est start 172.31; cut span holds sentence 1 only, next speech 174.47 — src: .sz_jobs_base/jobs/P062-full-video/final_script.json:263 + cut scan
3. 12 syl / 1.91 s = 6.3 syl/s vs band 4.8-5.4 — src: knowledge/PACING.md:16
4. Gaps 0.48 s (171.64->172.12) and 0.44 s (174.03->174.47), below 0.6-1.2 s — src: cut scan + knowledge/PACING.md:8
5. No B027 pulse row; arrows complete ~169.75 before speech — src: observe/PULSE_ONSETS_B021-035.md table (B025->B028) + context/B026.md c-verdict
