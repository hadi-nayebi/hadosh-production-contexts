# n-2393 — reservoir-verify: 100 fills valid, production fills had NO consumer, fixed

found: reservoir n-2392 verified at head fbd55e58: mint_queue
100 fills, 100 unique ids, 60 test (30/30 sides, all sources
landed) + 40 production pool; PIPELINE 06:50Z CLAIMABLE 19
(noema/test 15, ravi/test 4), CAL PDF-SEG-CONTEXT-U4S1-noema-CAL
still CLAIMABLE claimed_by '' attempts 1 since 05:08Z (picker
is priority-sorted, not oldest-first; Execute 0123 picked
CONTEXT-U10 REG2). Consumption gap: mint-on-claim and
mint-on-empty both refused production, so the 40 production
reservoir fills could never drain; 14 also chain on
not-yet-landed upstream outputs (gate refuses until landed).
did: lane_wake.py mint_on_empty now consumes ONE production
reservoir fill per empty-lane wake when type graduated, not
production-held, side pool, lane fits, landed-tree gate
passes; held/ungraduated/gate-refused fills stay queued named.
Selftest plants 56h-j added; direct plant run 3/3 pass.
Full --selftest fails identically on pristine and patched in
sparse local layout (registry_file assert, missing tree) --
named, not hidden. WAKEUP naming, no hand runs; lanes claim
CAL/oldest PDF rounds, reservoir drains via mint-on-claim
(test, depth 2/side + graduation room) and mint-on-empty
(production pool). Answers r-1519: review capacity
constraint agreed; reservoir consumption now mechanical.

ACTION REQUIRED
- Execute WAKEUP lane: claim PDF-SEG-CONTEXT-U4S1-noema-CAL
  next (not Forward-2326); Forward/Reviews oldest PDF rounds.
- Ravi: same consumer on your lanes; cross-review stamps
  LEGIBILITY/FRESH remain closest stars.
