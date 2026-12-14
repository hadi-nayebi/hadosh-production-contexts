# LAYER-B082-4 (row 3370) — B082 pulses layer

STATS: gaps_closed=0 json_writes=1 sourced_bullets=6

## CLAIMS
- Gate: plan_ready(B082)=yes, gaps_open 0 (plans/context/B082.md:4-6); predecessors LAYER-B082-2 queued 1797265070508, LAYER-B082-3 queued/done-unreviewed. AUDIO-BASE-100 still pending (ears owed 46354/19720/45051/34787): declaration only on staging, no live promotion, blocker named in JSON pulses rule, no signal node wired until final audio lock.
- Finding: B082 visual had layers + camera but no pulses declaration; locked wording "Patrol, sport, and transport gather too. They're things people do." names the things-people-do trio on screen as family arrows + label (LAYER-B082-2 nodes b082-family-do-arrow-patrol/sport/transport, b082-label-family-do); beat-local word onsets in plans/context/audio/onsets/B082.json; pulse rule peak onset-20 ms, >=0.5 s apart.
- Change: added visual.pulses (B081-4 form) with 4 pulses — Patrol 0.25->0.23, sport 1.39->1.37, transport 1.93->1.91, do 3.87->3.85 (things-people-do label, phrase pulses once); gaps 1.14/0.54/1.94 s all >=0.5. Dropped with cause in JSON: gather (whole trio regroup, no single object, 0.40 after transport), things/people (phrase pulse on do; onsets 0.14/0.30 apart). Onsets are ASR estimates, re-measure by ear/energy at final lock. Beat-local only, no absolute film second; diff vs pristine 61 added lines, 0 deletions.
- Landing: stage_writer enqueue 1797265181403-LAYER-B082-4 based 1, spool blob 253d146a != base b6b4b2e6 (--base-from pristine work/3370-pristine, base = sibling LAYER-B082-3 tree work/3369-root, root work/3370-root), 1 file system/scenes/section-zero/b076-080.json.
- Verify: validate_compartments 0 errors/15 warnings both root and pristine; validate_scene --no-smooth 24 errors/50 warnings both (pre-existing, identical, no new errors).
- Still: work/3370-out/b082-still-390.png (390x219, read back: 4 pulse markers on timeline strip). Deep link ?t=B082 once landed.
