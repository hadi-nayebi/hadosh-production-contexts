# NEEDS-B009-FRAMES-1914 — producer report (Learning learn2113-1213, 2026-12-13 21:20 EST)
STATS new_items=4 sourced_items=4 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=yes
CLAIMS:
1. Tray camera-props drawn over computer: keyboard-over-tray structurally impossible every frame — src: b006-010.json camera-props why + b001-005.json computer in-film-2.
2. computer-b008-b009 ends 38.2 wt, before push settle 38.733; 40-48s no keyboard node alive — src: b001-005.json time + b006-010.json tray-pass tracks.
3. Dense px/frame NOT measured (no dense frames, lane no-render); limit stated in B009.md, sampled 38.3/39.9/40.0/42.5/45.3 clear — src: groundtruth INDEX.csv unit-01/02.
Check: grep -c NEEDS-B009-FRAMES-1914 plans/context/B009.md = 5 (run 21:20 EST).
