---
id: N-623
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
updated: "2026-12-11 18:09 EST"
branch: muse/sz-jobs
---
# N-623 DOC audit review-triage proposal: oldest 20 done-unreviewed, by family

Read-only grep/ls of `ravi-fix/JOB*.md` only; no project code run. Oldest = earliest file mtime among `status: done-unreviewed` (475 such files of 519 JOB*.md). ARC-tag: pipeline-integrity (review queue for ARC-tagged observe rows). Per-beat content stays in origin JOBs; not re-claimed here.

## CLAIMS (3, 0 duplicates)
1. **Oldest-20 composition: W 13, CODE 5, SYNC 1, REVIEW 1.** W: N-109 B005, N-110 B006, N-111 B007, N-112 B008, N-114 B050, N-115 B051, N-116 B052, N-117 B053, N-121 B057, N-124 B060, N-128 B064, N-129 B065, N-131 B067 (`JOB-ctx-w-b*.md`, updated 15:24–15:27 EST). CODE: N-134 B050, N-135 B051, N-137 B053, N-138 B054, N-140 B056 (`JOB-ctx-code-b*.md`, 15:27–15:29). SYNC: N-113 ALL (`JOB-r021-r022-schema-claim.md`, 15:24). REVIEW: N-142 B049-B057 (`JOB-review-b049-057-w.md`, 15:32). All owner noema, reviewer ravi, none self-reviewed; front matter uses legacy `family:` (no `kind:`) in 20/20.
2. **Triage order proposal (4 batches, not 20 singles):** (a) REVIEW N-142 first — it already audits the B049–B057 W batch, so its verdict may retire/downgrade overlapping W N-114/N-115/N-116/N-117/N-121 and inform CODE N-134/N-135/N-137/N-138/N-140 before Ravi spends per-file review on them. (b) SYNC N-113 alone — schema/claim rules; check supersession by later schema/dashboard DOCs, retire if absorbed. (c) CODE 5 as one batch (B050/B051/B053/B054/B056). (d) W 13 split early B005–B008 (N-109–N-112, pre-primary-sync era, BLOCKED/absent markers present) vs mid B050–B067 (N-114–N-131) — early four are highest stale-risk.
3. **Supersession check before any verification:** later same-beat files exist for sampled beats (e.g. `JOB-ctx-w-b005-n489.md`, `JOB-ctx-w-b050-n510.md`, `JOB-ctx-code-b050-n310.md`, `JOB-ctx-w-b065-n558.md`), so Ravi review step 1 per file = retire-as-superseded vs still-load-bearing; only survivors get primary-citation + duplicate audit. Acceptance per batch: reviewer ravi (never owner), verified/wrong/duplicates recorded, plan_ready stays no until a survivor closes a gap or changes a decision. Gaps_closed=0; effective pending-review.

STATS: `N-623,ALL,DOC,18:08,18:09,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
