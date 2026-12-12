---
id: N-392
row: DOC-CRIT-GATE
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:31 EST"
attempts: 1
report: JOB-doc-crit-gate-n392.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:29"
end: "17:31"
branch: muse/sz-jobs
plan_ready: no
blockers: [ravi-ruling-on-n387-amendments, ravi-review-queue]
---

# N-392 DOC critique of N-387 gate-split proposal (read-only grep/read, no code run)

ARC: ALL — gate-schema critique, no beat/ARC step claimed. Verdict: split direction correct (N-379: 0 yes is structural), proposal as written not yet safe to adopt. Sources: `JOB-doc-gate-split-n387.md`, `JOB-doc-planready-n379.md`, `JOB-doc-retired-n376.md`, `JOB-doc-stats-backfill-n386.md`, frontmatter grep of `JOB-*.md` in this directory (counts drift as parallel workers land).

3 load-bearing claims:
1. **`job_done` duplicates `status:` and its backfill launders partial/skip work into "done".** Frontmatter already carries the worker-settable signal: grep shows `done-unreviewed` 250, `done` 29, `done-partial` 3, `done-partial-unreviewed` 7, `blocked` 1, `pending` 2, `?` 2 — and SKIP is encoded in titles/body, not status (N-375 via N-387's own sources). N-387 claim 2 maps `done-unreviewed → job_done: yes` wholesale, so a SKIP or fake-effective restatement (cf. B049–B057 audit, effective 0/9) counts identical to a gap-closing job; the new "real progress signal" would reward volume, exactly the failure mode Hadi flagged. Also undefined: `job_done: yes` with non-empty `blockers:` ("required when not yes-and-clear") — is that legal, and does dashboard count it? Fix: don't add a field, rename/normalise `status:` values (`done|partial|blocked|skip|pending`, all `-unreviewed` until Ravi signs) and report done only alongside `gaps_closed`/`effective`; or if `job_done` stays, `yes` must require `blockers: []` OR enumerated blockers explicitly marked non-binding for this pass.
2. **`beat_plan_ready` is a beat-level fact stored per-job, with no aggregation rule — one signed job can flip a beat whose siblings are blocked.** Beats carry ~5 JOBs each (grep: B060–B067 ×5), plus 23 `beat: ALL` and 19 `beat: ?` rows that belong to no beat denominator at all. N-387's rule (`blockers: []` AND `review.ok>0, wrong=0`) is evaluated on a single file: a signed W job with empty blockers makes the beat "plan-ready" while its CODE job still lacks primary/C-frames (N-379 claim 2 blockers are cross-family). `review.ok` also counts sourced claims, not a sign-off boolean — ok>0 with other claims unreviewed is not "reviewer signed". Fix: `beat_plan_ready` lives in one beat ledger (or is computed, never hand-written) as AND across required families for that beat, each family signed with `wrong=0` and no open blockers; ALL/? rows excluded by rule, not by omission. Without this, the split replaces one structural 0 with a gameable >0.
3. **Migration is not mechanical, and `n/a` denominator exclusion invites reclassification gaming.** Only 4 JOBs carry `blockers:` frontmatter (N-387 said 3; drift proves counts move under parallel appends), so "copy existing Gaps blockers" means re-judging ~270 prose Gaps lines into enumerated lists — the opposite of script-checkable, and whoever backfills decides what counts as a blocker. Retired/cut is likewise contested, not a lookup: B069/B070 closure-vs-restore is an open Ravi/Hadi ruling (N-376 claim 2), so `beat_plan_ready: n/a` backfill would pre-decide it. Appending a trailing STATS column while 137 rows are missing and N-113 collides (N-386) also bakes the new field into a ledger whose completeness is unproven. Falsifier in N-387 claim 3 is weak: with 237 pending-review there are almost no "already-reviewed rows" to batch-sign, so staying at 0 proves nothing new. Fix: sequence it — (a) Ravi rules retired/phantom list + blocker vocabulary first, (b) backfill `blockers:` only on beats near sign-off, `blockers: [unenumerated]` elsewhere (honest, script-checkable), (c) add STATS column only after N-386 backfill reconciles, (d) falsifier = first 9 beats Ravi signs: if none reaches `beat_plan_ready: yes`, name the single binding blocker per beat in HQ.

Gaps: Ravi ruling on amendments 1–3 before adopting N-387, retired/phantom list, blocker vocabulary, beat-ledger ownership — OPEN, none closable by this DOC pass. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-392,ALL,DOC,17:29,17:31,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
