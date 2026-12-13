# ASSET-U04-HOUSEBOAT-HOME report (2026-12-13 13:33-14:06 EST, row 13158)

STATS new_items=21 sourced_items=21 events_added=0 gaps_closed=0 duplicates=0 json_writes=0 plan_ready=no
CLAIMS:
1. Resumed prior worker work in work/13158 (houseboat_home.py Blender procedural, spec in plans/context/units/unit-04/PROMPTS.md ASSET-U04-HOUSEBOAT-HOME section, no image-generator call); rendered all 19 frames via tools/render_slot.sh RENDER_LANE=heavy in 2-frame chunks, test frames 0,9,18 first — src: work/13158/out/houseboat_home00.png..houseboat_home18.png.
2. Asset = system/scenes/assets/unit-04/asset-u04-houseboat-home/houseboat_home00.png..houseboat_home18.png, 19 frames 420x280 RGBA, alpha extrema 0-255 every frame (transparent background), same camera-drop progression as houseboatNN/cutter — src: PIL size/mode/alpha check on work/13158/out/*.png.
3. Look matches stamped Unit 4 PDF v5 panel P13: teal hull with 3 warm lit portholes, cream cabin with 2 lit portholes and teal roof, chimney with smoke puffs, potted plant on roof, washing line with 3 cloths — src: plans/context/units/unit-04/panels_v5/p13.jpg vs work/13158/out/houseboat_home00.png, houseboat_home09.png, houseboat_home18.png (viewed).
4. Enqueued stage_writer id 1797188782533-13158, 21 files (19 PNG + houseboat_home.py + README.md), all base=null new files, spool sha != base every file — src: hidden_files/stage/STAGE_QUEUE.jsonl entry 1797188782533-13158.
5. APPLY row 11161 has no waiting_for field to flip; asset unblocks it. MATCH verdict owed by a different fresh worker per row measurable — src: plans/jobs/ctx/13158.md.
