---
id: N-513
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
updated: 2026-12-11T17:49-05:00
branch: muse/sz-jobs
---

# N-513 DOC ARC-tag census — ravi-fix JOB*.md

Read-only grep census, snapshot 2026-12-11 17:49 EST, N=412 `JOB*.md` in
ravi-fix/ (count rising under concurrent workers; rerun method to refresh).
No project code run. Definitions: **tag** = `ARC-<n>` / `arc:` / `arc_tag:` /
`arc_step:` / `ARC-TAG`; **sourced** = same file also cites `HADI_ARC…`,
`src: hadi-chat … ARC…`, `arc_src:`, `(sourced … ARC`, or per N-234/235/236
arc-tag jobs. **Invented-risk** = tag asserted with no such citation in file
(not proof invented — may be sourced elsewhere, but unverifiable from the job
doc itself, which is the working-memory unit).

## Claims (max 3, duplicates 0)

1. **Only 97/412 (23.5%) carry a sourced ARC tag** (e.g. N-234/235/236
   arc-tag jobs; JOB-ctx-code-b003/b008/b013/b015/b018). The sourced-tag
   standard is the minority practice, so PLAN cannot trust ARC coverage
   from job docs alone.
2. **125/412 (30.3%) assert an ARC tag with no ARC source citation in-file
   = invented-risk** (e.g. JOB-ctx-code-b004-n443 ARC-1/2 boundary,
   b012-n451 `ARC-TAG: ARC-2`), plus 11/412 (2.7%) mixed files that assert
   a tag while also saying it is absent/unsourced/not asserted
   (e.g. b014-n453 "ARC tag itself absent from sources"). These need a
   `src: hadi-chat … ARC-<n>` line added or the tag struck before use.
3. **179/412 (43.4%) carry no usable tag:** 130 (31.6%) no ARC mention at
   all, 46 (11.2%) ARC mentioned without a step tag, 3 (0.7%) explicitly
   no-tag/none-assigned (honest none). Combined with claim 2, 315/412
   (76.5%) cannot show a sourced ARC step — a beat serving no ARC step is
   a GAP, but here GAP vs untagged is indistinguishable from the docs.

Fix (proposal, not executed): backfill one sourced ARC line per job doc or
explicit `arc: none/GAP`; conflicts stay OPEN, never worker-resolved.
plan_ready: no, gaps_closed: 0, json_writes: 0. Never self-reviewed;
reviewer ravi, pending-review.

STATS: `N-513,ALL,DOC,17:49,17:50,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,ravi-fix JOB*.md ARC census N=412 snapshot`
