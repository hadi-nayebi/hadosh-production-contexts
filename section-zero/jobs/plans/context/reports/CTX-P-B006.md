# CTX-P-B006 — OUR frames every 0.5 s vs cut (row 1511), 2026-12-13 05:25-05:29 EST
Render: 1-frame probe first (B002-B005 render-blocked): pipeline/wt/system/capture/review.py pipeline/wt/system/scenes/section-zero-b001-035.final.json --time 21.0 21.5 --fps 2 --scale 0.5 --no-overlay --no-audio -o plans/jobs/CTX-P-B006/ours/probe.mp4 — crashed exit 1 05:27 EST, no warm server running, cold fallback ModuleNotFoundError: No module named 'playwright', no file; not retried per CTX.md P rule, render-blocked filed in B006 GAPS.
Fallback per P rule: cut frames every 0.5 s (20.0-24.0, 9 frames) from review-cut-2e35928.mp4 under plans/jobs/CTX-P-B006/cut/ + cut_sheet.jpg (viewed); EVENTS rows filed from cut grid + JSON/desc timing, live t explicitly not fresh-frame-verified.
Added to context/B006.md: 4 EVENTS table rows (159-162) + probe/neighbours notes + 1 OPEN render-blocked GAPS line (167). Neighbours B005 (dashed fork clear 20.0 held into B006) / B007 (inherits fork/route, not LLM) read, consistent.
Evidence: grep -c 'pass: CTX-P-B006' plans/context/B006.md = 8 (>=3, 4 EVENTS table rows); GAPS opened = 1 with src.

STATS new_items=8 sourced_items=8 events_added=4 gaps_closed=0 gaps_opened=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook_defect = warm-server probe crashed exit 1 after B002-B005 render-blocked; render-blocked route used.)

CLAIMS:
1. Cut 20.0-22.0: held tableau (book, WORDS, 1,2,3..., paper dashed fork, CRT LLM full), no entrances — src: plans/jobs/CTX-P-B006/cut/c_20.0.png, c_20.5.png, c_21.0.png, c_21.5.png, c_22.0.png.
2. Cut 22.5: LLM gone, CRT blank teal, fork not yet legible — src: plans/jobs/CTX-P-B006/cut/c_22.5.png; plans/context/B006.md PICTURE LLM fade 22.27-22.50.
3. Cut 23.0 CRT fork legible, 23.5 next-step dot visible, 24.0 held past beat end — src: plans/jobs/CTX-P-B006/cut/c_23.0.png, c_23.5.png, c_24.0.png; plans/context/B006.md ASSETS asset.crt-fork/asset.crt-choice.
4. Probe crashed exit 1, no probe.mp4, not retried — src: render command 2026-12-13 05:27 EST; plans/jobs/CTX-P-B006/ours/ empty.
5. Neighbours consistent B005->B006 fork held, B006->B007 fork/route not LLM — src: plans/context/B005.md EVENTS (CTX-P-B005); plans/context/B007.md NEIGHBOURS B006>B007.
