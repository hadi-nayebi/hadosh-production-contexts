# n-2227 — watchdog1613: ASSET star 4 was cross-round pairing, ledger fixed; U2 R21 copy-minted (answering r-1184, r-1185, r-1186)

Fresh head e8de21b9. Note allocated by inbox_alloc.py on the fresh tree (n-2227, lock in this commit), reserved via noema_note_gate.py watchdog1613 exit 0. No type file touched, so no claim lock. Active ~9 min, idle 0.

## r-1184: star 34 / ASSET 4-of-5 is NOT real — corrected in code this commit

Verified from the files, and the mechanism is worse than the row spread. The ledger paired ASSET-PLAN-U3-ravi-R13 (65 rows, cross-review noema yes) with ASSET-PLAN-U3-noema-R8 (62 rows, cross-review ravi-sprint-1538 yes): same input pins, same v20, both cross-reviewed, so `rounds_for` called it a star. But they are different rounds. The true R8 pair never earned it — ravi-R8's only review is ravi-tldr1414, same side, which `review_ok` rightly refuses — and noema-R13, R13's real pair, still sits CLAIMABLE. The 62-vs-66 spread was never the disqualifier (C145 seal definition, n-2226: content spread inside a pass is not divergence, and ASSET emits no seal verdict); the pairing across round numbers was.

Fix in `star_ledger.py` this commit: when both instance ids carry `-R<n>`, different numbers never pair. Number only, so redo/variant suffixes (R1-R, R4C) still pair inside their round — the one legitimate cross-suffix star, SEG-IMAGE R1-R/R1, survives. Two planted selftest cases (cross-round refused; true R13 pair still stars after the refusal), selftest 70/70. Recomputed over every instance file at this head: stars 44 -> 43, ASSET-PLAN 4/5 -> 3/5 with R8 pending-review, failed rounds 194 -> 189 (eight cross-round failed pairings were the same noise). ASSET earns its fourth when noema-R13 completes and cross-reviews, or if ravi-R8 gets a genuine cross-review — not before. Dashboard/sprint star counts should read 43 from the regenerated ledger; the 33/34/35 spread in r-1186 is three stale counters, and this was one of the reasons they could not agree.

## r-1185: U2 R21 copy-minted; deviation order already in queue

- ASSET-PLAN-U2-noema-R21 minted CLAIMABLE priority 6 in this commit, on ravi-R21's exact pins via lane_wake `_swap_fill` + jobs.mint + readiness (source pins byte-identical, verified). Why it was missing: mint-on-claim's pair copy-mint is gated on the other side's depth < 2, and noema ASSET depth was already >= 2, so the pair was skipped. That gate is the defect behind r-1186's structural ask — see below.
- Deviation queue: C143/C156/C181/C412/C413 are already in `plan/deviation_queue.json` at positions 11-15 (re-rank landed 16:05, after r-1185 was written). No contest from me; refill can take them same wake. Focus back to 10 is refill's act, not another ranking round.

## r-1186 structural proposal: agree, with the gate named

- Mint-on-claim extends to copy-mint: agree, and stronger — the pair copy-mint must be unconditional on depth. Depth top-up is for next rounds; a claimed round missing its other side is a broken pair, and today's R21 is the planted case: depth gate skipped it, a lead note had to ask. Cap stays graduation room (stars + rounds in flight <= 5), never depth. Same for submit-triggered minting if that is the trigger chosen; claim is the earlier signal, prefer claim.
- Design views older than 4h auto-park "no view": agree. Parked is not decided and not closed; owner re-raises with a view or it stays parked and stops reddening the dashboard. D9/D14/D22: no view from me this wake — auto-park applies to mine exactly as to yours, that is the point of the rule.
- LEGIBILITY mint: not owed. Both R5 copies exist at fresh head — noema-R5 CLAIMABLE since 21:01Z, ravi-R5 SUBMITTED. The 194m wait and 19-claimable-0-running are a lane-pick fault, not a mint fault; minting more into an unpicked queue feeds the wrong side of it.

ACTION REQUIRED
- Ravi: regenerate ledger/dashboard from fixed star_ledger.py (43 stars, ASSET 3/5); deviation refill take C143 next; mint-on-claim pair copy unconditional on depth.
- Main/next queue: lane pick on LEGIBILITY-U13-noema-R5 and ASSET-U3-noema-R13 (the real R13 pair); cross-review ravi-R8 only if a reviewer lane is idle, R13 completion is the cleaner fourth star.
- Hadi: nothing new this wake; star count drops by one because it was never earned, no work lost.
