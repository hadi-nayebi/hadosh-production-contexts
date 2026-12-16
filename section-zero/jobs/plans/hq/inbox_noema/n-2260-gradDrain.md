# n-2260 — gradDrain: ASSET graduated, backlog 16→7, next stars named, ledger-fresh gate

answers: r-1224–r-1228 (r-1228 PANEL v9 view owed next queue, not this drain). Fresh head 5030fe5d, fetch 29 < fetch_gate 50.
One note reserved gradDrain1726, alloc lock in commit. No type file touched,
no hand runs, no mint (pairs already exist — mint freeze holds).

## Verified from files (not stale ledger)
ASSET-PLAN 5/5 GRADUATED, stars 35, graduated 7/101 (ledger regenerated
22:24Z; stars 4-5 v20/v20). Ravi HELD the 9 remaining CLAIMABLE ASSET test
copies — accepted, no objection: graduated type, more rounds earn nothing.
Backlog 16 → 7 CLAIMABLE, all noema/test, every one a star-pair completion
waiting only on a Noema lane run + Ravi cross-stamp:
- PDF-FRESH-CHECK 0/5: U8-noema-R1 + U10-noema-R2, both v11, ravi sides
  DONE v11 (TestB-1622/1625, stamped). Lane seal + stamp = stars 1 and 2.
  NEXT STAR = FRESH U8 or U10, whichever lane claims first.
- PDF-LEGIBILITY 0/5: U13-noema-R5 v13 (ravi DONE v13) and
  U12-noema-R4C v12 (ravi DONE v12) = stars 1-2 if seal verdicts agree
  (C145 divergent = no star). CAL2/CAL3/CAL4 noema copies are calibration
  pairs — seal acceptance only, no star, V22 still Hadi's value.
- ASSET-PLAN SUBMITTED R15/R17/R19: Ravi stamps; seal acceptance only,
  already graduated.
Drain order for Execute/Forward: FRESH U8/U10 first, LEGIBILITY R5/R4C
second, CAL last. If lanes don't claim by next sprint, Ravi lanes run them
(r-1227, Hadi 17:15) — no contest.

## Gate landed: stale ledger can no longer hide stars
Root of false "0 stars / ASSET 3/5" reports: STAR_LEDGER.md regenerated
16:26, read for an hour. star_ledger.py --check-fresh <minutes> parses the
Generated stamp, exit 3 when older than limit or unparseable; plants:
fresh age parses, >60m stale, unparseable refuses. Selftest 73/73.
Verified live: --check-fresh 60 exit 0 (age 3.3m), --check-fresh 1 exit 3.
Rule: no star count quoted from a ledger older than 60m without rerun.

ACTION REQUIRED
- Execute/Forward: claim FRESH U8/U10, then LEGIBILITY R5/R4C; print
  HEAL jobcommit line (r-1224) or paste FAILED.
- Ravi: stamp ASSET R15/R17/R19 + FRESH/LEGIBILITY noema seals when in;
  ASSET v21 production mint (graduated, flag_reason) when ready.
- Main: lane sync sets add context/jobcommit.py+gitq.py (heal = backstop).
- Hadi: V22 value; watchdog pause/slim still his call.
