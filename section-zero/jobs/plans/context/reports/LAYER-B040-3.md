# LAYER-B040-3 (row 3117) — B040 camera layer

STATS: gaps_closed=0 json_writes=1 sourced_bullets=3

## CLAIMS
- Dependency: layer 3/5 (camera) after row 3115 LAYER-B040-1 (space) and row 3116 LAYER-B040-2 (assets), same staging file system/scenes/section-zero/b040-045.json. Built on the 3116 copy (blob a5394d27ab7d0580860a699025464e16f8518f99), the current queued/landed copy per the stage_writer base guard, so no park and no conflict.
- Gate: plan_ready(B040)=yes, gaps_open 0 (plans/context/B040.md front matter); approved Unit 4 v7 panel P8 governs (plans/context/B040.md UNIT anchor).
- Finding: B040 camera already held in the picture — the B036 move is the last camera move; settled low oblique tray view, identical framing at cut 264.6 and 266.5, flower(824) still frame (plans/context/B040.md style.camera_unit, checked; camera fixed from B032, only assets animate) — but the B040 compartment declared no camera, unlike the B043/B047/B049 visual.camera hold tracks.
- Change (declaration only): B040 visual.camera = one held pose key at ["@B040", 0], pose inherited, hold true, sourced why/src (style.camera_unit + hadi_direction[2] + approved Unit 4 PDF panel P8), plus a _readme entry. No node, track, timing or picture byte changed; b036-040.json never edited; beat-local timing unchanged, no absolute film second added; B041 inherits the same pose.
- Landing: stage_writer enqueue 1797257881450-LAYER-B040-3, system/scenes/section-zero/b040-045.json spool blob bd69a63150e8cce674416a2bde1403bde5c1b71f != base a5394d27ab7d0580860a699025464e16f8518f99 (--base-from pristine copy of the 3116 file).
- Verify: validate_compartments 0 errors/15 warnings before and after; validate_scene --no-smooth 24 errors/50 warnings before and after, 0 mentioning B040 (pre-existing mirror asset gaps, as rows 3115/3116); validator diff = manifest hash + warning order only.
- Still: 390px still not rendered (same playwright gap rows 3115/3116 hit). Picture identity by construction (diff = camera declaration + readme). Deep link ?t=B040.
