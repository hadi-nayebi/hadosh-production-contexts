# LAYER-B080-4 (row 3358) — B080 pulses layer

STATS: gaps_closed=0 json_writes=1 sourced_bullets=4

## CLAIMS
- Not stale: LAYER-B080-3 (row 3357) landed camera only; B080 visual.pulses was absent in the current staging base. First base work/3587-root (blob 7aae293e) was refused stale by stage_writer (current 253d146a); rebuilt on work/3370-root, pristine work/3358-pristine, root work/3358-root.
- Gate: plan_ready(B080)=yes, gaps_open 0 (plans/context/B080.md:4-6). AUDIO-BASE-100 still pending (ears owed 46354/19720/45051/34787): staging declaration only, no live promotion, exact blocker named in JSON pulses rule.
- Finding: locked B080 "Some neighborhoods up here, we can already read." (plans/context/units/unit-08/TRANSCRIPT_LOCKED.md:40) names one on-screen object group; neighborhoods B080.w02 onset beat-local 0.81 s (plans/context/audio/onsets/B080.json); density >=0.5 s and sync peak -20 ms (plans/context/B080.md:184-186); old cut directions whole-fan pulse (B080.md:61-64) superseded by locked wording/picture, not copied.
- Change: added visual.pulses to B080 compartment — exactly one pulse, neighborhoods peak 0.79 s (onset-0.02) amount 0.10 attack 0.15 release 0.20 on b080-surface-neighborhoods riding the LAYER-B080-3 descent; here/read pulse none (no object named). Beat-local only, no absolute film second; wire word-anchored signal {beat B080, word_id B080.w02, offset_s -0.02} at final audio lock.
- Landing: stage_writer enqueue 1797268129037-LAYER-B080-4 based 1, spool blob f236d011 != base 253d146a (--base-from pristine work/3358-pristine).
- Verify: validate_compartments 0 errors/15 warnings both root and pristine; validate_scene --no-smooth 24 errors/50 warnings both pre-existing, 288 root layers both, manifest hash only.
- Still: work/3358-out/b080-still-390.png (390x219 PIL from declaration). Deep link ?t=B080 once landed.
