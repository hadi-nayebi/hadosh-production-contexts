---
id: N-899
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

# N-899 CODE voice inventory grep (doc references only)

Context: read `JOB-doc-raviasks-n889.md` — whole-film per-clip
voice inventory is still a Ravi ask; without that denominator
"zero non-Ravi" is unprovable. This job only inventories `.wav`
names referenced in job docs. It is NOT a player audit, NOT a
per-clip voice-identity audit, and proves nothing about what
plays. Ravi-only still FAIL/unverified; one non-Ravi clip =
hard FAIL, unknown is not zero. No git, no self-review.

## Method (exact, reproducible)

In `noema-ravi-fix/` (795 `JOB*.md` files):

    grep -hoE '[A-Za-z0-9_-]+\.wav' JOB*.md | sort -u
    grep -hoE '[A-Za-z0-9_-]+\.wav' JOB*.md | wc -l

Basename pattern only (paths stripped by the pattern). Counts
include range/placeholder fragments the pattern captures
(e.g. `-17.wav`, `05_ravi.wav`, `_ravi.wav`, `B0xx_ravi.wav`),
so distinct count is a doc-reference count, not a clip count.

## Claim 1 — Distinct referenced wav names

- Distinct wav names: **147**
- Total wav references: **392**
- Files containing a wav reference: **203** of 795 `JOB*.md`

## Claim 2 — Ravi-named share

- Distinct names containing `_ravi`: **34** of 147
- Total references containing `_ravi`: **94** of 392
- Distinct names NOT containing `_ravi`: **113** of 147

Non-`_ravi` does not prove non-Ravi voice (e.g. placeholder-ravi
paths, SFX, source takes), and `_ravi` in a doc does not prove
the file exists or plays. Name inventory only.

## Claim 3 — Non-ravi names (first 20, sorted)

`-17.wav`, `053.wav`, `090.wav`, `092.wav`, `098.wav`,
`103.wav`, `30.wav`, `38.wav`, `39-pair.wav`, `51.wav`,
`52.wav`, `62.wav`, `68.wav`, `70.wav`, `85.wav`, `86.wav`,
`90.wav`, `91.wav`, `92.wav`, `93.wav`

(20 of 113 shown; remainder omitted per task cap.)

Verdict: doc-reference inventory only, NOT player audit.
Ravi-only still FAIL/unverified, verified 0, gaps_closed 0,
plan_ready no. Resume only per N-889: Ravi supplies whole-film
clip inventory + missing wavs, then atomic apply + full
per-clip player audit (reviewer != owner), Hadi listen final.
