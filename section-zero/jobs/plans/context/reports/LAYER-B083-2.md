# LAYER-B083-2 (row 3398) — B083 main-assets layer

STATS: gaps_closed=0 json_writes=1 sourced_bullets=3

## CLAIMS
- Gate: plan_ready(B083)=True, completeness.score_beat score 1.0, gaps_open 0, needed_missing [].
- Finding: B083 compartment is skeleton black + caption only after TX-U09-LOCK reset (LAYER-B083-1 void superseded/removed). Locked Unit 9 picture = English local space, boat arrow lifts (plans/context/units/unit-09/TRANSCRIPT_LOCKED.md:6; plans/context/B083.md:18,42-45). Main objects procedural/missing in staging (B083.md:445-450: 12 concept arrows, faceted surface, origin glow, English shaft, labels; faceted-arrow primitive owed per plans/context/b081-085.style.md), so no node placed (beat-local rule forbids legacy absolute node times). No other-language charts in B083 (fan-out wholly B084).
- Change (declaration only): B083 visual.main_assets {at ["@B083",0], hold, items with status} in system/scenes/section-zero/b083-086a.json, plus _readme entry. Items: 12 concept arrows owed-procedural-primitive (boat focal); common-to-English shaft as full 13th arrow + English label owed; faceted surface + origin glow owed-procedural; family/English labels owed (5-8, film standard); void plate owed-reland. No node/timing/picture byte changed, no absolute film second added.
- Landing: stage_writer enqueue 1797259590816-LAYER-B083-2, spool blob e27f895861e2407f15413cfcf5c5bf43f969e712 != base e805afba408e2307f0da16c0738a8d998aa5417b (--base-from work/3398-pristine, root work/3398-root copied from work/3338-root matching state.json rem).
- Verify: validate_compartments 0 errors/15 warnings (195 beats) before and after; validate_scene --no-smooth SUMMARY 24 errors/50 warnings pre-existing before and after, grep B083 = 0. Diff = main_assets declaration + readme only.
- Still: 390px still not rendered (declaration only, picture identity by construction; visual proof owed at review/landing). Deep link ?t=B083.
