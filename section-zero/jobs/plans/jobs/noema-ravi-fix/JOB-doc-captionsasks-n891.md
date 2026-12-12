---
id: N-891
beat: ALL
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

# N-891 DOC captions rulings (a)-(d) ask

Source: `JOB-review-captions2-n882.md` (N-882 REVIEW of N-873,
itself REVIEW of N-827 DOC captions G1-G4 decision brief; inputs
N-807, N-820). This doc only formulates the ask. It does not
apply any patch, enable captions, or close any gate;
`verified:0, gaps_closed:0, plan_ready:no` pending Ravi.
No self-review (reviewer: ravi).

## Ask to Ravi: rule (a)-(d)

Please rule each item explicitly (pick an option, or state a
third). Until all four are ruled and G1-G4 pass with evidence,
captions stay `enabled:false` — apply-verbatim-disabled is not
enable authorization (N-882 claim 1).

- **(a) Render source (G2):** render captions from
  `written.caption` or from `written.narration`? Also confirm
  placed Ravi-only takes match the locked script — written
  caption==narration 35/35 is not audio proof.
- **(b) `split_rule` (G3):** beat-level or per-clip caption
  splitting? Note B032=5 clips, B033=4 clips. Either way,
  ear/ASR coverage is still owed for B001-B010, B032-B035,
  and B027/B030.
- **(c) Player wiring (G4):** confirm the player actually reads
  root `captions`, and that a disabled `captions` key is truly
  inert in the player before apply-verbatim-disabled is called
  zero-risk. Confirm root hash/base is current at apply time
  (stale-base risk, N-882 claim 3).
- **(d) Style/default (G4):** caption style and default
  on/off state once enabled. Hadi listen still required
  before enable.

## Claims (3)

1. **Four rulings, no defaults assumed.** (a) source, (b)
   `split_rule`, (c) player-reads-root + disabled-inert,
   (d) style/default are Ravi decisions per N-882; this doc
   picks none of them, so no option is silently baked into a
   later patch.

2. **Rulings unblock work, they do not enable.** Even with
   (a)-(d) ruled: G1 validator-on-null is not run (Ravi to
   authorize or waive), G2/G3 audio evidence (placed-take
   match, ear/ASR ranges above) and G4 in-player rendering +
   Hadi listen remain owed. `enabled:false` holds until
   G1+G2+G3+G4 all pass with evidence.

3. **Scope stays fenced.** B001-B035 only; B036+ excluded, no
   tail past B035, no duration trim. N-807/N-820
   hashes/timings/disjointness are inherited without
   independent re-verification (N-882 claim 3) and must be
   re-confirmed against current root at apply time, not
   trusted from this chain.

## Next step on ruling

Ravi replies (a)-(d) + G1 authorize/waive in HQ; then a CODE
job applies verbatim-disabled against current root hash, and
separate evidence jobs cover G1-G4. No further REVIEW-of-REVIEW.
