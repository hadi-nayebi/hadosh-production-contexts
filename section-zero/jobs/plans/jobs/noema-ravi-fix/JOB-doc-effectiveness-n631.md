---
id: N-631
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
updated: "2026-12-11 18:11 EST"
branch: muse/sz-jobs
---
# N-631 DOC audit: effectiveness gate recount (primary citation + gap/decision + reviewer!=owner)

Read-only grep of `JOB*.md` in ravi-fix/ only; no project code run. Snapshot during live concurrent writes (535 files at final count; corpus growing, so treat as snapshot not ledger). ARC-tag: pipeline-integrity. Gate = effective only if ALL of: (1) primary citation, (2) gap closed OR decision changed, (3) reviewer!=owner AND actually reviewed (not pending-review). Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Gate funnel collapses to 0 proven-effective.** 535 JOB files → 371 mention `primary` (mention ≠ citation; includes absence/exclusion checks and audits quoting the word, so this is an upper bound) → 30 with `gaps_closed`/`decision_changed` >0 anywhere in file → 28 in both sets → **0** after removing `pending-review` files. Every candidate that clears legs 1+2 still awaits Ravi review, so proven-effective = 0/535, not 28.
2. **Leg 2 is the binding constraint, and it is self-asserted.** Only 12 files carry frontmatter `gaps_closed: 1` (all JOB-ctx-w-*); `decision_changed` >0 in 0 files; the other 18 gap/decision hits are body mentions, including audits (e.g. N-425, N-612) quoting counts rather than closing a gap. Frontmatter `gaps_closed: 0` dominates (122 clean + variants). So even before review, ≤12/535 (2.2%) claim a closed gap and none claim a changed decision in machine-readable form.
3. **Leg 3 is named everywhere, satisfied nowhere as sign-off.** `reviewer: ravi` in 535/535, `owner: noema` in 524 — reviewer!=owner on paper universally — but 496 files contain `pending-review`, 491 are `status: done-unreviewed`, `plan_ready: yes` = 0, and the 10 `effective: yes` files are old owner:noema/status:done jobs with no reviewer frontmatter line, i.e. self-asserted, not Ravi-signed. Naming a reviewer is not review; until Ravi flips verified/effective, TLDR must report effective=0 proven / 28 candidates pending, plan_ready 0.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-631,ALL,DOC,18:10,18:11,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
