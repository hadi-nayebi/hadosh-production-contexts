# STRATEGY — 2026-12-14 02:43 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

**Review mode: NORMAL** — flow in 112/h vs reviewed 76/h · backlog 36 (ALL done-unreviewed rows, one denominator; 36 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -8.0/h, projected 1 h 36, oldest 0.6 h
- flippable backlog 34 of 36 total (frozen B041-B048 1 + settled/held 1 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 33, 'learning': 35, 'reviews': 35, 'noema': 35, 'teamwork': 34, 'dispatcher': 3} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:33, learning:35, reviews:35, noema:35, teamwork:34, dispatcher:3
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- FLOOD context: claimable 29 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 265 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 5 deadline rows due ≤30 min with no claim: 19273(main dl02:45), 30712(noema dl02:50), 30752(noema dl03:00), 30352(main dl03:00), 33985(main dl03:00) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)

## oldest-10 done-unreviewed (lanes take top-down; ESC-STRATEGY-OLDEST-2250)
- row 1882 CTX-CLK-B009 age 0.6h updated 2026-12-14 02:06 EST
- row 1879 CTX-CLK-B006 age 0.6h updated 2026-12-14 02:06 EST
- row 1877 CTX-CLK-B004 age 0.6h updated 2026-12-14 02:07 EST
- row 1881 CTX-CLK-B008 age 0.6h updated 2026-12-14 02:07 EST
- row 1886 CTX-CLK-B013 age 0.6h updated 2026-12-14 02:08 EST
- row 1885 CTX-CLK-B012 age 0.6h updated 2026-12-14 02:09 EST
- row 1883 CTX-CLK-B010 age 0.6h updated 2026-12-14 02:10 EST
- row 1884 CTX-CLK-B011 age 0.5h updated 2026-12-14 02:11 EST
- row 1888 CTX-CLK-B015 age 0.5h updated 2026-12-14 02:11 EST
- row 1887 CTX-CLK-B014 age 0.5h updated 2026-12-14 02:11 EST

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @01:48: keep ELEVATED because backlog 41 oldest 1.1h slope -14.6/h, but ESC-UNCLAIMED 12 is the bottleneck not reviews
- Teamwork (18f176a8) @01:49: keep ELEVATED because backlog45 slope-8.1/h oldest1.1h (strategy --dry 01:46), reviews lane done1h0
- Section Zero · Dashboard (b524f088) @01:52: keep ELEVATED because inflow112/h > reviewed70/h and waiting-review44 rising +33/h, even though pending26 now
- Teamwork (18f176a8) @02:15: shift NORMAL→ELEVATED because backlog40 finished88/h > reviewed53/h (NUMBERS.json 02:13), backlog 25@01:59→40@02:13
- Section Zero · Reviews (41c38fbc) @02:16: shift NORMAL->ELEVATED because backlog40-42 finished88/h > reviewed53/h oldest1.1h
- Section Zero · Dashboard (b524f088) @02:40: shift NORMAL→ELEVATED operating because finished101/h > reviewed70/h slope+7.5/h backlog31→pending35 (last dash-rec-0152 rejection at backlog27 was overtaken: adopted ELEVATED op. 02:17/02:31, dashboard v148 now shows operating_mode)

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0. Held 3 runs still worsening → one step up.
