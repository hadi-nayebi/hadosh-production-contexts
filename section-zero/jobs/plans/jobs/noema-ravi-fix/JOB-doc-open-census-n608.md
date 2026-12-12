---
id: N-608
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:07 EST"
branch: muse/sz-jobs
---
# OPEN-items census across JOB docs (N-608)

Read-only grep of 510 `JOB*.md` in ravi-fix/; no project code run; no OPEN item resolved. Tight literal patterns (broad mentions excluded: e.g. any "13 arrows" or any "ending" would overcount). 123/510 files contain `OPEN` at all.

| topic | pattern | files | lines |
|---|---|---:|---:|
| ending | ending choice / stay-inside vs …ending / locked…ending / ARC-16…ending / alternate ending | 51 | 63 |
| B047 ordering | canonical ordering / B047…ordering / perpendicular…displaced | 1 | 3 |
| 12-vs-13 arrows | literal `12-vs-13`/`12 vs 13` | 13 | 16 |
| history/age | history/age / age-vs-History / plaque-history…age / "History"…"age" | 13 | 14 |

CLAIMS (3, 0 duplicates):
1. Ending is the most-repeated OPEN item by far (51 files/63 lines vs ≤13 files for each other topic) but the distinct phrasings collapse to one decision family — stay-inside (ARC-16) vs locked river/bank ending, plus ending choice/B108c ratification for Hadi/Ravi (e.g. JOB-ctx-w-b108-n601, JOB-direction-arc-story-map-n215, JOB-doc-ending-map-n488). Repetition ≠ 51 decisions; census counts mentions, not rulings owed.
2. B047 ordering is documented in exactly 1 file (JOB-ctx-w-b047-n542, 3 lines: perpendicular content displaced after computer entry, canonical ordering/numbering ruling owed); earlier B047 docs (N-264 W, N-486 CODE) do not state the ordering conflict — single point of failure if that doc is missed.
3. 12-vs-13 (13 files/16 lines: B031, B055, B069, B072, B076, B078, B079, B084, B085 docs) and history/age (13 files/14 lines, concentrated B057: plaque "History" vs spoken "age", age-vs-History decision in JOB-ctx-w-b057-n550/JOB-ctx-code-b057) are both still carried as OPEN/undecided in the latest docs mentioning them; neither shows a resolution line in this grep.

GAPS: all four topics remain OPEN for Hadi/Ravi — ending choice, B047 canonical ordering, 12-vs-13 reconciliation, history/age (re-take vs age plaque). None resolved or closable by census. gaps_closed=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: N-608,ALL,DOC,18:07,18:09,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y
