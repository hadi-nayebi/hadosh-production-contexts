# EXPERIENCE-0140

consumer-check: python3 plans/core/jobs/lessons.py --experience --since 2026-12-17T04:38:00Z
# EXPERIENCE by type since 2026-12-17T04:38:00+00:00 (core/jobs/lessons.py --experience)

Runs = reviewed lane runs of that type; findings = type-level problems raised from runs (lane plumbing excluded).

| type | upgrade | minor | later-feature | none | unknown | not-accepted | findings upgrade | findings minor | findings later | findings unknown |
|---|---|---|---|---|---|---|---|---|---|---|
| ASSET-ADOPT | 0 | 0 | 0 | 2 | 1 | 1 | 0 | 0 | 0 | 1 |
| OPS-LANE-RESPOND | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| OPS-LANE-WAKEUP | 0 | 0 | 0 | 2 | 2 | 6 | 0 | 0 | 0 | 2 |
| PDF-ASSEMBLE | 1 | 0 | 0 | 0 | 2 | 1 | 2 | 0 | 0 | 4 |
| PDF-FRESH-CHECK | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 1 |
| PDF-LEGIBILITY | 0 | 0 | 0 | 8 | 4 | 0 | 0 | 0 | 0 | 2 |
| PDF-PANEL-IMAGE | 0 | 0 | 0 | 7 | 4 | 0 | 0 | 0 | 0 | 3 |
| PDF-SEG-CONTEXT | 0 | 0 | 0 | 7 | 1 | 0 | 0 | 0 | 0 | 1 |
| PDF-SEG-DRAFT | 0 | 0 | 0 | 14 | 2 | 1 | 0 | 0 | 0 | 1 |
| PDF-SEGMENT | 0 | 0 | 0 | 6 | 1 | 0 | 0 | 0 | 0 | 1 |
| **total** | 1 | 0 | 0 | 48 | 17 | 9 | 2 | 0 | 0 | 17 |


selftests: lesson_exit_check 38/38 (15 new experience plants), lessons.py 13/13 (3 new); 33 real responses since 01:00 still pass (pre-cutover).
