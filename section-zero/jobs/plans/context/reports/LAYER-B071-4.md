# LAYER-B071-4 (row 3292) — B071 pulses layer

STATS: gaps_closed=0 json_writes=1 sourced_bullets=4

## CLAIMS
- Gate: plan_ready(B071)=True, COMPLETENESS.json (2026-12-14 09:28 EST) per_beat B071 score 100.0, gaps_open 0, needed_missing [].
- Finding: B071 compartment declared no pulses; picture exists (b071-void + b071-house-cluster 13 rays/centre glow + LAYER-B071-3 camera pull-back) but the locked take has no word table yet (camera node why: re-anchor on new audio) and the cluster scale track is the pull-back, so declaration only — no signal node wired, no node/timing/picture change, no absolute film second stored.
- Change (declaration only): B071 visual.pulses in system/scenes/section-zero/b066-071.json — rule (one pulse per spoken mention, peak -20 ms before stressed onset, >=0.5 s apart, never two at once, scale-only amount 0.10 attack 0.15 release 0.20) + locked-wording mentions house (rays), arrows (13 rays, merge if <0.5 s after house), shared direction (centre glow/mean, PLAN-decided plans/context/B071.md:178), final house pulse:none (label absent in B071, re-entry B072), wire-as-word-anchored-signal instruction, plus layers_done + _readme entries. Sources: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md:18, plans/context/B071.md:92-94 (old-wording targets, anchors superseded), plans/context/B071.md:178.
- Landing: first enqueue refused stale base (row 12073 queued cdaea84 meanwhile); rebuilt on that queued copy. stage_writer enqueue 1797259306810-LAYER-B071-4, spool blob 7682c37e63f130327188788af6aa27c5d8d8bd4e != base cdaea84e48e799f0c44254f2baccd7424e580aaa (--base-from pristine work/3292-pristine2, root work/3292-root).
- Verify: validate_compartments 0 errors/15 warnings (same as pristine); validate_scene --no-smooth SUMMARY 24 errors/50 warnings (same as pristine baseline, none B071). Diff = pulses declaration + layers_done + readme only.
- Still: 390px still not rendered (declaration only, picture identity by construction; visual proof owed at review/landing). Deep link ?t=B071.
