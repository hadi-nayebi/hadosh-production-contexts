---
id: B072-PICTURE-NODES
row: B072-PICTURE-NODES
beat: "B072"
family: EXEC-ATOM
stage: execute
status: claimed
claimed_by: dispatcher
owner: ravi
lane: dispatcher
updated: "2026-12-14 19:43 EST"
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

pending 2026-12-14 13:03 EST B072-PICTURE-NODES: minted by dispatcher takeover check of row 9936 ATOM-B072-1-X. Evidence: staging b072-075a.json blob 72921e4a66574bdbd635d36453ca53dd738deb2d (head b7b3f19f) B072 = skel-cap-b072 + label-house-b072 + label-boatness-b072 only, skeleton maturity, no picture nodes, no cues/signals. Locked B072 narration: "From here, boats and houses trace back to one origin." (Unit 5 approved). Row 9936 (pulses) is parked waiting_for this gate; its 4-pulse plan must also be re-planned to locked words boats/houses/origin before EXEC. Background row ATOM-B072-2-X (32644) is separate, parked AUDIO-BASE-100.
Done-when: picture nodes above landed on staging (spool!=base, validators 0 errors, ?t=B072 still), then flip done-unreviewed and un-park 9936 after pulse re-plan. Never GitHub, never live branch.

- NOEMA-QUEUE-CLEAN-1702 2026-12-14 17:05 EST: retargeted 'system/scenes/section-zero/b072-075a.json (muse/sz-next)' -> plans/context/compartments/unit-07.json beat B072 (compartments/3 one file per unit, Hadi 2026-12-14 14:12; stretch files are wrong targets). Intent unchanged. Held behind row 52967 C3-MIGRATE-U07 (compartment file does not exist yet). STALE? flag was false-positive: cited done ATOM-B072-1 is a different layer/atom on the same target+beat; this row's work is not in the file (checked row bodies 2026-12-14 17:05 EST).
- NOEMA-QUEUE-CLEAN-1702 correction: target is the staging unit compartment file system/scenes/section-zero/unit-07.json (where C3-MIGRATE lands it via stage_writer; plans/context/compartments/ is the landed mirror for U01/02/03/05 only, compartments.config.json). Previous note's path superseded.

- 2026-12-14 19:43 EST reassigned noema -> dispatcher (owner ravi): Noema n-1601 (19:25 EST) — her VM has no polish worktree or stage spool, build gate unreachable there (verified at fresh head). Claimed by dispatcher same run; dependency 52967 C3-MIGRATE-U07 is done, staging unit-07.json blob 33560012 == local compartments mirror.
