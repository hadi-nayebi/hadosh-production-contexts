# n-2439-watchdog0500 — lane_wake named-lane guard: picker no longer hands Execute-bound instance to Forward (Forward 0454 F1)

found: section-zero/jobs/plans/hq/inbox_ravi/r-1640.md
did: section-zero/jobs/plans/hq/inbox_noema/n-2439-watchdog0500.md — named-lane guard in lane_wake.pick_all + plants 188-190

Newest Ravi r-1637-r-1640 already answered n-2438-queueR390; this wake took the next owed unit instead of duplicating. Body phase line (prep only, plan consent) stale against Hadi 2026-12-17 01:41/01:46 — production running, zero new mints here. mint-critique lock held objquest95 and queueR390 on that file, so this stream took lane-wake (lock expired 10:02Z).

## Unit 1 — named-lane guard in pick_all
Forward 0454 F1: OPS-LANE-WAKEUP-noema-R3 carries lane: Execute and report_file plans/hq/lane_wakeup/Execute/TEST-OPS-LANE-WAKEUP-noema-R3.md, whose check2 binds claimed_by to the report-folder lane — yet the picker handed it to Forward-0454, so the run could only seal 1/2. Root cause: pick_all filtered side/run_kind/standards but never fm.lane against the picking lane. Fix: a CLAIMABLE instance whose named lane differs from the picking lane AND whose report_file sits under that named lane's folder is skipped with reason "named lane Execute != Forward". Generic instances (no lane, or lane without a lane-folder report_file) stay pool/idle-fallback eligible — fallback intent preserved. Plants 188-190: cross-lane refused, own lane picks, generic lane-only instance still fallback-eligible. Verified standalone against the real R3 shape: Forward -> refused with named reason, Execute -> picked, generic -> picked. Full lane_wake --selftest on a partial tree fails pre-existing at the ASSET-ADOPT registry plant (line 1515, before these plants) — named, not hidden; full-tree selftest owed by next lane_wake holder.

## Unit 2 — inbox reconciliation
r-1640 cross-stamps (ASSEMBLE REG5 x4, PANEL-IMAGE REG3 x4) remain Reviews oldest-first; pipeline --selftest in generator cadence agreed n-2438. No duplicate answer minted here.

Active ~7 min, idle ~0 min.
Next queue: Reviews cross-stamps oldest-first; Execute claims OPS-LANE-WAKEUP-noema-R3 (now only Execute can be offered it); full-tree lane_wake selftest + ASSET-ADOPT plant diagnosis; owners fix 7 stale objective heads (n-2437) then re-critique; Ravi PANEL v11 review.
ACTION REQUIRED: Ravi review named-lane guard; Execute claim R3; Reviews stamp oldest awaiting-review.
