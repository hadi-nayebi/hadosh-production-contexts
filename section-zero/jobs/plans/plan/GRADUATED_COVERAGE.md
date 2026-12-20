# GRADUATED COVERAGE — generated 2026-12-20T06:04:38Z by core/jobs/coverage.py (do not hand-edit)

Hadi 2026-12-16 12:29 (D28): every graduated type's production minted once across both sides, never duplicated; either side claims.
Owed grows from DONE inputs only. dup = >1 live production instance on one unit of work.
Production holds (job_types/_plan_jobs/production_holds.json): OPS-LANE-WAKEUP, PDF-ASSEMBLE, PDF-PANEL-IMAGE, PDF-RAISE10, PDF-SEG-DRAFT, PDF-SEG-IMAGE — unminted work of a held type is owed-after-calibration (C173 hold), not a plain gap; do not mint it until the hold releases.

| type | owed | minted | done | gaps | held gaps | dups | production by side |
|---|---|---|---|---|---|---|---|
| PDF-SEGMENT | 9 | 9 | 9 | 0 | 0 | 0 | pool 2, ravi 7 |
| PDF-SEG-CONTEXT | 51 | 51 | 51 | 0 | 0 | 0 | noema 1, pool 4, ravi 45 |
| PDF-SEG-DRAFT | 51 | 51 | 51 | 0 | 0 | 0 | ravi 48 |
| PDF-PANEL-IMAGE | 135 | 131 | 131 | 0 | 4 | 0 | noema 32, ravi 80 |
| PDF-SEG-IMAGE | 51 | 50 | 50 | 0 | 1 | 0 | noema 4, pool 1, ravi 38 |
| PDF-ASSEMBLE | 8 | 8 | 8 | 0 | 0 | 0 | pool 4 |
| ASSET-PLAN | 8 | 8 | 5 | 0 | 0 | 0 | pool 3 |
| OPS-LANE-WAKEUP | ? | 0 | 0 | 0 | 0 | 0 |  |
| PDF-FRESH-CHECK | 9 | 9 | 9 | 0 | 0 | 0 |  |
| PDF-LEGIBILITY | ? | 0 | 0 | 0 | 0 | 0 |  |
| PDF-RAISE10 | ? | 0 | 0 | 0 | 0 | 0 |  |

## Notes
- graduated types (star ledger job_types/_plan_jobs/star_ledger.json, 11 graduated): PDF-SEGMENT, PDF-SEG-CONTEXT, PDF-SEG-DRAFT, PDF-PANEL-IMAGE, PDF-SEG-IMAGE, PDF-ASSEMBLE, ASSET-PLAN, OPS-LANE-WAKEUP, PDF-FRESH-CHECK, PDF-LEGIBILITY, PDF-RAISE10
- unit-06: canonical segmentation plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
- unit-07: canonical segmentation plans/job_instances/PDF-SEGMENT-U7-pool-PROD/segments.json
- unit-08: canonical segmentation plans/job_instances/PDF-SEGMENT-U8-ravi-PROD/segments.json
- unit-09: canonical segmentation plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
- unit-10: canonical segmentation plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json
- unit-11: canonical segmentation plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json
- unit-12: canonical segmentation plans/job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json
- unit-13: canonical segmentation plans/job_instances/PDF-SEGMENT-U13-ravi-PROD/segments.json
- unit-14: canonical segmentation plans/job_instances/PDF-SEGMENT-U14-ravi-PROD/segments.json
- NO OWED RULE OPS-LANE-WAKEUP: graduated (star ledger) but coverage.py cannot derive its owed work yet; owed unknown, not zero — add a rule to CHAIN/compute
- NO OWED RULE PDF-LEGIBILITY: graduated (star ledger) but coverage.py cannot derive its owed work yet; owed unknown, not zero — add a rule to CHAIN/compute
- NO OWED RULE PDF-RAISE10: graduated (star ledger) but coverage.py cannot derive its owed work yet; owed unknown, not zero — add a rule to CHAIN/compute

## Gaps (0)

## owed-after-calibration (C173 hold) (5)
- PDF-SEG-IMAGE unit-07 S5 (draft DONE) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S5P10 (draft PDF-SEG-DRAFT-U7S5-ravi-REG48) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S5P11 (draft PDF-SEG-DRAFT-U7S5-ravi-REG48) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S5P12 (draft PDF-SEG-DRAFT-U7S5-ravi-REG48) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S5P13 (draft PDF-SEG-DRAFT-U7S5-ravi-REG48) — owed-after-calibration (C173 hold)

## Duplicates (0)
