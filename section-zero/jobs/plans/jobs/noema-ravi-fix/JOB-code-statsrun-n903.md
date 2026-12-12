---
id: N-903
beat: ALL
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-903 CODE stats recompute

Self-count: EXCLUDES this file (`JOB-code-statsrun-n903.md`), which did not exist at scan time. Including it on this snapshot would make total 798, `done-unreviewed` 754, and `CODE` 127, with all sums and `plan_ready: yes` unchanged.

| metric | value |
|---|---:|
| total JOB*.md | 797 |
| status: done-unreviewed | 753 |
| status: done | 29 |
| status: done-partial-unreviewed | 7 |
| status: done-partial | 3 |
| status: pending | 2 |
| status: ? | 2 |
| status: blocked | 1 |
| sum verified (present in 171) | 0 |
| sum wrong (present in 171) | 0 |
| sum duplicates (present in 403) | 4 |
| sum gaps_closed (present in 403) | 12 |
| plan_ready: yes (present in 546) | 0 |
| kind: <missing> | 375 |
| kind: DOC | 151 |
| kind: CODE | 126 |
| kind: W | 107 |
| kind: REVIEW | 29 |
| kind: SYNC | 9 |

Method: read-only Python glob `JOB*.md` in this directory; parsed only top-level (unindented) keys in the leading `---` frontmatter block of each file; counted `status`/`kind` verbatim (`<missing>` when absent), summed numeric top-level `verified`/`wrong`/`duplicates`/`gaps_closed` (0 non-numeric values among present fields), and counted `plan_ready` values `yes`/`true`. Nested keys (e.g. under `review:`) were not counted. Directory was live (concurrent workers), so this is a snapshot at scan time.
