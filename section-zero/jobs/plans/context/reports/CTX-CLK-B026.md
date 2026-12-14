# CTX-CLK-B026 row 1899 — producer report
Rows pasted into plans/context/B026.md ## CLOCK (4 rows) + 1 GAPS line closed.
Cut voice own 10 ms RMS scan: -35 dB 158.98-165.09, -40 dB onset 158.98 offset 165.17; film beat 160.112-167.212, voice-026 160.825-167.790 onset 161.120; film vs final_clock #26 +2.145 s at both ends, matching B025.
STATS new_items=4 sourced_items=4 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=yes
CLAIMS:
1. Cut onset/offset -35 dB 158.98/165.09, -40 dB 158.98/165.17 — src: review-cut-2e35928.mp4 155-170 s 10 ms RMS scan this pass + plans/context/CLOCK.md:31
2. Film beat 160.112-167.212, voice-026 160.825-167.790 — src: plans/jobs/SPLIT-P051/wt/system/scenes/section-zero/b026-030.json beats[id=B026] + audio_runs voice-026
3. Film-final_clock +2.145 both ends, neighbours B025 end/B027 start contiguous — src: plans/context/CLOCK.md:31 + context/B025.md ## CLOCK + context/B027.md ## CLOCK
