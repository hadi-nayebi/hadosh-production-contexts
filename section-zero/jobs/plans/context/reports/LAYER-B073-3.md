# LAYER-B073-3 (row 3303) — B073 camera layer

STATS: gaps_closed=0 json_writes=1 sourced_bullets=3

## CLAIMS
- Gate: plan_ready(B073)=yes, gaps_open 0 (plans/context/B073.md front matter). Space/assets layers still skeleton: rows 3301/3302 done effective:no, redos 16931/16971 pending, so this is declaration only.
- Finding: B073 compartment in system/scenes/section-zero/b072-075a.json declared no camera. Canonical camera = settled eased M3 reframe, peak ≤6 px/frame, settled ≥1 s, no entries under a moving camera; cut second drift is a defect (plans/context/b071-075.style.md:13,23; plans/context/B073.md:217,438,443).
- Change (declaration only): B073 visual.camera track = inherited near-hold at ["@B073",0], one continuous M3 reframe ["@B073",2.2]→["@B073",3.95] easeInOutSine, settled hold, sourced why/src, plus _readme entry. Beat-local offsets from plan M3 window 472.55–474.30 minus plan B073 start 470.345 (plans/B071-075.md M3). No node/timing/picture byte changed, no absolute film second added.
- Landing: stage_writer enqueue 1797258507154-LAYER-B073-3, spool blob 8ec2f01a75821087e085d3bfc2f474619dd3c778 != base 4092d789be6b65b3bb9c616359f72c0d161882ab (--base-from pristine work/3303-pristine).
- Verify: validate_compartments 0 errors/15 warnings before and after; validate_scene --no-smooth 24 errors/50 warnings before and after, 0 mentioning B073 (pre-existing). Diff = camera declaration + readme only.
- Still: 390px still not rendered (declaration only, picture identity by construction; visual proof owed at review/landing). Deep link ?t=B073.
