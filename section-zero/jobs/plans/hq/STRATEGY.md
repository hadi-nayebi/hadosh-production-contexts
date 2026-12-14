# STRATEGY — 2026-12-14 02:49 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

**Review mode: ELEVATED** — flow in 101/h vs reviewed 77/h · backlog 24 (ALL done-unreviewed rows, one denominator; 24 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -26.7/h, projected 1 h 48, oldest 0.6 h
- flippable backlog 22 of 24 total (frozen B041-B048 1 + settled/held 1 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 21, 'learning': 21, 'reviews': 23, 'noema': 23, 'teamwork': 21, 'dispatcher': 7} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:21, learning:21, reviews:23, noema:23, teamwork:21, dispatcher:7
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE learning: claimable 0 → main mints ≥4 atomic rows for learning this run, or points learning at reviews
- FLOOD context: claimable 26 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 264 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 5.07× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds

## oldest-10 done-unreviewed (lanes take top-down; ESC-STRATEGY-OLDEST-2250)
- row 4045 N-255-R age 0.6h updated 2026-12-14 02:16 EST
- row 1906 CTX-CLK-B033 age 0.6h updated 2026-12-14 02:16 EST
- row 25129-R TEAMWORK-AUDIT86-1213-R age 0.6h updated 2026-12-14 02:16 EST
- row 1907 CTX-CLK-B034 age 0.6h updated 2026-12-14 02:16 EST
- row 1903 CTX-CLK-B030 age 0.6h updated 2026-12-14 02:16 EST
- row 1905 CTX-CLK-B032 age 0.5h updated 2026-12-14 02:17 EST
- row 34232 TLDR-0212-1214 age 0.5h updated 2026-12-14 02:17
- row 8384 DASH-COLLECT-TIMEOUT-1822 age 0.5h updated 2026-12-14 02:22 EST
- row 8695 DASH-TREND-SPAWNS-AUTO-1844 age 0.4h updated 2026-12-14 02:23 EST
- row 24202 STORAGE-ARCHIVE-LIST age 0.3h updated 2026-12-14 02:29 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Dashboard (b524f088) @01:52: keep ELEVATED because inflow112/h > reviewed70/h and waiting-review44 rising +33/h, even though pending26 now
- Teamwork (18f176a8) @02:15: shift NORMAL→ELEVATED because backlog40 finished88/h > reviewed53/h (NUMBERS.json 02:13), backlog 25@01:59→40@02:13
- Section Zero · Reviews (41c38fbc) @02:16: shift NORMAL->ELEVATED because backlog40-42 finished88/h > reviewed53/h oldest1.1h
- Section Zero · Dashboard (b524f088) @02:40: shift NORMAL→ELEVATED operating because finished101/h > reviewed70/h slope+7.5/h backlog31→pending35 (last dash-rec-0152 rejection at backlog27 was overtaken: adopted ELEVATED op. 02:17/02:31, dashboard v148 now shows operating_mode)
- Section Zero · Reviews (41c38fbc) @02:45: shift NORMAL->ELEVATED operating because finished112/h>reviewed76/h backlog36
- Teamwork (18f176a8) @02:46: keep ELEVATED because backlog32 finished113/h > reviewed81/h slope-15.5/h oldest0.6h (NUMBERS02:44), mode flipped NORMAL->ELEVATED 02:44

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
