---
id: N-814
beat: ALL
kind: SYNC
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

# N-814 SYNC — verify shared commit 4be13cd contains N804–N812

## Context
Hadi 19:27–19:30: shared only, nothing private; every file in the shared
directory pushed to GitHub + HQ; local/private = FAIL. This job verifies
that the N804–N812 batch is actually in the shared commit, not only local.

## Method
- Local clone: `~/workspace/section-zero/sz-jobs` (branch `muse/sz-noema-ctx`,
  local HEAD `90641c2987ba74511b02fe4b2b21499d6c84323e`).
- `git ls-remote origin` → `refs/heads/muse/sz-noema-ctx` =
  `4be13cd9b19571125300b64c82a743a33ef3d102`.
- Fetched `origin muse/sz-noema-ctx` and listed the tree at that commit
  (`git ls-tree -r --name-only FETCH_HEAD`, filtered to n804–n812).
  No checkout/merge; working tree untouched.

## Claims (3)
1. Shared commit exists on GitHub: `4be13cd9b19571125300b64c82a743a33ef3d102`
   on `muse/sz-noema-ctx`, subject
   "N-SHARE observe/done-unreviewed: all 740 Noema job docs+patches shared (Hadi 19:27)".
   It was NOT in the local clone before fetch (local HEAD 90641c2) — shared
   state is ahead of/different from local, so local-only checking would FAIL.
2. All 9 files N804–N812 are present in the tree at 4be13cd (exact paths below).
3. Missing: none. 9/9 present, 0 missing.

## Present at 4be13cd (9/9)
- `section-zero/jobs/plans/jobs/noema-ravi-fix/JOB-code-combined-gate-n804.md`
- `section-zero/jobs/plans/jobs/noema-ravi-fix/JOB-code-b015-gate2-n805.md`
- `section-zero/jobs/plans/jobs/noema-ravi-fix/JOB-code-voice-gate-n806.md`
- `section-zero/jobs/plans/jobs/noema-ravi-fix/JOB-code-captions-gate2-n807.md`
- `section-zero/jobs/plans/jobs/noema-ravi-fix/JOB-code-orphan-gate2-n808.md`
- `section-zero/jobs/plans/jobs/noema-ravi-fix/JOB-code-broken-sample3-n809.md`
- `section-zero/jobs/plans/jobs/noema-ravi-fix/JOB-code-manifest-gate2-n810.md`
- `section-zero/jobs/plans/jobs/noema-ravi-fix/JOB-doc-hq-append-n811.md`
- `section-zero/jobs/plans/jobs/noema-ravi-fix/JOB-code-stats-n812.md`

## Missing
- None.

## Verdict
PASS on presence (unreviewed): N804–N812 are shared in 4be13cd, not
local-only. Content correctness not assessed here; reviewer: ravi.
verified: 0, plan_ready: no — this SYNC check itself still needs pushing
to the shared branch/HQ by the parent to count as shared.
