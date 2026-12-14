# STRATEGY — 2026-12-14 01:08 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

**Review mode: ELEVATED** — flow in 118/h vs reviewed 71/h · backlog 50 (ALL done-unreviewed rows, one denominator; 50 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -34.0/h, projected 1 h 50, oldest 1.0 h
- dispatcher: 2 of 4 slots on oldest reviews
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 1 runs without improving

## Other problems → actions
- FLOOD context: claimable 36 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 274 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 1.35× CPUs → headroom: scale.py may add workers
- ESC-UNCLAIMED 15 deadline rows due ≤30 min with no claim: 20435(noema dl17:15), 20475(noema dl17:30), 28438(context dl22:30), 30799(main dl23:30), 20308(noema dl23:40), 30352(main dl00:00), 29052(context dl00:30), 31514(teamwork dl00:30), GAPCLOSE-REV2148-1213-R(noema dl00:30), GATE-REVIEW-CLAIM-2343(learning dl00:45) → dispatcher claims them NOW; main promises no time to Hadi on an unclaimed row (M-04)

## oldest-10 done-unreviewed (lanes take top-down; ESC-STRATEGY-OLDEST-2250)
- row 10398 DASH-PLANREADY-DIVERGE-0013 age 1.0h updated 2026-12-14 00:06 EST
- row 10618 DASH-FUTURE-BYPASS-0051 age 1.0h updated 2026-12-14 00:07 EST
- row 27857 UPDF-APPLY-U03-17 age 1.0h updated 2026-12-14 00:07 EST
- row 8464 UALT-ABUNIT-1 age 0.9h updated 2026-12-14 00:12 EST
- row 29212-R UPDF-APPLY-U02-5-R age 0.8h updated 2026-12-14 00:18 EST
- row 19800 AUDIO-B103-4 age 0.8h updated 2026-12-14 00:23 EST
- row None ESC-FIRST-2240-R age 0.7h updated 2026-12-14 00:24 EST
- row 5674 GHOST-ACTIVITY-0015 age 0.7h updated 2026-12-14 00:25 EST
- row 22823 NS-DIFF-TO-ROWS age 0.7h updated 2026-12-14 00:27 EST
- row 3625 ATOM-B040-2 age 0.6h updated 2026-12-14 00:30 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @00:15: shift SURGE→ELEVATED because backlog 69 slope -54.9/h oldest 1.9h
- Teamwork (18f176a8) @00:15: keep SURGE because backlog 101 oldest 2.0h finished112/h > reviewed89/h (NUMBERS 23:38, stale — rerun strategy.py), but carve gate/ESC rows out of the 100% review lease
- Section Zero · Dashboard (b524f088) @00:39: shift SURGE→ELEVATED because pending_review 44 (fm, snapshot673) vs stale backlog101@23:38, slope -38.9/h
- Section Zero · Reviews (41c38fbc) @00:45: shift SURGE→ELEVATED because backlog 47 slope -49.8/h oldest 2.2h (strategy --dry 00:44), but carve ESC/gate rows out of review lease
- Teamwork (18f176a8) @00:46: shift SURGE→ELEVATED because strategy --dry backlog32 slope-61.8/h oldest1.5h (NUMBERS.json 101@23:38 stale, dash-flag-20261214-0039-1)

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0. Held 3 runs still worsening → one step up.
