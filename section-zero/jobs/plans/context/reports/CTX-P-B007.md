# CTX-P-B007 — OUR frames every 0.5 s vs cut (row 1512), 2026-12-13 05:32-05:36 EST
Render: 1-frame probe first (B002-B006 render-blocked): pipeline/wt/system/capture/review.py pipeline/wt/system/scenes/section-zero-b001-035.final.json --time 24.0 24.5 --fps 2 --scale 0.5 --no-overlay --no-audio -o plans/jobs/CTX-P-B007/ours/probe.mp4 — crashed exit 1 05:33 EST, no warm server running, cold fallback ModuleNotFoundError: No module named 'playwright', no file; not retried per CTX.md P rule, render-blocked filed in B007 GAPS.
Fallback per P rule: cut frames every 0.5 s (24.0-31.5, 16 frames) from review-cut-2e35928.mp4 under plans/jobs/CTX-P-B007/cut/ + cut_sheet.jpg (viewed); EVENTS rows filed from cut grid + JSON/desc timing, live t explicitly not fresh-frame-verified.
Added to context/B007.md: 4 EVENTS table rows (168-171) + probe/neighbours notes + 1 OPEN render-blocked GAPS line (176). Neighbours B006 (CRT fork held 24.0) / B008 (inherits Google/sign/lamp to clear) read, consistent.
Evidence: grep -c 'pass: CTX-P-B007' plans/context/B007.md = 8 (>=3, 4 EVENTS table rows); GAPS opened = 1 with src.

STATS new_items=8 sourced_items=8 events_added=4 gaps_closed=0 gaps_opened=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook_defect = warm-server probe crashed exit 1 after B002-B006 render-blocked; render-blocked route used.)

CLAIMS:
1. Cut 24.0-28.5: held tableau (book, WORDS, 1,2,3..., paper fork card, CRT fork), no sign/lit lamp/entrances — src: plans/jobs/CTX-P-B007/cut/c_24.0.png, c_26.0.png, c_28.5.png; plans/context/units/unit-01/desc_v4.json panel 9.
2. Cut 29.0-29.5: TRANSFORMER sign on back bench + lit bulb beside CRT — src: plans/jobs/CTX-P-B007/cut/c_29.0.png, c_29.5.png; desc_v4.json panel 10 (live LANGUAGE MODELS sign 28.77-29.26).
3. Cut 30.0 CRT fork still, no Google; 30.5-31.5 Google on CRT, sign/lamp held — src: plans/jobs/CTX-P-B007/cut/c_30.0.png, c_30.5.png, c_31.5.png; desc_v4.json panel 11.
4. Probe crashed exit 1, no probe.mp4, not retried — src: render command 2026-12-13 05:33 EST; plans/jobs/CTX-P-B007/ours/ empty.
5. Neighbours consistent B006->B007 CRT fork held, B007->B008 Google/sign/lamp inherited to clear — src: plans/context/B006.md EVENTS (CTX-P-B006); plans/context/B008.md UNIT 1 STORYBOARD P12.
