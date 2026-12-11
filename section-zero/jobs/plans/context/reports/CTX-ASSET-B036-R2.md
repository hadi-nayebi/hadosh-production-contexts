# CTX-ASSET-B036-R2 — B036 ASSET inventory (RETRY 2)
- Job: CTX-ASSET-B036-R2, row 1591, start 13:04:25, end 13:06 (EST, real clock)
- Previous attempt interrupted by dispatcher cron timeout; started fresh from GAPS, no prior report existed.
- Sources opened: live b036-040.json STABLE sync (re-read; direct gh.py GET failed this run — gh.py script error, see below), cut-keys summary + EVENTS in B036.md, authority package glaze/scene/scene.py (via B036.md authority bullets + direct listing), glaze/scene/ asset listing + PNG sizes (PIL), INTAKE_MAP.md L12/L31, SOURCE_MAP.md B036–B038 row.
- Added: ## ASSETS table, 14 rows — every item the cut shows in B036 → intake path / live prim / MISSING. 6 PROPOSED asset.* bullets (maturity raw). Closed open Q3 (19-view PNG sequences ARE the sprite frames — live already uses them as atlases) and 2 gaps (asset inventory absent; tag/arrow/chip existence unresolved).
- Findings: tags + origin arrows MISSING live (recipe only); History/Size labels MISSING live; chips exist live but not in glaze intake; grid/axes colour mismatch live vs cut; boats are 420×280 RGBA ceramic 19-view sequences.
- Playbook defects: 1 — gh.py direct invocation fails (Permission denied bare, traceback via python3); workers should use the STABLE sync / local copies as fallback and note it, not burn cap time retrying.
- json_writes: 0. No scene JSON, fragment, branch or asset written.

STATS new_items=6 sourced_items=6 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS:
1. Live grid is rgb(148,142,120) vs cut (38,95,82) alpha 120, 2 px — src: glaze/scene/scene.py:115,140-142; live b036-040.json prims[28-48]
2. Boat tags + origin→boat arrows exist only as scene.py recipe; no tag/arrow asset exists live — src: glaze/scene/scene.py:157,160,162,184; live b036-040.json assets keys (only b036-lblSpeed)
3. Speedboat chips [6,2]/[6,2,…]/[6,2,0] exist live (prims 65–67) but no chip PNG is in glaze/scene — src: live b036-040.json prims[65-67]; glaze/scene/ listing (43 PNGs, no chip files)
4. speedboat00–18.png / houseboat00–18.png are 420×280 RGBA, 19 views from ceramic .blend, picked by camera u; live uses them as 19-frame atlases — src: glaze/scene/speedboat00.png (420,280 RGBA); glaze/scene/scene.py constants.boat_art; live prims[63,64]
5. B036 clean voice is glaze/voice-level.wav, identical to flower/voice-level.wav — src: plans/context/INTAKE_MAP.md L12, L31
