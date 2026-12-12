---
id: N-706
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
# N-706 DOC: git claim-commit approval packet — exact words Hadi must say and what unblocks

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run, no git run. Never self-review; reviewer ravi, pending-review.

## Exact words for Hadi to say

> **approve git commits**

Unambiguous long form (same approval, scoped): "Approve running git and `plans/context/jobcommit.py` inside `~/workspace/section-zero/sz-jobs` to make claim commits on `muse/sz-jobs`."

## Claims (max 3)
1. **The blocker is a runtime execution-risk check, not GitHub authorization.** The `muse/sz-jobs` clone succeeded and rows 0051–0068 (CTX-W-B051…B068) were `status: pending`, `owner: noema`, claimable — but the clone result failed the execution-risk check, so git/`jobcommit.py` must not run inside it until Hadi explicitly approves; 0 claim commits were made and by r-027/GIT_WORKFLOW rule 4 the jobs are NOT claimed (`JOB-clone-sz-jobs-n209.md:26-29`). N-687 lists this as open decision Q8, "process approval" (`JOB-doc-hadi-decisions-n687.md:30`), and N-380 still records "claim commits still blocked (r-029)" (`JOB-doc-hq-reconcile-n380.md:29`).
2. **What the approval unblocks — claim-by-commit only.** On approval: pull before each claim, then one commit per row file `plans/jobs/ctx/<row>.md`, message `<JOB-ID> observe/claimed: claim`, trailers `job:` / `author-agent: noema`, first commit wins, never force-push, never touch the live branch (`JOB-clone-sz-jobs-n209.md:27,29`). That converts local done-unreviewed work into formally claimed rows in the shared ledger instead of unclaimed local files.
3. **What it does NOT unblock.** It does not grant Ravi review (verified_ok stays 0, plan_ready stays no until Ravi reviews — `JOB-doc-hq-reconcile-n380.md:29`), does not authorize pushing `muse/section-zero-polish` or force-pushing, and the connector-file-update alternative remains rejected because it triggers approval cards (`JOB-clone-sz-jobs-n209.md:30`). Caveat: row numbers/pending state are as of N-209 (16:56 EST); re-pull and re-check each row's status before claiming, since first-commit-wins means some rows may since have been claimed by Ravi.

gaps_closed=0, duplicates=0, plan_ready=no, json_writes=0, effective=pending-review. Decision for Hadi: say the exact words above (or decline); decision for Ravi: review this packet.
