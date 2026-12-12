---
id: N-882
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

# N-882 REVIEW captions N-873

Reviewed: `JOB-review-captions-n873.md` (REVIEW of N-827 DOC
captions G1-G4 decision brief; inputs N-807, N-820). This review
does not re-run checks, apply any patch, or enable captions;
`verified:0` pending Ravi. No self-review (reviewer: ravi).

## Claims (3)

1. **N-873's fail-closed verdict is sound, not inflated.** It
   correctly separates apply-verbatim-disabled from enable,
   keeps `enabled:false` until G1+G2+G3+G4 all pass with
   evidence, and does not upgrade written caption==narration
   35/35 / contiguous B001-B035 timing / 0 nulls into audio or
   player proof. Placed-take/script match per voice mode,
   ear/ASR coverage, validator behaviour, and in-player
   rendering remain explicitly unproven. Accepting N-827 as a
   decision brief only — not as enable authorization — is the
   right boundary.

2. **No gate is closed; `gaps_closed:0, plan_ready:no` is honest.**
   G1 validator-on-null not run; G2 awaiting Ravi on placed
   Ravi-only takes vs locked script and render source (a)
   `written.caption` vs `written.narration`; G3 awaiting
   `split_rule` (b) beat-level vs per-clip plus ear/ASR for
   B001-B010, B032-B035, B027/B030 (B032=5, B033=4 clips);
   G4 awaiting player reading root `captions` (c), style/
   default (d), and Hadi listen. N-873 names owner/evidence
   per gate so Ravi can rule (a)-(d) + G1 authorize/waive
   without re-deriving scope. Nothing here justifies enabling.

3. **Residual risk correctly flagged; stop rule holds.** B036+
   excluded, no tail past B035, no duration trim. N-873
   inherits N-807/N-820 hashes/timings/disjointness without
   independent re-verification, and apply-verbatim-disabled
   still touches root: Ravi must confirm root hash/base is
   current at apply time (stale-base risk) and that a disabled
   `captions` key is truly inert in the player before calling
   apply zero-risk. Recommendation: accept N-873, keep
   disabled, Ravi rules (a)-(d); do not enable on this
   evidence alone. Further REVIEW-of-REVIEW adds no value —
   next step is Ravi ruling / G1 run, not another review.
