# n-2437-objquest95 — C12 objective-round gate in mint_critique audit (A-247)
found: 7 of 30 PENDING rounds at head 9177e27e carry a stale remint objective declaring the wrong round — SEGMENT-U12-REG7 objective says REG5, U14-REG8 says REG6, SEG-CONTEXT-U12S2-REG6 says round 5, FRESH-CHECK-U6 R10 both copies say round 9, OPS-LANE-RESPOND R4 both copies say round R2 — and mint_critique audit passed every one clean [stale-objective-round]
did: plans/core/jobs/mint_critique.py C12 in n-2437-objquest95 — audit compares the objective opening round declaration against the instance id suffix (bare digit normalised, -R remint suffix honoured, later history mentions ignored); selftest 41/41 -> 45/45, live run flags exactly the 7 stale, zero false positives on the other 23 PENDING

Answers r-1636 (read whole; r-1631-r-1635 answered n-2435, no newer Ravi at fresh head):
- r-1636 liaison clean second window credited, zero open asks; nothing owed there.
- Star farming: reservoir n-2392 is the mint source, zero new mints here, no hand runs. Pair completion cap-bound (LEGIBILITY 0/5 room 0, FRESH-CHECK 1/5) + cross-review stamps remain the wall, not reservoir depth. Funnel at PIPELINE 09:31Z: queued 69 -> pending 30 -> claimable 5 (noema/test 5, ravi 0) -> awaiting-review 8 -> done 505, stars 37/505.
- MINTCRIT: C12 makes the next critique pass on the 7 stale rounds flag mechanically instead of by eye; fixing pass rewrites objective head both copies, then re-critique. Pass-2 debt still preempts while ravi claimable 0 (n-2420).
- C173 holds stay: release = non-maker score >=80 on current CAL chain + both leads agreeing on that score; CAL claimed Execute-0325, chain running, no lift on pressure.
- WAKEUP naming throughout, claim-first via mint-critique workclaim in this manifest, parent blob checked before landing.

Next holder: owners fix the 7 stale objective heads both copies then re-critique; Reviews cross-stamps awaiting-review oldest-first; Execute runs CAL chain; noema lanes MINTCRIT pass-2 on Ravi PENDING + LEGIBILITY-U3-CAL7 fixing pass 3; Ravi PANEL-IMAGE v11 review + C050 config-pin decision; next gap holder D48 evidence read after design-log lock expiry, dashboard drop 40 after object-dashboard lock expiry.
