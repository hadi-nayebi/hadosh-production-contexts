---
id: N-701
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
---

# N-701 DOC — pending/blocked JOB*.md inventory (read-only grep, no project code run)

Scope: `hidden_files/ravi-fix/JOB*.md` frontmatter `status:` only. Total 600 files: done-unreviewed 556, done 29, done-partial-unreviewed 7, done-partial 3, pending 2, blocked 1, `?` 2. Pending/blocked = 3, listed below. Not self-reviewed; reviewer ravi.

## Pending / blocked (3)

| File | id | beat | status | Blocker (as stated in file) |
|---|---|---|---|---|
| JOB-VERIFY-ravi-zero.md | JOB-VERIFY-ravi-zero | ? | pending | Listen mix not produced: large pre-existing Ravi clips (e.g. B007, 1,405,564 B) exceed GitHub connector blob limit; strict patch + takes not yet live — Ravi must integrate / clips via Drive/local approved route; B027/B030 expanded wording not in film, needs time-insert decision. |
| JOB-nctx1-2-blocker.md | JOB-nctx1-2-blocker | ? | pending | Files absent on muse/sz-jobs head 0feb921: plans/playbooks/CTX.md, plans/CTX_JOBLIST.md, plans/context/B036.json, B037.json, B038.json, B055.json, DIRECTION.md — Ravi must sync 7 files or name correct branch/paths. |
| JOB-ctx-w-b088-n285.md | N-285 | B088 | blocked | Primary unreachable: `assets-intake/comment/` (cont-takes 87–89) and `review/spec.json` absent on this machine (only computer/glaze/oned present); sync either to unblock. |

## Claims (max 3)
1. Only 3/600 JOB files carry frontmatter status pending (2) or blocked (1); the rest are done/done-partial variants (595) or `?` (2) — so pending/blocked is not the bottleneck by count; unreviewed done work is (556 done-unreviewed).
2. All 3 blockers are external-input/integration blockers (Ravi integration/clip route, Ravi file sync, primary package sync), none is a Noema-executable step stated in-file.
3. Two of three lack a beat (`beat: ?`: JOB-VERIFY-ravi-zero, JOB-nctx1-2-blocker), so they cannot be dashboard-counted per-beat until frontmatter is fixed by owner/reviewer.

Gaps: `status: ?` files (2) not listed per task scope (pending/blocked only); body-text mentions of "blocked" in done files not counted — frontmatter is authoritative here. plan_ready: no. json_writes: 0.
