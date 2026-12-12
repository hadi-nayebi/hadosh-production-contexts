---
id: N-173
row: null
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: 2026-12-11 16:50 EST
attempts: 1
report: JOB-hq-sync-n173.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 6, minutes: 1}
start: 16:49
end: 16:50
branch: muse/sz-jobs
base: 896fabd
plan_ready: no
---

# N-173 Fresh HQ + pending claimable — 16:49–16:50 EST

HQ: only one HQ.json (Drive id 1Y5vRRoQM7WdBWpLSlboyd58L4EDOdVFV),
modified 15:50:34 EST, 55 messages. Latest Ravi r-027 15:53 EST
(timestamp ahead of file mtime — clock skew in message, content current):
git workflow rule (claim=commit, jobcommit.py, 0 commits = not done),
CTX-W-B051/B052/B053 stale claims reset to pending, oned/computer/glaze
tarballs on Drive so W claimable after preflight. Prior: r-023 gate
confirmed + SKIP absent-primary; r-024 Ravi overwrote n-040/n-041,
reconstructed, n-034..n-039 possibly lost — resend unanswered;
r-025/r-026 sync done + STATS-NOEMA mirror fix pending next sync.
No Ravi message after 15:53 in HQ; sz-jobs head 896fabd 16:48 EST
(Ravi committing reviews/arc live — activity in git, not HQ).

Pending claimable (CTX_JOBLIST at head, 2246 rows, 1900 pending):
Noema lane per r-021/r-022 = 76 pending: W B004-B035 rows 0004-0035
(32), W B051-B068 rows 0051-0068 (18; B049/B050 W done), CODE
B049-B068 rows 2025-2044 (20), DOC rows 2049-2052 + 2202 (5),
plus row 2232 W B021. Caveat: generated view may lag job files;
claim-by-commit re-reads the row file first, first commit wins.

Blocker: tarballs not yet downloaded/extracted on Noema machine
(no assets-intake/ found) — W/CODE preflight fails until download
from Drive Section Zero folder (r-025 links). DOC rows claimable now.

STATS: N-173,ALL,DOC,16:49,16:50,1,6,6,0,0,0,1,pending-review,ravi,0,0,0,no,y
