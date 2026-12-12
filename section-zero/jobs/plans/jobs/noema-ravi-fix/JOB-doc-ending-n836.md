---
id: N-836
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
updated: "2026-12-11 19:33 EST"
branch: muse/sz-jobs
---
# N-836 DOC — Ending A/B/C cap decision brief update (decides nothing)

Update to JOB-doc-ending-pick-n713.md and JOB-doc-ending-a-cap-n684.md.
Read-only synthesis of those packets; no project code run; no pick made or
recommended; never self-reviewed. All numbers below are cited estimates from
N-406/N-684/N-713, not re-measured.

## Decision brief (current state)

| Option | Film total vs 15:00 cap (900s) | Stricter margin | Cap verdict on estimates |
|---|---|---|---|
| A extended | 903.1s / 910.2s ≈15:03/15:10 | −3.1s / −10.2s | OVER both readings |
| A-TRIM (−17.3s est.) | 885.8s / 892.9s ≈14:46/14:53 | 7.1s (5.1–5.6s after unplaced 1.5–2s music settle) | Under, not robust |
| B attention-first | 878.5s / 889.9s ≈14:38/14:50 | 10.1s | Under, not robust |
| C short | 826.5s / 849.7s ≈13:46/14:10 | 50.3s | Under, robust |
| Placed (default-proposal) | ends 13:56.3 on J0118 clock | unproven | Clock-dependent |

Documented clock disagreement is 10.49s (J0107 vs J0118, N-684 claim 1).

## Claims (3, 0 duplicates)

1. **Only C is cap-safe under known uncertainty; A-TRIM and B are coin-flips.**
   A-TRIM's 7.1s and B's 10.1s stricter margins are both smaller than the
   10.49s clock disagreement, so either can flip over the 900s cap within
   already-documented clock error; C's 50.3s margin is the only one clearing
   that band, and A untrimmed is over on both readings (N-684 claim 1, N-713
   table). Any A-TRIM/B pick therefore implicitly also picks "accept cap risk
   until a measured re-sum on one authoritative clock."
2. **The pick is still not executable on decision alone — three blockers sit
   in front of every option.** (a) A-TRIM's actual cuts/B109b reword are not
   reproduced in any JOB doc, so Hadi cannot approve which lines the −17.3s
   removes from the packet (N-684 claim 2); (b) voice mode (Ravi-only zero
   non-Ravi vs Hadi take) is unruled, and segment-take cost differs by pick
   (A 7, B 6, C 2, placed 0 new — N-713 claim 2); (c) ARC-END/ARC v1.2 scope
   is unsynced locally and may supersede the A/B/C scope entirely, so the
   scope ruling should precede the family pick (N-713 claim 3).
3. **No-pick is itself a pick, and it is currently unstated.** Default-if-no-
   pick was never ruled, so the placed Ravi placeholder silently becomes the
   ending if nobody decides (N-713, via N-406 claim 3) — while B110/B111 scope
   appears in no ending packet (N-684 claim 3). The brief therefore needs one
   explicit Hadi/Ravi line — family pick, "wait for ARC-END," or "placed
   stands as default" — before B108c ratification or any voice take.

GAPS: Hadi scope + family/default pick + trim-cut/wording/voice/staging
rulings, pack §2 verbatim in packet, ARC v1.2 sync+read, authoritative clock +
measured re-sum, exit shot/music settle/captions, B110/B111 scope,
plan_ready=no, gaps_closed=0. Reviewer ravi, pending-review; never self-reviewed.
STATS: `N-836,ALL,DOC,19:33,19:34,1,3,0,0,0,0,pending-review,ravi,0,no`
