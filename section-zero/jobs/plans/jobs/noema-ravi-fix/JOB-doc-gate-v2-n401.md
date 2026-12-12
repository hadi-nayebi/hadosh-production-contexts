---
id: N-401
row: DOC-GATE-V2
beat: ALL
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:32 EST"
attempts: 1
report: JOB-doc-gate-v2-n401.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:30"
end: "17:32"
branch: muse/sz-jobs
plan_ready: no
blockers: [ravi-ruling-on-gate-v2, retired-phantom-list, blocker-vocabulary, stats-backfill-n386]
---

# N-401 DOC amended gate v2 — N-387 as fixed by N-392 critique (read-only grep/read, no code run)

ARC: ALL — gate-schema amendment, no beat/ARC step claimed. Supersedes N-387 proposal text where they conflict; adopts all three N-392 amendments. Sources: `JOB-doc-crit-gate-n392.md`, `JOB-doc-gate-split-n387.md`, frontmatter grep of `JOB-*.md` in this directory (drifted again since N-392: `done-unreviewed` 259, `done` 29, `done-partial-unreviewed` 7, `done-partial` 3; `beat: ALL` 29, `beat: ?` 19; B060–B067 still ×5 JOBs each).

3 load-bearing claims:
1. **No `job_done` field — normalise `status:` instead (fixes N-392 #1).** N-387's `job_done` duplicated `status:` and its `done-unreviewed → yes` backfill laundered SKIP/partial/fake-effective work into "done". V2: closed status vocabulary `done|partial|blocked|skip|pending`, each carrying `-unreviewed` until Ravi signs (sign-off drops the suffix; workers never drop it). SKIP becomes an explicit status, not title/body prose. Legal-combination rule, script-checkable: `done*` requires `blockers: []` or blockers each marked non-binding for this pass (e.g. `ravi-review-queue`); any binding blocker forces `partial|blocked`. Dashboard/TLDR never report a bare done count — done is reported only alongside `gaps_closed` and `effective`, so volume alone cannot read as progress (B049–B057 lesson, effective 0/9).
2. **`beat_plan_ready` is computed in one beat ledger, never hand-written per job (fixes N-392 #2).** A beat is plan-ready iff AND across its required families: every required-family job for that beat is Ravi-signed with `wrong=0`, all sourced claims dispositioned (`ok+wrong = sourced_items`, so `ok>0` alone is not a sign-off), and no open binding blockers. One signed W job cannot flip a beat whose CODE sibling lacks primary/C-frames. `beat: ALL`, `beat: ?`, and range rows (e.g. B049-B109) are excluded from beat denominators by rule. Workers write nothing toward this field; it is derived, so it cannot be gamed file-by-file, and never-self-review is structural (reviewer ≠ owner required for sign-off).
3. **Sequenced migration, no pre-decisions (fixes N-392 #3).** Order: (a) Ravi rules first on the retired/phantom list (B069/B070 closure-vs-restore stays OPEN until then — no `n/a` backfill pre-decides it) and on blocker vocabulary; (b) `blockers: [unenumerated]` as the honest script-checkable default everywhere, real enumeration backfilled only on beats near sign-off — no re-judging ~270 prose Gaps lines in bulk; (c) no new STATS column until N-386 backfill reconciles (137 rows missing, N-113 collision per N-392); legacy `plan_ready` column stays `no` meanwhile and TLDRs state 0 is structural, not quality; (d) falsifier: first 9 beats Ravi signs — if none reaches `beat_plan_ready: yes`, HQ names the single binding blocker per beat and observe volume shifts to those unblockers.

Gaps: Ravi ruling on v2 (status vocabulary, ledger ownership/required-family list per beat, retired/phantom list, blocker vocabulary) — OPEN, none closable by this DOC pass. plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-401,ALL,DOC,17:30,17:32,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
