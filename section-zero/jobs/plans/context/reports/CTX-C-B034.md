# CTX-C-B034 report
Start 21:03, end 21:05 EST. Cut frames every 0.5 s (217.0-225.5), 0.1 s frame-diff, 10 ms level scan (-35 dB) on review-cut-2e35928.mp4; glaze/spatial.py:9 predicted held plan view.
Rows pasted into context/B034.md first: CLOCK (3), EVENTS (6), PICTURE cut-check (4), PROPOSED (2, ARC-3), 1 new OPEN gap (INTAKE clock conflict), SOURCES READ + PASSES lines.
Key finding: both chips already highlighted >=1.0 s before narration names them, no pulse/animation; whole-frame brightness steps at 217.8 and 223.1 are defects not to copy; measured voice 218.04-224.27 vs INTAKE 212.2+ conflict.
STATS new_items=15 sourced_items=15 events_added=6 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Voice sentences 218.04-219.71 / 220.01-221.80 / 222.61-224.27, silence before to 218.04 and after to 225.48 — src: review-cut-2e35928.mp4 10 ms RMS scan -35 dB (this pass)
2. Held plan view, no camera move in B034 — src: assets-intake/glaze/spatial.py:9 + cut frames 217.0-225.5
3. Houseboat teal + speedboat amber already highlighted at 217.0, before voice 218.04 — src: cut frames 217.0/217.5 (this pass)
4. Brightness steps at 217.8 (diff 1.26) and 223.1 (diff 2.04) — src: 0.1 s frame-diff on review-cut-2e35928.mp4 (this pass)
5. final_clock "34" 217.6-224.9 conflicts INTAKE B034 cut 212.2+ — src: assets-intake/review/final_clock.json key "34"; assets-intake/INTAKE.md:133
