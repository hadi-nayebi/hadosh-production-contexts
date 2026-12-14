# LAYER-B040-1 (row 3115) — B040 background/space layer

STATS: gaps_closed=0 json_writes=1 sourced_bullets=3

## CLAIMS
- Gate: plan_ready(B040)=yes, gaps_open 0 (plans/context/B040.md front matter); approved Unit 4 v7 panel P8 governs the beat (plans/context/B040.md UNIT anchor).
- Finding: the B040 space picture already exists and is continuous — b036-world, b039-map-halo, b039-map nodes in b036-040.json run through B040, no skeleton black — but the B040 compartment in system/scenes/section-zero/b040-045.json declared only flash-b040/print-b040, while B041–B045 declare b039-map.
- Change (declaration only): B040 visual.layers = b036-world, b039-map-halo, b039-map, flash-b040, print-b040, whys citing approved Unit 4 panel P8 and plans/context/B040.md style.camera_unit/style.material_stage/style.arrows; plus a _readme entry. No node, track, timing or picture byte changed; b036-040.json untouched; beat-local timing unchanged, no absolute film second added.
- Landing: stage_writer enqueue 1797257473728-LAYER-B040-1, system/scenes/section-zero/b040-045.json spool blob bc65b273ba77c4e7e8f2d2b28514d605d0fda81b != base 19708c2694edd3b0c7d1d13a0c4c688b4a7ced95 (staging state blob at start).
- Verify: validate_compartments 0 errors/15 warnings before and after; validate_scene --no-smooth 24 errors/50 warnings before and after, all 24 pre-existing missing alt-u01 caption/voice assets in the mirror, none mentioning B040; diff = manifest hash + warning order only.
- Still: 390px still not rendered — review.py fails with ModuleNotFoundError: playwright under system python3. Picture identity holds by construction (diff = 3 layer declarations + readme). Deep link ?t=B040.
