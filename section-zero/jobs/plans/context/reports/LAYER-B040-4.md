# LAYER-B040-4 (row 3118) — B040 pulse layer

STATS: gaps_closed=0 json_writes=1 sourced_bullets=3

## CLAIMS
- Dependency: layer 4/5 (pulses) after rows 3115/3116/3117, same staging file system/scenes/section-zero/b040-045.json. Built on the 3117 copy (blob bd69a63150e8cce674416a2bde1403bde5c1b71f), the current queued/landed copy per the stage_writer base guard.
- Gate: plan_ready(B040)=yes, gaps_open 0 (plans/context/B040.md front matter); approved Unit 4 v7 panel P8 governs.
- Finding: B040's two spoken mentions need no pulse signal. "picture": the flash+shutter on picture-0.12 IS the cue (one cue per mention, never two at once; a pulse peak at onset-20ms would sit ~0.11s from the flash peak, under the >=0.5s rule; PLN-B040-043-v2 r2-D2, pulse-picture-b040 must not be re-added — plans/context/B040.md aud.pulses, clock.staging_film). "pattern": carried by the full-frame snapshot print mid-shrink over the 13-ray map; a map pulse would be hidden under the print and compete with the keepsake move (map's own pulse was B039 "map", pulse-map-b039).
- Change (declaration only): B040 visual.pulses records both mentions with pulse:none and sourced why/src, plus a _readme entry. No signal, node, timing or picture byte changed; b036-040.json never edited; no absolute film second added.
- Landing: stage_writer enqueue 1797258455003-LAYER-B040-4, system/scenes/section-zero/b040-045.json spool blob 8d74be1b16450b6f5e9950e74af4b79b2b7d1636 != base bd69a63150e8cce674416a2bde1403bde5c1b71f (--base-from work/3118-pristine).
- Verify: validate_compartments 0 errors/15 warnings; validate_scene --no-smooth 24 errors/50 warnings, same as the 3117 base (pre-existing, 0 mentioning B040). Diff = pulses declaration + readme only.
- Still: 390px still not rendered (same gap as rows 3115-3117). Picture identity by construction. Deep link ?t=B040.
