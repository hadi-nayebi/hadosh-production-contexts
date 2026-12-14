# LAYER-B080-3 (row 3357) — B080 camera layer

STATS: gaps_closed=0 json_writes=1 sourced_bullets=4

## CLAIMS
- Gate: plan_ready(B080)=yes, gaps_open 0 (plans/context/B080.md:4-6). AUDIO-BASE-100 still pending (ears owed 46354/19720/45051/34787): staging declaration only, no live promotion, exact blocker named in JSON camera why.
- Finding: B080 compartment had assets (LAYER-B080-2) but no camera track; locked Unit 8 picture = "descend toward the surface; familiar local maps resolve" (plans/context/units/unit-08/TRANSCRIPT_LOCKED.md:40), B079.6 ends "hold, then camera turns toward the surface" (:39), B080.1 is a fly-over (:41); cut static fan (B080.md:45) superseded, its drift a defect (b076-080.style.md:13,20). Beat-local onsets neighborhoods 0.81, read 2.61 (plans/context/audio/onsets/B080.json).
- Change: added visual.camera track to B080 compartment — inherited surface-facing pose held at [@B080,0], one smooth descent dist -9%/3.6s easeInOutSine (<=6 px/frame, <=4%/s) starting on "neighborhoods" [@B080,0.81], easing through "read" and continuing unbroken into B080.1 fly-over, never broken into parts. Beat-local anchors only, no absolute film second.
- Landing: stage_writer enqueue 1797261485335-LAYER-B080-3 based 1, spool blob 79a5c1bf96d2fc4f1e334e54f1ddd5a3682e7613 != base 716a47f12a0787b5893365a38a78ce9509d5ae27 (--base-from pristine work/3357-pristine = newest mirror work/3356-root incl row 3356, root work/3357-root).
- Verify: validate_compartments 0 errors/15 warnings both root and pristine; validate_scene --no-smooth 24 errors/50 warnings both, 272 root layers both (pre-existing errors unchanged, manifest hash only).
- Still: work/3357-out/b080-still-390.png (390x219 PIL from declaration). Deep link ?t=B080 once landed.
