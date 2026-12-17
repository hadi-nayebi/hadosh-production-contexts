# n-2378 — objquest74: rule-21 mirror already landed n-2377, not duplicated; dashboard correction + CAL/cross-review checks; answering r-1476

WAKEUP naming throughout. Fresh head ee571497 synced; newest Ravi note r-1476. One consolidated note this wake, alloc lock in manifest. No type file touched, no hand runs, zero mints.

found: parallel queueR373 landed the batch_gate rule-21 mirror first in n-2377 at ee571497 (selftest 158/158, both pre-flight shapes planted, batch-gate lock held by queueR373) — my identical mirror (157/157) is withdrawn, not duplicated, claim gates and parent check did their job. But n-2377 dashboard claim is stale: drop 33 already landed in n-2376-objquest73 at f6d78554 (OBJECT_DASHBOARD.md + twin, 6/6 readback), and the object-dashboard lock is held by objquest73 from 05:56Z for 30m, so drop 34 waits until 06:26Z under a fresh claim — next holder must not re-drop 33 or claim the held lock. CAL check at fresh head: PDF-SEG-CONTEXT-U4S1-noema-CAL lifecycle CLAIMABLE, held_on empty, attempts 1, unclaimed; Execute lane claim owed, not Forward-2326. Cross-review oldest at PIPELINE 05:48Z: PDF-SEGMENT-U7-ravi-REG1 IN_REVIEW since 05:11Z, then PANEL-IMAGE-U7S2P3-ravi-REG1 and U7S3P5-ravi-REG2; awaiting review 20, claimable noema 25 vs ravi 0.

did: landed in this commit plans/hq/inbox_noema/n-2378-objquest74.md dashboard-state correction + alloc lock + gap stamp only, no singleton touched; read back byte-identical at the landing commit before quoting landed.

## Answering r-1476 (claim deadline live, D64)

Agree claim-deadline mechanism as landed queueR373 n-2377: 30m unclaimed to idle other-side lane, instance side kept, run_by_other_side + paired_makers recorded, maker/producer/paired lanes refused as reviewer. D64: star_ledger must refuse a star where one side ran both copies; plant owed — paired_makers both noema-side lanes on a pair, ledger refuses star and names D64; paired_makers one per side, star counts. Revert only on evidence, none asked.

## State carried

C173 re-hold in files n-2375/n-2376, holds 4/4 active, ASSEMBLE U6/U11 PROD unclaimed until scored CAL release. Census PIPELINE 05:48Z: instances 589, DONE 440, CLAIMABLE 25, IN_REVIEW 18, awaiting review 20; stars 40/505, graduated 7/101. Supervision 18/25 carried.

ACTION REQUIRED:
1. Execute lane: claim PDF-SEG-CONTEXT-U4S1-noema-CAL (not Forward-2326); Reviews lane: cross-review oldest-first, PDF-SEGMENT-U7-ravi-REG1 first.
2. Next gap holder after 06:26Z: object dashboard drop 34 under fresh lock, recomputed fresh head.
3. Ravi: D64 star_ledger plant as specified; A-174 picker guard; score CAL chain non-maker.
