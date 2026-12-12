---
id: N-900
beat: ALL
kind: CODE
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

# N-900 CODE captions inventory (grep)

Source ask: `JOB-doc-captionsasks-n891.md` (N-891). Inventory
only — no patch applied, no captions enabled, no gate closed.
`verified:0, gaps_closed:0, plan_ready:no` pending Ravi review.
No self-review (reviewer: ravi).

## Method

Snapshot taken 2026-12-11 ~20:24 EST, before this file existed,
so N-900 itself is excluded from every count below.

- Denominator: `ls JOB*.md | wc -l` in
  `section-zero/jobs/plans/jobs/noema-ravi-fix/`
- Caption-mentioning files: `grep -il 'caption' JOB*.md`
- Total caption mentions: `grep -io 'caption' JOB*.md | wc -l`
- Absent/missing/not-wired files: case-insensitive proximity
  grep, `caption` within 80 chars (no sentence break) of
  `absent|missing|not wired|not-wired|unwired`, either order:
  `grep -ilE 'caption[^.]{0,80}(absent|missing|not wired|not-wired|unwired)|(absent|missing|not wired|not-wired|unwired)[^.]{0,80}caption' JOB*.md`

Caveat: proximity grep is a lexical inventory, not a semantic
audit — a hit can be quoting/negating the absent claim, and a
file saying captions are absent in other words (e.g.
`enabled:false`, "no captions") is missed. Counts are exact
for the stated patterns only.

## Counts (exact, pre-N-900 snapshot)

- Total `JOB*.md` files: **795**
- Files mentioning `caption`: **127** (16.0% of 795)
- Total `caption` mentions across those files: **735**
- Files saying captions absent/missing/not wired (proximity
  pattern above): **21** (16.5% of the 127 caption files)
  - Sub-counts (overlapping, sum > 21): `absent` 10,
    `missing` 7, `unwired` 9, `not wired` 1, `not-wired` 1.

## Claims (3)

1. **Captions are a large, repeated topic, not a settled one.**
   127/795 job files mention captions (735 mentions), yet
   21 of them still describe captions as absent, missing, or
   not wired under the stated pattern — volume has not closed
   the wiring question.

2. **This inventory closes nothing.** It adds one count, not
   evidence: no player check, no root read, no ear/ASR, no
   validator run. `gaps_closed:0, plan_ready:no` stands;
   captions remain not enabled on this evidence.

3. **Blocker: rulings (a)-(d) still Ravi/Hadi.** Per N-891,
   still owed: (a) render source `written.caption` vs
   `written.narration` + placed-take match, (b) `split_rule`
   beat-level vs per-clip + ear/ASR coverage, (c) player
   reads root `captions` + disabled key truly inert +
   current root hash, (d) style/default on-off + Hadi listen
   before enable. Until ruled and G1-G4 pass with evidence,
   `enabled:false` holds.

## Next step

Ravi rules (a)-(d) (+ G1 authorize/waive) in HQ; then CODE
applies verbatim-disabled against current root hash. No
further inventory/review-of-review of captions meanwhile.
