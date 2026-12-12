# CTX-P-B020 — OUR FRAMES (P) B020, row 1525 — start 21:16, end 21:27 EST
- Cut frames 116.24-124.74 every 0.5 s (jobs/CTX-P-B020/c/, sheet_cut.jpg): static tray canoe/yacht/galleon + c.1600 + rail; chip [8] ~121.74 → [8, -5] by 124.24, inside B020 before B021 narration.
- Live window 114.612-123.578 (b016-020.json beats[id=B020]); cut 116.24 dur 8.97 (final_script.json:193) → film-cut -1.628 s, durations match.
- Ours render attempted twice via warm review.py (240 s + 180 s timeouts, shared queue saturated by concurrent P workers): NO ours frames, p/ empty — gap recorded in B020.md, re-run owed. JSON picture rows pasted instead (on_screen_text omits chip).
- Rows pasted FIRST into context/B020.md: CLOCK 3, SOURCES 1, EVENTS 4, OUR FRAMES 3, NEIGHBOURS 2, PROPOSED 1 (ARC-2), GAPS 1, PASSES 1.

STATS new_items=16 sourced_items=15 events_added=4 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no

CLAIMS:
1. Live B020 114.612-123.578 "The next question" — src: pipeline/wt/system/scenes/section-zero/b016-020.json beats[id=B020]
2. Cut start 116.24 dur 8.97 src=cut — src: hq/noema/brief/final_script.json:193 id B020
3. Cut tray static, no camera move 116.24-121.24 — src: jobs/CTX-P-B020/c/01.jpg-11.jpg, sheet_cut.jpg
4. Chip [8] first shown ~121.74, [8, -5] by 124.24 — src: jobs/CTX-P-B020/c/12.jpg, c/17.jpg
5. Ours render produced no mp4 (2 timeouts) — src: jobs/CTX-P-B020/ listing (c/ + sheet_cut.jpg only)
playbook defect: P family assumes warm server renders in ~1-2 min; with ~dozens of concurrent P workers the single queue times out at 240 s — dispatcher should cap concurrent P renders.
