# GRADUATED COVERAGE — generated 2026-12-16T22:35:18Z by core/jobs/coverage.py (do not hand-edit)
# GRADUATED COVERAGE — generated 2026-12-16T22:36:17Z by core/jobs/coverage.py (do not hand-edit)

Hadi 2026-12-16 12:29 (D28): every graduated type's production minted once across both sides, never duplicated; either side claims.
Owed grows from DONE inputs only. dup = >1 live production instance on one unit of work.
Production holds (job_types/_plan_jobs/production_holds.json): PDF-ASSEMBLE, PDF-PANEL-IMAGE, PDF-SEG-DRAFT, PDF-SEG-IMAGE — unminted work of a held type is owed-after-calibration (C173 hold), not a plain gap; do not mint it until the hold releases.

| type | owed | minted | done | gaps | held gaps | dups | production by side |
|---|---|---|---|---|---|---|---|
| PDF-SEGMENT | 9 | 9 | 9 | 0 | 0 | 0 | ravi 7 |
| PDF-SEG-CONTEXT | 50 | 50 | 50 | 0 | 0 | 0 | noema 1, pool 1, ravi 45 |
| PDF-SEG-DRAFT | 50 | 50 | 50 | 0 | 0 | 0 | ravi 48 |
| PDF-PANEL-IMAGE | 131 | 121 | 121 | 0 | 10 | 0 | noema 32, ravi 80 |
| PDF-SEG-IMAGE | 50 | 47 | 47 | 0 | 3 | 0 | noema 4, ravi 38 |
| PDF-ASSEMBLE | 8 | 6 | 6 | 0 | 2 | 0 |  |
| ASSET-PLAN | 5 | 5 | 5 | 0 | 0 | 0 |  |

## Notes
- graduated types (star ledger job_types/_plan_jobs/star_ledger.json, 7 graduated): PDF-SEGMENT, PDF-SEG-CONTEXT, PDF-SEG-DRAFT, PDF-PANEL-IMAGE, PDF-SEG-IMAGE, PDF-ASSEMBLE, ASSET-PLAN
- unit-06: canonical segmentation plans/job_instances/PDF-SEGMENT-U6-noema/segments.json
- unit-07: canonical segmentation plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
- unit-08: canonical segmentation plans/job_instances/PDF-SEGMENT-U8-ravi-PROD/segments.json
- unit-09: canonical segmentation plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
- unit-10: canonical segmentation plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json
- unit-11: canonical segmentation plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json
- unit-12: canonical segmentation plans/job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json
- unit-13: canonical segmentation plans/job_instances/PDF-SEGMENT-U13-ravi-PROD/segments.json
- unit-14: canonical segmentation plans/job_instances/PDF-SEGMENT-U14-ravi-PROD/segments.json

## Gaps (0)

## owed-after-calibration (C173 hold) (15)
- PDF-ASSEMBLE unit-06  (every segment SEG-IMAGE DONE) — owed-after-calibration (C173 hold)
- PDF-SEG-IMAGE unit-07 S2 (draft DONE) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S2P3 (draft PDF-SEG-DRAFT-U7S2-ravi-PROD) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S2P4 (draft PDF-SEG-DRAFT-U7S2-ravi-PROD) — owed-after-calibration (C173 hold)
- PDF-SEG-IMAGE unit-07 S3 (draft DONE) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S3P5 (draft PDF-SEG-DRAFT-U7S3-ravi-PROD) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S3P6 (draft PDF-SEG-DRAFT-U7S3-ravi-PROD) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S3P7 (draft PDF-SEG-DRAFT-U7S3-ravi-PROD) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S3P8 (draft PDF-SEG-DRAFT-U7S3-ravi-PROD) — owed-after-calibration (C173 hold)
- PDF-SEG-IMAGE unit-07 S4 (draft DONE) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S4P9 (draft PDF-SEG-DRAFT-U7S4-ravi-PROD) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S4P10 (draft PDF-SEG-DRAFT-U7S4-ravi-PROD) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S4P11 (draft PDF-SEG-DRAFT-U7S4-ravi-PROD) — owed-after-calibration (C173 hold)
- PDF-PANEL-IMAGE unit-07 S4P12 (draft PDF-SEG-DRAFT-U7S4-ravi-PROD) — owed-after-calibration (C173 hold)
- PDF-ASSEMBLE unit-11  (every segment SEG-IMAGE DONE) — owed-after-calibration (C173 hold)

## Duplicates (0)
