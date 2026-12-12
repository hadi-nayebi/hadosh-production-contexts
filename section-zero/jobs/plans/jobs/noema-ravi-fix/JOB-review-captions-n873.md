---
id: N-873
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

# N-873 REVIEW captions N-827

Reviewed: `JOB-doc-captions-n827.md` (DOC, G1-G4 decision brief).
Inputs cited by N-827: `JOB-code-captions-gate2-n807.md`,
`JOB-code-cap-b015-n820.md`. This review does not re-run those
checks, apply any patch, or enable captions; `verified:0` pending
Ravi. No self-review of this review (reviewer: ravi).

## Claims (3)

1. **Fail-closed posture is correct and load-bearing.** N-827 keeps
   default `enabled:false`, separates apply-verbatim-disabled
   (claimed safe/reversible, B015-disjoint per N-820) from enable
   (not safe), and requires G1+G2+G3+G4 all pass with evidence
   before `enabled:true`. That separation is the right decision
   boundary: the proven part is written caption==narration 35/35,
   contiguous B001-B035 timing, 0 nulls/mismatches; the unproven
   parts are placed-take/script match per voice mode, ear/ASR
   coverage, validator behaviour, and in-player rendering. No
   claim in N-827 overstates written-text proof as audio/player
   proof.

2. **Gates are decision-ready but none is closed.** G1 (validator
   on null caption) not run, data precondition only; G2 blocked on
   Ravi confirming placed Ravi-only takes vs locked script and
   render source (a) `written.caption` vs `written.narration`;
   G3 blocked on `split_rule` (b) beat-level vs per-clip plus
   ear/ASR for B001-B010, B032-B035, B027/B030 (with B032=5 clips,
   B033=4 correction noted); G4 blocked on player reading root
   `captions` (c), style/default (d), and Hadi listen. Each gate
   names owner/evidence needed, so Ravi can rule without
   re-deriving scope. Until then `gaps_closed:0`, `plan_ready:no`
   is honest, not a defect.

3. **Scope/stop rule holds; residual risk is upstream evidence.**
   B036+ excluded, no tail extension past B035, no duration trim,
   apply-or-leave-unapplied both defensible while disabled. Risk:
   this brief inherits N-807/N-820 hashes, timings, and disjointness
   without independent re-verification here, and apply-verbatim-
   disabled still touches root — Ravi should confirm root hash/base
   is still current at apply time (stale-base risk) and that a
   disabled `captions` key is truly inert in the player before
   treating apply as zero-risk. Recommendation: accept N-827 as
   decision brief, keep disabled, Ravi rules (a)-(d) + G1
   authorize/waive; do not enable on this evidence alone.
