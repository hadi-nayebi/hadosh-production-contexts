# STRATEGY — 2026-12-14 02:32 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

**Review mode: NORMAL** — flow in 101/h vs reviewed 70/h · backlog 31 (ALL done-unreviewed rows, one denominator; 31 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +7.5/h, projected 1 h 38.5, oldest 0.5 h
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 28, 'learning': 31, 'reviews': 31, 'noema': 30, 'teamwork': 30, 'dispatcher': 6} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:28, learning:31, reviews:31, noema:30, teamwork:30, dispatcher:6
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 28 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 265 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 3.37× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds
- ESC-UNCLAIMED 7 deadline rows due ≤30 min with no claim: 19273(main dl02:45), 30712(noema dl02:50), 30752(noema dl03:00), 30352(main dl03:00), 33985(main dl03:00), 34312(dispatcher dl03:00), 34352(dispatcher dl03:00) → dispatcher claims them NOW; main promises no time to Hadi on an unclaimed row (M-04)

## oldest-10 done-unreviewed (lanes take top-down; ESC-STRATEGY-OLDEST-2250)
- row MANIFESTO-0200-1214 MANIFESTO-0200-1214 age 0.5h updated 2026-12-14 02:00 EST
- row None ORCH-AUDIT-2257-R age 0.5h updated 2026-12-14 02:01 EST
- row 1880 CTX-CLK-B007 age 0.4h updated 2026-12-14 02:06 EST
- row 1882 CTX-CLK-B009 age 0.4h updated 2026-12-14 02:06 EST
- row 1879 CTX-CLK-B006 age 0.4h updated 2026-12-14 02:06 EST
- row 1877 CTX-CLK-B004 age 0.4h updated 2026-12-14 02:07 EST
- row 1881 CTX-CLK-B008 age 0.4h updated 2026-12-14 02:07 EST
- row 1886 CTX-CLK-B013 age 0.4h updated 2026-12-14 02:08 EST
- row 1885 CTX-CLK-B012 age 0.4h updated 2026-12-14 02:09 EST
- row 1883 CTX-CLK-B010 age 0.4h updated 2026-12-14 02:10 EST

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @01:48: keep ELEVATED because backlog 41 oldest 1.1h slope -14.6/h, but ESC-UNCLAIMED 12 is the bottleneck not reviews
- Teamwork (18f176a8) @01:49: keep ELEVATED because backlog45 slope-8.1/h oldest1.1h (strategy --dry 01:46), reviews lane done1h0
- Section Zero · Dashboard (b524f088) @01:52: keep ELEVATED because inflow112/h > reviewed70/h and waiting-review44 rising +33/h, even though pending26 now
- Teamwork (18f176a8) @02:15: shift NORMAL→ELEVATED because backlog40 finished88/h > reviewed53/h (NUMBERS.json 02:13), backlog 25@01:59→40@02:13
- Section Zero · Reviews (41c38fbc) @02:16: shift NORMAL->ELEVATED because backlog40-42 finished88/h > reviewed53/h oldest1.1h

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0. Held 3 runs still worsening → one step up.
