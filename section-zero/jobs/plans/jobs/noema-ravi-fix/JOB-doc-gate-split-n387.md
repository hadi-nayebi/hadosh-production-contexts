---
id: N-387
row: DOC-GATE-SPLIT
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:30 EST"
attempts: 1
report: JOB-doc-gate-split-n387.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:28"
end: "17:30"
branch: muse/sz-jobs
plan_ready: no
blockers: [ravi-approval-of-split, ravi-review-queue]
---

# N-387 DOC plan_ready gate split proposal — from N-379 (read-only grep/read)

ARC: ALL — gate-schema proposal, no beat/ARC step claimed. Source: `JOB-doc-planready-n379.md` (214/276 `plan_ready=no`, 0 yes; STATS 68 no / 89 `?` / 0 yes; 237 pending-review) + grep of frontmatter in this directory (only ~80 JOBs carry a `plan_ready:` line, 3 carry `blockers:`, one states the rule verbatim: "yes only if blockers: [] and reviewer signed"). No code/player run.

3 load-bearing claims:
1. **Split one impossible field into two settable ones.** Replace frontmatter `plan_ready` with (a) `job_done: yes|blocked|skip` — worker-settable, means this job's assigned pass finished, with enumerated `blockers: [...]` required when not `yes`-and-clear; and (b) `beat_plan_ready: yes|no|n/a` — reviewer-only, `yes` iff `blockers: []` AND reviewer signed (`review.ok>0, wrong=0`), `n/a` for retired/cut beats (excluded from denominator, fixing N-379's pollution). Workers never write `beat_plan_ready` beyond `no`; that preserves never-self-review while making `job_done` a real progress signal the same day work lands.
2. **Migration is mechanical, no re-judging.** Backfill rule, script-checkable per r-022: `status: done-unreviewed` → `job_done: yes, beat_plan_ready: no`; `blocked/skip` statuses → `job_done: blocked|skip` with existing Gaps blockers copied into `blockers: [...]`; retired/cut → `beat_plan_ready: n/a`; missing field = schema error, killing the 89 `?` in STATS. STATS keeps the legacy `plan_ready` column (= `beat_plan_ready`) for dashboard compatibility and appends `job_done` as a new trailing column; dashboard then reports three honest numbers — jobs done, beats plan-ready, beats n/a — instead of one structural 0.
3. **Decision owed by Ravi, with falsifier.** Approve/reject (i) field names `job_done`/`beat_plan_ready`, (ii) `n/a` denominator exclusion, (iii) trailing STATS column. If approved, first batch-sign of already-reviewed rows should move `beat_plan_ready` off 0 only where `blockers: []` truly holds; if it stays 0 after sign-off, the blocker lists (primary sync, placed Ravi onsets, authoritative copy/clock, C/player frames per N-379) are the binding constraint and observe volume should shift to those unblockers. If rejected, keep single field but state plainly in TLDRs that 0 is structural until Ravi signs — do not report it as quality.

Gaps: Ravi approval of split + review/sign-off queue, `blockers:` backfill on ~273 JOBs lacking it — OPEN, none closable by this DOC pass. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-387,ALL,DOC,17:28,17:30,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
