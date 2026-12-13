# CTX-P-B002 — OUR frames every 0.5 s vs cut (row 1507), 2026-12-13 04:46-04:55 EST
Render: warm review server, pipeline/wt/system/scenes/section-zero-b001-035.final.json --time 5.0 9.5 --fps 2 --scale 0.5 --no-overlay --no-audio, timed out at 90 s (exit 124, no ours.mp4); not retried per P rule, render-blocked filed in B002 GAPS.
Fallback per P rule: cut frames every 0.5 s (5.5-9.0, 8 frames) from review-cut-2e35928.mp4 under plans/jobs/CTX-P-B002/cut/ + cut_sheet.jpg; EVENTS rows filed from cut grid + JSON/desc_v4 timing, live t explicitly not fresh-frame-verified.
Added to context/B002.md: 4 EVENTS table rows + note + 1 OPEN render-blocked GAPS line, all maturity raw. Neighbours B001 (hold into 5.267) / B003 (start 9.367) read and consistent.
Evidence: grep -c 'pass: CTX-P-B002' plans/context/B002.md = 6 (>=3); GAPS opened = 1 with src.

STATS new_items=6 sourced_items=6 events_added=4 gaps_closed=0 gaps_opened=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook_defect = P render exceeded 90 s on warm server for a 4.5 s / 9-frame clip; render-blocked route used.)

CLAIMS:
1. Cut 5.5: NUMBERS still centre, WORDS left, book open, LLM CRT, no ENGLISH — src: plans/jobs/CTX-P-B002/cut/c_5.5.png.
2. Cut 6.0-6.5: NUMBERS gone by 6.0, page raised mid-turn, ENGLISH not visible at 6.5 — src: plans/jobs/CTX-P-B002/cut/c_6.0.png, c_6.5.png.
3. Cut 7.0: ENGLISH flat right of WORDS, book settled; JSON/desc land 7.00 inside spoken "English" 6.88-7.16 — src: plans/jobs/CTX-P-B002/cut/c_7.0.png; plans/context/units/unit-01/desc_v4.json panel 3; plans/context/units/unit-01/groundtruth/captions.json B002.
4. Cut 7.5-9.0: static hold, framing tightens slightly by 9.0, no new element before B003 9.367 — src: plans/jobs/CTX-P-B002/cut/c_7.5.png..c_9.0.png; plans/context/B003.md STABLE.
5. Ours render timed out 90 s exit 124, no ours.mp4, not retried — src: render command 2026-12-13 04:50 EST; plans/jobs/CTX-P-B002/ (cut_sheet.jpg only).
