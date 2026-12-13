# CTX-P-B004 — OUR frames every 0.5 s vs cut (row 1509), 2026-12-13 05:05-05:11 EST
Render: 1-frame probe first (B002 row 1507 warm server timed out 90 s, B003 row 1508 probe crashed): pipeline/wt/system/capture/review.py pipeline/wt/system/scenes/section-zero-b001-035.final.json --time 15.0 15.5 --fps 2 --scale 0.5 --no-overlay --no-audio -o plans/jobs/CTX-P-B004/ours/probe.mp4 — timed out 90 s, exit 124, no file; not retried per CTX.md P rule, render-blocked filed in B004 GAPS.
Fallback per P rule: cut frames every 0.5 s (14.0-16.5, 6 frames) from review-cut-2e35928.mp4 under plans/jobs/CTX-P-B004/cut/ + cut_sheet.jpg (viewed); EVENTS rows filed from cut grid + JSON/desc_v4/TIMELINE timing, live t explicitly not fresh-frame-verified.
Added to context/B004.md: 4 EVENTS table rows + probe/neighbours notes + 1 OPEN render-blocked GAPS line, all maturity raw. Neighbours B003 (held tableau, no card to 14.7) / B005 (fork-motion 16.1) read, consistent.
Evidence: grep -c 'pass: CTX-P-B004' plans/context/B004.md = 8 (>=3, 4 EVENTS table rows); GAPS opened = 1 with src.

STATS new_items=8 sourced_items=8 events_added=4 gaps_closed=0 gaps_opened=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook_defect = warm-server probe timed out 90 s after B002 timeout + B003 crash; render-blocked route used.)

CLAIMS:
1. Cut 14.0-14.5: held WORDS/book/count/LLM tableau, no card/pencil — src: plans/jobs/CTX-P-B004/cut/c_14.0.png, c_14.5.png.
2. Cut 15.0: card + pencil across it, blank; 15.5 squiggle drawn, pencil tip at right end — src: plans/jobs/CTX-P-B004/cut/c_15.0.png, c_15.5.png; plans/context/units/unit-01/desc_v4.json panel 6.
3. Cut 16.0-16.5: squiggle held, pencil right off card, framing slightly tighter — src: plans/jobs/CTX-P-B004/cut/c_16.0.png, c_16.5.png.
4. Probe timed out 90 s exit 124, no probe.mp4, not retried — src: render command 2026-12-13 05:06 EST; plans/jobs/CTX-P-B004/ours/ empty.
5. Neighbours consistent B003->B004 hold/no card, B004->B005 fork 16.1 — src: plans/context/B003.md EVENTS (CTX-P-B003); plans/context/B005.md PICTURE.
