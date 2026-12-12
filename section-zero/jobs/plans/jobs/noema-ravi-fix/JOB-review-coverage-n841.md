---
id: N-841
beat: ALL
kind: REVIEW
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

# N-841 REVIEW — Stats coverage gap: legacy files missing frontmatter fields

## Scope / method
Counted `JOB-*.md` in this directory (`ravi-fix/`) and checked top-level
frontmatter keys against the current 12-field schema:
`id, beat, kind, owner, reviewer, status, claims, verified, wrong,
duplicates, gaps_closed, plan_ready`. Read-only; no files rewritten.
Reviewer ≠ owner: Ravi to verify. Not plan_ready, not effective until reviewed.

## Claims (3)

1. **Coverage gap is large, not edge-case.** 741 `JOB-*.md` files, 0 with no
   frontmatter, but top-level fields missing in: `claims` 628, `verified` 626,
   `wrong` 626, `duplicates` 394, `gaps_closed` 394, `kind` 375,
   `reviewer` 372, `plan_ready` 251, `owner` 11, `beat` 4, `id` 3
   (`status` 0). Any dashboard summing only current-schema fields therefore
   silently under-counts / nulls most legacy jobs — totals are not comparable
   across eras and `verified=0` cannot be distinguished from "not recorded".

2. **Legacy schema variants cause false misses.** Older files use e.g.
   `family:`/`stage:` instead of `kind:`, nested `review: {reviewer:, ok:,
   wrong:}` instead of top-level `reviewer/verified/wrong`, and `?`
   placeholders (e.g. `JOB-v5-merge.md`: `beat: ?`, `review.ok: ?`).
   A parser must not coerce `?`/absent to `0`/`no` as if measured — that
   would fabricate verified/wrong/plan_ready values and inflate effectiveness.

3. **Fix spec (no backfill by guessing).**
   - Parser: accept legacy aliases (`family→kind`, nested `review.reviewer→
     reviewer`, `review.ok→verified` only if numeric); emit `null/unknown`
     for absent/`?`, and report coverage % per field alongside every total.
   - Backfill script (dry-run first, diff report, Ravi-approved): fill only
     derivable fields — `owner: noema` where in Noema lane, `reviewer: ravi`,
     `kind` from filename token (W/CODE/DOC/REVIEW) when unambiguous,
     `plan_ready: no` only where body explicitly says so. Leave numeric
     `claims/verified/wrong/duplicates/gaps_closed` as `unknown` unless the
     body states them; never default to 0.
   - Gate: new JOB files fail validation if any of the 12 fields is absent
     or `?`; dashboard shows `n_known/n_total` per metric until legacy
     coverage reaches 100% or legacy files are explicitly excluded by date/id
     range with that exclusion stated in the TLDR.

## Verdict
Stats are currently **not trustworthy as totals** due to legacy coverage;
fix is parser-alias + unknown-not-zero + gated new files + audited backfill,
in that order. No gap closed by this review alone (`gaps_closed: 0`).
