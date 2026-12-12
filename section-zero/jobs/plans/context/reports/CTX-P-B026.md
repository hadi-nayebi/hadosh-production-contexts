# CTX-P-B026 — OUR frames vs cut (row 1531), 21:16–21:24 EST
Render: warm review.py 159.612–168.212 fps2 scale0.5 timed out 240 s in single render queue, no output; ours state derived from fragment node tracks (b021-025 + b026-030, pipeline/wt live copy), cut sheet jobs/CTX-P-B026/cut_sheet.jpg 164.0–172.5 fps2 (local, binary not enqueued).
Added to context/B026.md FIRST: ## OUR FRAMES (P) 7 rows, 1 SOURCES line, neighbours line amended, 1 PROPOSED (ARC-3), 2 OPEN gaps, 1 PASSES line.
Finding: ours staging differs from cut — size-line+ring redraw (ours only) → column 162.2 → row 163.9 → fade; cut column/row are carryover solid at 164.0, fade as arrows grow 167.5–169.75 in B026 pause; ours arrows start 166.733 live (B027). Speech anchor delta cut−ours +4.98 s (161.120 vs 166.1).

STATS new_items=9 sourced_items=9 events_added=7 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
(playbook_defect = P render queue has no timeout/fallback; 240 s lost. gaps_closed 0: rendered sheet still owed, frames gap stays open.)

CLAIMS:
1. Ours beat 160.112–167.212, speech onset 161.120 — src: b026-030.json:beats[id=B026] + audio_runs.voice-026.
2. Size-line draw 159.33–161.33, ring 159.63–162.87, no cut counterpart 164.0–167.0 — src: b021-025.json:nodes[id=size-line,runabout-size-ring].tracks vs cut_sheet.jpg row1.
3. Column draw 162.22–163.70 fade to 166.07; row draw 163.90–165.03 fade to 166.33 — src: b021-025.json:nodes[id=size-column-solid-up,recent-row-solid].tracks.
4. Cut column/row solid at 164.0, arrows complete by 169.75 — src: cut_sheet.jpg rows 1–2 (164.0 + 0.5 s/tile).
5. Ours arrows group starts 166.733, kayak-set 170.9 — src: b026-030.json:nodes[id=arrows,kayak-set].time.
