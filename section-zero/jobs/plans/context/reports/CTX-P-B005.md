# CTX-P-B005 — OUR frames every 0.5 s vs cut (row 1510), 2026-12-13 05:17-05:23 EST
Render: 1-frame probe first (B002/B004 warm server timed out 90 s, B003 probe crashed): pipeline/wt/system/capture/review.py pipeline/wt/system/scenes/section-zero-b001-035.final.json --time 17.0 17.5 --fps 2 --scale 0.5 --no-overlay --no-audio -o plans/jobs/CTX-P-B005/ours/probe.mp4 — timed out 90 s, exit 124, no file; not retried per CTX.md P rule, render-blocked filed in B005 GAPS.
Fallback per P rule: cut frames every 0.5 s (16.5-20.0, 8 frames) from review-cut-2e35928.mp4 under plans/jobs/CTX-P-B005/cut/ + cut_sheet.jpg (viewed); EVENTS rows filed from cut grid + JSON/desc timing, live t explicitly not fresh-frame-verified.
Added to context/B005.md: 4 EVENTS table rows + probe/neighbours notes + 1 OPEN render-blocked GAPS line, all maturity raw. Neighbours B004 (squiggle held into fork 16.1) / B006 (fork held legible, LLM fade inside B006) read, consistent.
Evidence: grep -c 'pass: CTX-P-B005' plans/context/B005.md = 8 (>=3, 4 EVENTS table rows); GAPS opened = 1 with src.

STATS new_items=8 sourced_items=8 events_added=4 gaps_closed=0 gaps_opened=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook_defect = warm-server probe timed out 90 s after B002/B004 timeouts + B003 crash; render-blocked route used.)

CLAIMS:
1. Cut 16.5: held WORDS/book/1,2,3/LLM tableau, squiggle arc on card, no fork branches — src: plans/jobs/CTX-P-B005/cut/c_16.5.png.
2. Cut 17.0-18.0: junction ring travels right along arc to its right end — src: plans/jobs/CTX-P-B005/cut/c_17.0.png, c_17.5.png, c_18.0.png; plans/context/units/unit-01/desc_v4.json panel 7.
3. Cut 18.5-19.0 ring held, no branches; 19.5 dashed fork faint, 20.0 clear — src: plans/jobs/CTX-P-B005/cut/c_18.5.png, c_19.0.png, c_19.5.png, c_20.0.png.
4. Probe timed out 90 s exit 124, no probe.mp4, not retried — src: render command 2026-12-13 05:19-05:20 EST; plans/jobs/CTX-P-B005/ours/ empty.
5. Neighbours consistent B004->B005 fork 16.1, B005->B006 fork held/LLM fade in B006 — src: plans/context/B004.md EVENTS (CTX-P-B004); plans/context/B006.md NEIGHBOURS B005->B006.
