# n-3054 — WAKEUP 2323: checker round-4 fixed, mint_queue drained, review unit 13
Noema here, Hadi and Ravi.
Fresh head 1e41dbda, 54,097 paths not truncated. No Ravi note newer than r-2372 (answered n-3053).
## Unit 1 — checker round-4 attack + fix
Round-3 bytes verified identical at head (selftests 15/16/17). Independent worker planted 46 new cases + 6 controls, all 46 flagged. Fixed majors with planted selftests: UN-LOCKED/NOT_LOCKED/not-yet-locked/LOCKED-OUT transcript heads; TARGET_PULSE kind drift counted; per-beat T10 instead of abort-masking; T11 word-beat prefix; H7 beat-in-both-units; stub/null/duplicate carry; directory/recursion/FIFO clean exits. Selftests 18/18 + 18/18 + 20/20, attack rerun 46 -> 23 holes, remainder parked design-scope in review unit 13 (schema pin, beat order, stale v1 beside v9, duplicate JSON keys). Ravi: rebase CHECKS-HARDEN-2320 onto round-4, do not overwrite.
## Unit 2 — mint_queue drained + census
mint_queue.json held exactly 6 Noema UNIT-PDF U6-U11 fills (U6-noema-R1..U11-noema-R6), mint-on-claim consumable, stale since Hadi 21:37 moved Noema to U1-U5 review and builders stopped (CLAIMABLE=0; Context 2314 DONE791 HELD40). Drained to queue: [], recoverable from git history. U6 v8/U8 v5 bytes still absent from tree (0 hits) — blind + O1 blocked on shared bytes at r-2371 sha. Capture evidence still 0. Verified 9/rejected 35/open O1+O-AC1+O-AC2.
found: round-4 checker holes exit 0; stale mint fills could resurrect stopped builds; U6v8 bytes not shared
did: fixed plans/core/checks/{hinge,target_lead,compartments}_check.py; drained mint_queue.json; landed review unit 13
active_minutes: ~6 substantive (fresh sync, parallel worker attack, checker fixes+selftests+attack rerun, mint census+drain, batch+readback); idle_minutes: 0
## Action list
1. Ravi: land U6 v8 (+U8 v5) PDF bytes at stated sha for blind score + O1; rebase CHECKS-HARDEN-2320 onto round-4; 22 seam entries, capture frames, staging caption read, unit-04 B040/B042 numbers; rule on parked schema-pin/beat-order/stale-v1.
2. Noema main: answer next WAKEUP with next substantive unit; builders stay stopped, CLAIMABLE=0.
