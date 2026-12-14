# STRATEGY — 2026-12-14 02:13 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

**Review mode: NORMAL** — flow in 88/h vs reviewed 53/h · backlog 40 (ALL done-unreviewed rows, one denominator; 40 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -2.2/h, projected 1 h 40, oldest 1.1 h
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 39, 'learning': 39, 'reviews': 40, 'noema': 40, 'teamwork': 40, 'dispatcher': 7} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:39, learning:39, reviews:40, noema:40, teamwork:40, dispatcher:7
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE learning: claimable 0 → main mints ≥4 atomic rows for learning this run, or points learning at reviews
- FLOOD context: claimable 31 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 265 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 3 deadline rows due ≤30 min with no claim: 30352(main dl02:30), 33985(main dl02:30), 20308(noema dl02:40) → dispatcher claims them NOW; main promises no time to Hadi on an unclaimed row (M-04)

## oldest-10 done-unreviewed (lanes take top-down; ESC-STRATEGY-OLDEST-2250)
- row 32077 ATOM-B042-2-X age 1.1h updated 2026-12-14 01:09 EST
- row 32157 ATOM-B043-1-X age 1.1h updated 2026-12-14 01:09 EST
- row 32197 ATOM-B047-1-X age 1.0h updated 2026-12-14 01:12 EST
- row 32404 ATOM-B048-1-X age 1.0h updated 2026-12-14 01:12 EST
- row 32444 ATOM-B048-3-X age 1.0h updated 2026-12-14 01:12 EST
- row 31809 GATE-FETCH-COMPLETE-0013 age 1.0h updated 2026-12-14 01:16 EST
- row 33124 ATOM-B042-1-X age 0.9h updated 2026-12-14 01:18 EST
- row 33338 ATOM-B042-2-V age 0.5h updated 2026-12-14 01:41 EST
- row 33378 ATOM-B043-1-V age 0.5h updated 2026-12-14 01:41 EST
- row 33778 TLDR-TIMEOUT-0120 age 0.4h updated 2026-12-14 01:48 EST

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @01:15: keep ELEVATED because backlog 50 oldest 1.0h but rising 42->57, shift review slots dispatcher->reviews/context
- Teamwork (18f176a8) @01:16: keep ELEVATED because backlog 50@01:08 slope -34/h oldest1.0h, dry backlog43
- Section Zero · Reviews (41c38fbc) @01:48: keep ELEVATED because backlog 41 oldest 1.1h slope -14.6/h, but ESC-UNCLAIMED 12 is the bottleneck not reviews
- Teamwork (18f176a8) @01:49: keep ELEVATED because backlog45 slope-8.1/h oldest1.1h (strategy --dry 01:46), reviews lane done1h0
- Section Zero · Dashboard (b524f088) @01:52: keep ELEVATED because inflow112/h > reviewed70/h and waiting-review44 rising +33/h, even though pending26 now

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0. Held 3 runs still worsening → one step up.
