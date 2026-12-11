# CTX-CODE-B037 — report (FAST, 3-min cap)

- Job: CTX-CODE-B037, row 2054, beat B037, pass CODE (new family, HQ hq-20261211-1356)
- Start: 14:03 EST, end: 14:07 EST (TZ=America/New_York date)
- Worker brief: plans/context/WORKER_BRIEF.md; playbook: plans/playbooks/CTX.md § "v15 FAMILIES CODE + DOC"
- json_writes: 0. No scene JSON / fragment / asset / branch written.
- Authority package read: glaze/scene/scene.py, glaze/spatial.py, glaze/scene/style.py (all verified to exist under ~/workspace/section-zero/assets-intake/glaze/). Live fragment NOT re-read this pass (already verified 200 by CTX-C-B037-CTX 13:00, blob d36ccde9; STABLE reused).
- Walkthrough read: plans/context/HADI_WALKTHROUGH_20261211-1352.md steps 1–2.

## What was added
- `## PICTURE (from code)` section in plans/context/B037.md: 8 rows, every line with a verified glaze/scene/scene.py, glaze/spatial.py or glaze/scene/style.py file:line cite.
- SOURCES READ row + PASSES line + one GAPS bullet (Reference-speed recipe-vs-frames conflict, OPEN, unresolved) in B037.md.
- Files actually changed: plans/context/reports/CTX-CODE-B037.md (this report) and plans/context/B037.md only.

## Claims
1. Grid lift is `lift=ease(t,6.88,10.48)`, height `2.07977*lift`, plane z = `.13+height` — src: glaze/scene/scene.py:113.
2. Lifted grid lines are revealed by a travelling light wave: span `.98+1.45*ease(t,8.2,11.8)`, wave centre `sweep*2.5`, glow (59,166,231) width 6 blurred 4 px, core (10,76,103) width 3, wave highlight (105+130w, 213+35w, 255) width 2 — src: glaze/scene/scene.py:119-138 (span :122, glow :135, core :136, wave :137).
3. Vertical Speed axis: dashed shaft (16,66,77) from z−1.25*lift to z+.85+.25*lift with a 3 px arrowhead; 'Speed' chart at top+70 px; 'Reference speed' chart at the grid corner — src: glaze/scene/scene.py:148-153.
4. Boat vectors share the lifted origin: speedboat tip z +0.78*split, houseboat tip z −1.14*split (split blends ease(t,6.75,9.9)/ease(t,9.9,12.55) for speedboat, ease(t,12.05,13.95) for houseboat); cream (248,226,179) 9 px underlay + colour 6 px; foot dash + ellipse mark on the tray at the speedboat pin — src: glaze/scene/scene.py:154-167. Teal overlay arrow (36,97,96) width 5 from lifted base to axis top, alpha 1−E(lift,.05,.75) — src: glaze/spatial.py:20-22.
5. Hadi walkthrough 13:52 steps 1–2 match the code: step 1 "grid lifts up and becomes like a neon form floating grid" = scene.py:113 lift + :119-138 wave; step 2 "two arrows split, one goes above one goes down… their marks on the tray stays the same" = scene.py:157-160 split + :163-167 foot marks — src: hadi-chat 2026-12-11 13:52. CONFLICT (OPEN, not resolved): code draws a 'Reference speed' chart (scene.py:153) but all 12 cut frames 244.04–249.54 show no such label (already in EVENTS table); cut wins, label must NOT be added.

## Gaps closed
- 1 gap closed: `## PICTURE (from code)` was missing for B037 (CODE family requirement); now present with verified cites.
- 0 event rows added (CODE pass does not add EVENTS); 0 gaps closed beyond the PICTURE gap.
- Note: B037.md already had a PROPOSED `chatgpt_sources[0]` summary of scene.py; the new PICTURE section is the verified line-level version — the old summary's "highlight (105+130w,2" truncation is now corrected by claim 2.

## Playbook defects
- None. CTX.md § v15 CODE + DOC gave everything needed (file list + PICTURE format + effective rule).

STATS new_items=8 sourced_items=8 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Grid lift lift=ease(t,6.88,10.48), height 2.07977*lift, z=.13+height — src: glaze/scene/scene.py:113
2. Lifted grid wave: span .98+1.45*ease(t,8.2,11.8), glow (59,166,231) w6, core (10,76,103) w3, wave highlight — src: glaze/scene/scene.py:119-138
3. Speed axis dashed (16,66,77), top z+.85+.25*lift, 'Speed' + 'Reference speed' charts — src: glaze/scene/scene.py:148-153
4. Boat vectors +0.78/−1.14 split, cream 9px + colour 6px, foot marks; teal overlay (36,97,96) w5 — src: glaze/scene/scene.py:154-167; glaze/spatial.py:20-22
5. Walkthrough steps 1–2 match code; 'Reference speed' label conflict OPEN — src: hadi-chat 2026-12-11 13:52; glaze/scene/scene.py:153
