# CTX-AUD-B023 B023 AUD observe 21:24-21:27
Cut 10 ms RMS scan, fixed -35 dBFS, cross-check -40 dBFS, pause >=0.20 s: speech 137.33-141.35 + 141.67-143.78 (6.13 s), comma pause 0.32 s, gaps 1.37 s before / 1.21 s after, 30 syl = 4.89 syl/s in band, density 80%, 188 wpm. Below-label fade lags "below" by ~0.29 s vs above-label anticipation. Rows pasted into context/B023.md ## AUDIO + SOURCES READ + 2 PROPOSED (ARC-3) before this report.
STATS new_items=17 sourced_items=17 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Speech segments 137.33-141.35 + 141.67-143.78 cut — src: review-cut-2e35928.mp4 10 ms scan -35 dBFS, -40 dBFS within 0.02 s
2. Narration 24 words / 30 syl — src: plans/.sz_jobs_base/jobs/P062-full-video/final_script.json:223 B023 object
3. Pace 4.89 syl/s speech-only, in 4.8-5.4 band — src: scan 6.13 s + final_script.json:223 + knowledge/PACING.md rule 9
4. Gaps 1.37 s before / 0.32 s comma / 1.21 s after — src: cut scan -35 dBFS + context/B024.md CLOCK 144.99
5. More-recent label fade starts ~0.29 s after "below" — src: plans/B021-025.md:26 + scratch-final/audio/word_times.json beats.B023, offset 2.09 s
