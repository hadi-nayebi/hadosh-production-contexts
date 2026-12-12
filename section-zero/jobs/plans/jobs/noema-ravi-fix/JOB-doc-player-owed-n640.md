---
id: N-640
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
updated: "2026-12-11 18:12 EST"
branch: muse/sz-jobs
---
# N-640 DOC audit: player-verify owed census

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run, no player opened. Snapshot during concurrent writes. ARC-tag: pipeline-integrity / player-verify. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Owed surface is large.** 537 JOB files → 190 mention `player` → 119 match an owed-pattern union (`player…owed`/`owed…player`/`listen…owed`, `player frames`, `not frame-verified`, `no code/player`, `player verify owed`, `verify in player`, `player…unverified`). That is 22% of all jobs / 63% of player-mentioning jobs carrying an unresolved player-verify marker in text.
2. **Breakdown (overlapping, do not sum).** `player frames` 74 files, `not frame-verified` 38, `No code/player` 35, `player…owed` 24, `player…unverified` 16, `in-player` 11, `player check` 11, `listen…owed` 8, `player verify` 8, `verify in player` 8. Explicit-owed union alone = 26 files; text-only union (`not frame-verified` ∪ `no code/player`) = 52 files. So the debt is mostly frame/picture verification, secondarily listen/voice-in-player.
3. **No census hit is a pass.** These markers assert verification still owed / not done / text-only; none of the 119, by this grep, evidences eyes/ears in player. Until integrator/Ravi closes them in player and flips review, plan_ready stays no and film-level PASS cannot be claimed from documents — the owed list must be worked in player, not re-documented.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-640,ALL,DOC,18:12,18:12,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
