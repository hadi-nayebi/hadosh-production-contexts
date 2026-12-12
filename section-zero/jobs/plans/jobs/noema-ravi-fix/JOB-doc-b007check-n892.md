---
id: N-892
beat: B007
kind: DOC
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

# N-892 — DOC B007 previous-read check plan

Source: `JOB-review-b007ruling-n883.md` (N-883, REVIEW, done-unreviewed, claims 3, verified 0, plan_ready no). This is a check plan only — no code was searched, no ruling made, nothing verified. Ravi is reviewer and ruling authority with Hadi.

## Claims

1. **Question to settle.** Per N-883 claim 2, option B (keep `previous='voice-07-take'` on B007 as provenance, core strict only: `asset == voices.ravi AND hadi == null`) is defensible only if no player/selector path reads `voices.previous`. Options A/C (add `voices.previous == null`, set B007 `previous` → null, no whitelist) need no such proof. The check must therefore prove a negative across every consumer, or B is unavailable — absence of a found reader in a partial search is not confirmation.
2. **Check plan (execute in order, record each result verbatim).** (a) Enumerate consumers: grep the shared tree for `previous` in player, selector, fallback, audit, and build/validation code, plus any dynamic/key-iteration access over `voices.*` that could reach `previous` without naming it. (b) For each hit, classify read-for-playback/selection/fallback vs write/provenance/display-only, with file:line citation. (c) Trace B007 specifically: which asset the player actually resolves for B007 with `previous` set vs null — same Ravi clip both ways, or any divergence. (d) Record the audit rule as-run: does the strict audit read `previous`, and would B007 false-FAIL permanently under B. Any unclassifiable hit or dynamic access = check inconclusive, default to A/C.
3. **Decision gate unchanged.** Check output goes to Ravi: either explicit Ravi confirmation recorded in the audit rule that no path reads `previous` (enabling B), or A/C applies. Then N-819 atomic apply (N-743+N-762 ops1–2, op3 iff A/C, +N-765+N-778+N-741-disabled) and 41/41 player voice-identity audit; one non-Ravi clip = hard FAIL, zero tolerance in Ravi-only mode. Until ruling + audit: gaps_closed 0, plan_ready no, verified 0.

## Status

Plan ready for Ravi to assign/approve execution; not executed here. Status done-unreviewed, plan_ready no.
