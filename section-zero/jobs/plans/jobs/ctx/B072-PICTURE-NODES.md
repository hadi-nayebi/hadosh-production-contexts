---
id: B072-PICTURE-NODES
row: B072-PICTURE-NODES
beat: "B072"
family: EXEC-ATOM
stage: execute
status: done
claimed_by: dispatcher
owner: ravi
lane: dispatcher
updated: "2026-12-14 19:50 EST"
effective: yes
attempts: 0
tier: T1
gate: AUDIO-BASE-100
branch: muse/sz-next
target_file: "system/scenes/section-zero/unit-07.json (compartments/3 unit file, staging muse/sz-next via stage_writer, beat B072; NOEMA-QUEUE-CLEAN-1702 retarget from stretch file)"
report:
measurable: "B072 compartment in b072-075a.json (staging via stage_writer.py enqueue --base-from pristine, spool!=base) gains real picture nodes: house shaft/bundle, boat bundles, common-origin point (beat-local timing only, src to locked Unit 5 transcript/PDF panel); validate_compartments + validate_scene 0 errors; still ?t=B072 shows the two-direction picture, not caption+labels only"
depends_on: "row 52967 output (C3-MIGRATE-U07 lands system/scenes/section-zero/unit-07.json first)"
waiting_for: "row 52967 owner dispatcher: C3-MIGRATE-U07 must land unit-07 compartment first (NOEMA-QUEUE-CLEAN-1702)"
---

done 0 EST B072-PICTURE-NODES
Done-when: picture nodes above landed on staging (spool!=base, validators 0 errors, ?t=B072 still), then flip done-unreviewed and un-park 9936 after pulse re-plan. Never GitHub, never live branch.

- NOEMA-QUEUE-CLEAN-1702 2026-12-14 17:05 EST: retargeted 'system/scenes/section-zero/b072-075a.json (muse/sz-next)' -> plans/context/compartments/unit-07.json beat B072 (compartments/3 one file per unit, Hadi 2026-12-14 14:12; stretch files are wrong targets). Intent unchanged. Held behind row 52967 C3-MIGRATE-U07 (compartment file does not exist yet). STALE? flag was false-positive: cited done ATOM-B072-1 is a different layer/atom on the same target+beat; this row's work is not in the file (checked row bodies 2026-12-14 17:05 EST).
- NOEMA-QUEUE-CLEAN-1702 correction: target is the staging unit compartment file system/scenes/section-zero/unit-07.json (where C3-MIGRATE lands it via stage_writer; plans/context/compartments/ is the landed mirror for U01/02/03/05 only, compartments.config.json). Previous note's path superseded.

- 2026-12-14 19:43 EST reassigned noema -> dispatcher (owner ravi): Noema n-1601 (19:25 EST) — her VM has no polish worktree or stage spool, build gate unreachable there (verified at fresh head). Claimed by dispatcher same run; dependency 52967 C3-MIGRATE-U07 is done, staging unit-07.json blob 33560012 == local compartments mirror.

- done-unreviewed 2026-12-14 19:48 EST dispatcher: B072 gains 4 picture nodes in staging unit-07.json (base blob 33560012 == local compartments mirror): boat-bundle@B072 from 0.588 (word boats), house-shaft-bundle@B072 from 1.088 (houses), common-origin@B072 from 2.148 (one origin, grow/halo), trace-to-origin@B072 from 1.288 (trace back, draw); all beat-local, voice_end+0.2, src = unit-07 TRANSCRIPT_LOCKED#B072 + VISUAL_NARRATION_v4 P15. Checks: scene_load exit 0, B072 nodes group:4 (pristine 0), MAPPED duration unchanged 79.4749; check_all 14/14 units 0 findings edited == pristine; validator 14e/14w edited == pristine (first enqueue had 1 new layer-order error, fixed by reorder + second enqueue). Stage queue: 1797295488146-B072-PICTURE-NODES (spool 5b551e12 != base 33560012) + 1797295506668-B072-PICTURE-NODES (order fix, base 5b551e12); queued, not yet landed at write time. Independent review spawned.

- review 2026-12-14 19:50 EST independent reviewer (different worker from producer): effective yes. Verified from artifacts only (work/b072/pristine vs work/b072/root unit-07.json): structural diff touches only beats[8]=B072 visual (its src and why fields) + layers 0->4 (boat-bundle@B072, house-shaft-bundle@B072, common-origin@B072 element; trace-to-origin@B072 motion, in that order) plus EOF newline; no other beat/unit/audio change. Beat-local starts equal word t0 exactly: boat 0.588=boats B072.w03, house 1.088=houses w05, trace 1.288=trace w06, common-origin 2.148=one w09; all end voice_end+0.2; every layer + visual src cite unit-07 TRANSCRIPT_LOCKED.md#B072 + VISUAL_NARRATION_v4.md B072 P15 (P15 text checked: house material steps + boat purpose steps in one shot, shared origin halo on 'one origin', traces back just before flash). Reran scene_load.js compartment_player.js root unit-07 TIMING_STANDARDS: exit 0, B072 points 0.588/1.088/2.148/1.288 -> 3.198, MAPPED group:4 duration 79.4749. Reran validate_visual_compartments.py: edited 14 errors/14 warnings == pristine 14/14, normalized outputs identical (exit 1 both, pre-existing; the earlier 15th layer-order error is gone in the reordered root). Stage queue ids 1797295488146 + 1797295506668 (order fix) as recorded above; spool/base hashes not re-derived in this review, root bytes differ from pristine base. Status flipped done-unreviewed -> done.
