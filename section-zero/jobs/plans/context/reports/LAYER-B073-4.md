# LAYER-B073-4 (row 3304) — B073 pulses layer

STATS: gaps_closed=0 json_writes=1 sourced_bullets=3

## CLAIMS
- Gate: plan_ready(B073)=yes, gaps_open 0 (plans/context/B073.md front matter). Picture still skeleton (caption + boatness/house labels; rows 3301/3302 done effective:no, redos pending) and B073 has no word table, so this is declaration only, no signal node wired.
- Finding: B073 compartment in system/scenes/section-zero/b072-075a.json declared no pulses. Rule: one pulse per spoken mention of an on-screen object, peak 20 ms before stressed-syllable onset, >=0.5 s apart, never two at once; tip pulses scale-only amount 0.10 attack 0.15 release 0.20, no colour (plans/context/B073.md:47 pulse_plan checked, old wording; plans/context/b071-075.style.md:12,16).
- Change (declaration only): B073 visual.pulses = rule + 7 locked-wording mentions (steps, houseboat's step tip-only with no label re-entry, house, cutter's, patrol, sport, transport) with targets/why, sourced to unit-07 TRANSCRIPT_LOCKED.md:20, plus _readme entry and wire-as-word-anchored-signal instruction for when tips + word table land. No node/timing/picture byte changed, no absolute film second added.
- Landing: stage_writer enqueue 1797258955726-LAYER-B073-4, spool blob c1e9e04239e6157d19910e18c9c3271cb3568b01 != base 8ec2f01a75821087e085d3bfc2f474619dd3c778 (--base-from pristine work/3304-pristine, root work/3304-root).
- Verify: validate_compartments 0 errors/15 warnings; validate_scene --no-smooth 24 errors/50 warnings (same as row 3303 before/after, pre-existing, none B073). Diff = pulses declaration + readme only.
- Still: 390px still not rendered (declaration only, picture identity by construction; visual proof owed at review/landing). Deep link ?t=B073.
