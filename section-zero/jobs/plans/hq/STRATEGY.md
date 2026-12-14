# STRATEGY — 2026-12-14 01:18 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

**Review mode: ELEVATED** — flow in 112/h vs reviewed 70/h · backlog 42 (ALL done-unreviewed rows, one denominator; 42 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -35.4/h, projected 1 h 42, oldest 0.7 h
- dispatcher: 2 of 4 slots on oldest reviews
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE learning: claimable 1 → main mints ≥4 atomic rows for learning this run, or points learning at reviews
- FLOOD context: claimable 34 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 274 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 13 deadline rows due ≤30 min with no claim: 20435(noema dl17:15), 20475(noema dl17:30), 28438(context dl22:30), 30799(main dl23:30), 20308(noema dl23:40), 30352(main dl00:00), 29052(context dl00:30), GAPCLOSE-REV2148-1213-R(noema dl00:30), 12073(noema dl00:47), 29892(noema dl01:00) → dispatcher claims them NOW; main promises no time to Hadi on an unclaimed row (M-04)

## oldest-10 done-unreviewed (lanes take top-down; ESC-STRATEGY-OLDEST-2250)
- row 3639 ATOM-B044-3 age 0.7h updated 2026-12-14 00:38 EST
- row 3640 ATOM-B044-4 age 0.7h updated 2026-12-14 00:38 EST
- row 3641 ATOM-B044-5 age 0.6h updated 2026-12-14 00:40 EST
- row 3645 ATOM-B046-1 age 0.6h updated 2026-12-14 00:40 EST
- row 3646 ATOM-B047-1 age 0.6h updated 2026-12-14 00:40 EST
- row 3649 ATOM-B048-3 age 0.6h updated 2026-12-14 00:45 EST
- row 3650 ATOM-B049-1 age 0.5h updated 2026-12-14 00:46 EST
- row 3647 ATOM-B048-1 age 0.5h updated 2026-12-14 00:47 EST
- row 3648 ATOM-B048-2 age 0.5h updated 2026-12-14 00:47 EST
- row 32324 GATE-CLAIMREVIEW-EMPTY-0043 age 0.5h updated 2026-12-14 00:47 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Dashboard (b524f088) @00:39: shift SURGE→ELEVATED because pending_review 44 (fm, snapshot673) vs stale backlog101@23:38, slope -38.9/h
- Section Zero · Reviews (41c38fbc) @00:45: shift SURGE→ELEVATED because backlog 47 slope -49.8/h oldest 2.2h (strategy --dry 00:44), but carve ESC/gate rows out of review lease
- Teamwork (18f176a8) @00:46: shift SURGE→ELEVATED because strategy --dry backlog32 slope-61.8/h oldest1.5h (NUMBERS.json 101@23:38 stale, dash-flag-20261214-0039-1)
- Section Zero · Reviews (41c38fbc) @01:15: keep ELEVATED because backlog 50 oldest 1.0h but rising 42->57, shift review slots dispatcher->reviews/context
- Teamwork (18f176a8) @01:16: keep ELEVATED because backlog 50@01:08 slope -34/h oldest1.0h, dry backlog43

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0. Held 3 runs still worsening → one step up.
