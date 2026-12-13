# CTX-P-B003 — OUR frames every 0.5 s vs cut (row 1508), 2026-12-13 04:58-05:02 EST
Render: 1-frame probe first (B002 row 1507 warm server timed out 90 s): pipeline/wt/system/capture/review.py pipeline/wt/system/scenes/section-zero-b001-035.final.json --time 10.4 10.9 --fps 2 --scale 0.5 --no-overlay --no-audio -o plans/jobs/CTX-P-B003/ours/probe.mp4 — crashed ~8 s, RuntimeError Page.evaluate: Target crashed, no file; not retried per CTX.md P rule, render-blocked filed in B003 GAPS.
Fallback per P rule: cut frames every 0.5 s (9.5-14.0, 10 frames) from review-cut-2e35928.mp4 under plans/jobs/CTX-P-B003/cut/ + cut_sheet.jpg (viewed); EVENTS rows filed from cut grid + JSON/desc_v4/TIMELINE timing, live t explicitly not fresh-frame-verified.
Added to context/B003.md: 5 EVENTS table rows + probe/neighbours notes + 1 OPEN render-blocked GAPS line, all maturity raw. Neighbours B002 (ENGLISH held to 9.367) / B004 (held tableau, no card to 14.7) read, consistent.
Evidence: grep -c 'pass: CTX-P-B003' plans/context/B003.md = 9 (>=3, 5 EVENTS table rows); GAPS opened = 1 with src.

STATS new_items=9 sourced_items=9 events_added=5 gaps_closed=0 gaps_opened=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook_defect = warm-server probe crashed Target crashed after B002 90 s timeout; render-blocked route used.)

CLAIMS:
1. Cut 9.5: WORDS+ENGLISH at rest, no count/arrow — src: plans/jobs/CTX-P-B003/cut/c_9.5.png.
2. Cut 10.0: ENGLISH gone, arrow partial, count small in flight; 10.5-11.0 count landed, arrow full — src: plans/jobs/CTX-P-B003/cut/c_10.0.png, c_10.5.png, c_11.0.png.
3. Cut 11.5 arrow fading, 12.0-14.0 held tableau, no flash visible at 12.5 sample vs JSON flash2 12.15-12.63 — src: plans/jobs/CTX-P-B003/cut/c_11.5.png..c_14.0.png; plans/context/units/unit-01/groundtruth/TIMELINE.md:70-76.
4. Probe crashed ~8 s Target crashed, no probe.mp4, not retried — src: render command 2026-12-13 05:00 EST; plans/jobs/CTX-P-B003/ours/ empty.
5. Neighbours consistent B002->B003 ENGLISH exit, B003->B004 hold/no card — src: plans/context/B002.md asset.english-shadow; plans/context/B004.md EVENTS.
