---
id: N-617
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
updated: "2026-12-11 18:10 EST"
branch: muse/sz-jobs
---
# N-617 DOC audit: ARC sourced-tag recount update (read-only grep JOB*.md, no project code run)

Snapshot 18:09 EST, N=523 `JOB*.md` in ravi-fix/ (526 by write time — parallel workers landing; counts below are the frozen 523 partition, rerun to refresh). Update of N-513 census (N=412, 17:49 EST), same definitions: **tag** = `ARC-<n>`/`arc:`/`arc_tag:`/`arc_step:`/`ARC-TAG` (case-insensitive, so `ARC:` counts); **sourced** = same file also cites `HADI_ARC…`, `src: hadi-chat … ARC…`, `arc_src:`, `(sourced … ARC`, or N-234/235/236. Partition checks: 302 tagged + 128 no ARC mention + 93 ARC-mentioned-no-tag = 523.

## Claims (3, 0 duplicates)
1. **Sourced-tag share fell despite absolute growth: 112/523 (21.4%) vs N-513's 97/412 (23.5%).** +15 sourced files against +111 corpus files — new jobs are adding unsourced/no-tag docs faster than sourced ones, so PLAN still cannot trust ARC coverage from job docs alone; the sourced standard remains minority practice and is diluting.
2. **Invented-risk grew: 190/523 (36.3%) carry a tag with no ARC source citation in-file** (N-513: 125 pure + 11 mixed = 136/412, 33.0%). Split honestly: 41 of the 190 explicitly say not-asserted/absent/unsourced (e.g. `ARC: not asserted — no ARC tag sourced in files read; none faked`, JOB-ctx-w-b009-n498) — those are honest-none wearing a tag-shaped line, and only 10 files use the exact `ARC: not asserted` form. The remaining **149/523 (28.5%) assert a tag silently** (e.g. JOB-ctx-code-b004-n443 ARC-1/ARC-2 boundary, still uncited since N-513 named it) — these need a `src: hadi-chat … ARC-<n>` line or the tag struck before use; not proof invented, but unverifiable from the working-memory unit itself.
3. **No-usable-tag barely moved and total unverifiable worsened: 221/523 (42.3%)** = 128 (24.5%) no ARC mention at all + 93 (17.8%) ARC mentioned without a step tag (N-513: 179/412, 43.4% = 130 + 46 + 3 explicit-none). No-mention actually fell 130→128 while corpus grew, but mention-without-tag doubled 46→93. Combined, **411/523 (78.6%) cannot show a sourced ARC step** vs 315/412 (76.5%) at N-513 — GAP vs untagged remains indistinguishable, and backfill (one sourced ARC line or explicit `arc: none/GAP` per doc, conflicts OPEN) is falling behind job production, not catching up.

gaps_closed=0, duplicates=0, plan_ready=no, json_writes=0, reviewer=ravi pending-review, never self-review.
STATS: `N-617,ALL,DOC,18:08,18:10,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
