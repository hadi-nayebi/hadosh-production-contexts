---
id: N-626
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
updated: "2026-12-11 18:11 EST"
branch: muse/sz-jobs
---
# N-626 DOC audit: 12-vs-13 arrows packet summary (OPEN, not resolved)

Read-only grep of `ravi-fix/JOB*.md` (533 files) only; no project code run; no OPEN item resolved. ARC-tag: ARC-13ARROW (local space always 13 arrows, labels may vary). This packet separates sub-issues for Ravi/Hadi ruling; it does not rule.

## CLAIMS (3, 0 duplicates)
1. **Census, updated:** literal `12-vs-13`/`12 vs 13` = 14 files / 19 lines, of which 1 file / 3 lines is the census itself (`JOB-doc-open-census-n608.md`, which reported 13/16). Excluding it, the underlying 13 files span B031 (N-248, N-526), B055 (critique, N-198), B069 (N-266), B072 (N-565), B076 (N-569), B078 (N-275, N-571), B079 (N-276, N-572), B084 (N-577), B085 (N-345). Repetition is mostly gap-label carry-forward in later docs, not 13 independent count disputes.
2. **Three distinct sub-issues are conflated under one label:** (a) *Boats:* `JOB-ctx-w-b055-primary-n198.md` claim 1 reports primary count resolved at 13 (`render.py:76` names list; mean of 13 projected tips), so the remaining boat defect is staged/JSON state — e.g. `JOB-ctx-code-b050-n310.md` claim 2: JSON has only 12 arrows/rays, cutter missing, violating ARC-13ARROW; B031 count still unverified (`JOB-arc-tag-b021-035-n234.md`: 12? 13? 14? at B035). (b) *Houses:* `JOB-ctx-w-b071-n268.md` claim 3 documents 12 homes + 1 mean = 13 shafts and warns not to invent a 13th home, while `JOB-ctx-w-b079-n276.md` claim 3 calls 12 house examples/twelve means a count trap distinct from the 13-arrow rule yet still carries the house count as unresolved. (c) *Later local views* (B072/B076/B078/B084/B085 docs above) carry only the gap label ("reconciliation undecided", "count pin 12 vs 13") with no counted tips/nodes in those lines.
3. **Ruling packet for Ravi (questions, not answers):** (i) Does 12-examples + 1-visibly-distinct-mean satisfy ARC-13ARROW for every house local view, or must there be 13 example arrows plus mean? (ii) Confirm boat fix = add missing cutter at B050 and compute mean-of-13-tips (not hard-code) at B055, then recount B031–B035 endpoint. (iii) For B078–B085 local views, require each PLAN/JSON to state its arrow count explicitly (13, with label count separate) rather than inheriting the gap label. Acceptance: Ravi counts nodes/tips in live JSON and player frames per beat; until then gaps_closed=0, plan_ready=no, effective pending-review, never self-review.

STATS: `N-626,ALL,DOC,18:10,18:11,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
