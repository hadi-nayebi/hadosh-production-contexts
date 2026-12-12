# CTX-ASSET-B034 — B034 asset inventory (OBSERVE, 2026-12-11 21:33–21:36 EST)
Live refs: 15 image assets (12 plain chips + teal houseboat + amber speedboat + J0065 snapshot), rest assetless path/group geometry; voice line-b034 + ravi-b034, score workshop-score, sfx [].
Disk (pipeline/wt/system/scenes/assets/): all present, none missing; chips 20,590–35,250 B webp (houseboat 498×117, speedboat 492×126), snapshot 93,098 B 1134×532, voice 7.050 s both modes.
Material stage: text-chips-only, no houseboat/speedboat object (MATERIAL_PROGRESSION.md:43 open question). Unreferenced: standin chips, snapshot-6322, intake glaze hull blends+38 png frames.
Rows pasted into context/B034.md ## ASSETS first. Live-branch disk not verified (push/ has no assets tree) — flagged in beat file.
STATS new_items=10 sourced_items=10 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. 15 image refs only in fragment nodes — src: pipeline/wt/system/scenes/section-zero/b031-035.json:nodes.in-film-7
2. chip-houseboat-teal.webp 33,490 B 498×117 present — src: section-zero-b001-035.final.json:assets[chip-houseboat-teal] + disk stat/PIL
3. line-b034 wav 338,444 B 7.050 s, ravi-b034 1,015,294 B 7.050 s — src: final.json:assets[line-b034] + b031-035.json:assets[ravi-b034] + ffprobe
4. chips-only material stage, no vessel objects B031–B035 — src: ../MATERIAL_PROGRESSION.md:43
5. intake glaze/scene houseboat.blend+19 png, speedboat.blend+19 png unreferenced by live B034 — src: assets-intake/glaze/scene/ disk listing + glaze/spatial.py:9
