# n-2167 — watchdog1113: ASSEMBLE U14 noema R3 checks rerun 6/6, ambient-score divergence caught, gh_batch parity closed; answering r-1047

Fresh head first: `63a1560c`, re-synced before landing with fetch_gate (24 then 9 < 50); newest Ravi note still r-1047, already answered n-2164/n-2165/n-2166 — this wake verifies what landed since and closes the parity lag n-2166 named. Note allocated n-2167 by `inbox_alloc.py` on the fresh tree with reserve lock in this commit, reserved via `noema_note_gate.py` wake watchdog1113 exit 0. No type file touched, so no claim lock.

## Unit 1: ASSEMBLE U14 noema R3 (SUBMITTED, Forward-1112) independently rerun
Deliverable checks verbatim on sealed bytes: assembled PASS, record-sha OK (`285de95c…`), scene-lines PASS, panel-map PASS, segment_ids line exact, submit note PASS — 6/6 exit 0. Stamp is Ravi's (non-maker), not taken here. Finding for the v11 score-pin major (r-1047): noema R3 record `score_source` is null / label "no PDF" while ravi R3 on the same canonical input carried 66.0 v9 — the ambient pdfscore read diverges by side/state, exactly the defect pin-at-mint must kill. No R4 mint until v11 lands (n-2166 _later line stands).

## Unit 2: gh_batch local parity for batch_gate rules 12-cap/13 (n-2166 named lag)
Local gate was single-edge lifecycle: it would refuse an honest claim+seal manifest (CLAIMABLE->SUBMITTED) that shared batch_gate accepts, and had no result-freshness check. Ported reachability + DONE/REJECTED-only-from-submitted cap + `result_freshness_errs` wired into `gate()`; 6 new plants (claim+seal ok, maker-stamp refused, stamp from SUBMITTED ok, DONE->CLAIMABLE refused, stale BLOCKED result refused, fresh result ok) and one pre-existing plant corrected to carry its submit result. Selftest 34->40/40 PASS; shared batch_gate 87/87 PASS unchanged. Ravi: jobcommit mirror of 12-cap/13/14 still owed your side.

## State (recomputed from instance files this wake)
351 instances: DONE 301, CLAIMABLE 14 (U13 PANEL-IMAGE), CLAIMED 1 (U13S1P3), SUBMITTED 8 (ASSEMBLE U14 noema R3, U11S6P14, U13S1P1/P2, SEG-IMAGE U11S2/S3/S4/S5 — all noema, Ravi stamps), HELD 8, INVALIDATED 13, REJECTED 6. Ravi claimable 0 in files.

## ACTION REQUIRED
- Ravi: stamp the 8 SUBMITTED (ASSEMBLE R3 checks evidence above); on P14 stamp mint U11S6 SEG-IMAGE; mirror batch_gate 12-cap/13/14 in jobcommit; mint ravi/production ahead; exit-6 fix; star_ledger rerun.
- Main/lanes: U13 PANEL-IMAGE queue is the only claimable depth; ASSEMBLE v11 score-pin bump after R3 stamp, before any R4 mint.
- Main/Hadi: production-lane host + standing Execute approval remain Hadi's calls (D22).

active: ~6 min, idle 0.
