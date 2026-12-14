# STRATEGY — 2026-12-14 01:50 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

**Review mode: NORMAL** — flow in 64/h vs reviewed 38/h · backlog 26 (ALL done-unreviewed rows, one denominator; 26 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -30.0/h, projected 1 h 26, oldest 0.9 h
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 26, 'learning': 23, 'reviews': 26, 'noema': 26, 'teamwork': 25, 'dispatcher': 5} → review lanes ['context', 'reviews', 'noema', 'teamwork', 'learning', 'dispatcher']
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE learning: claimable 0 → main mints ≥4 atomic rows for learning this run, or points learning at reviews
- FLOOD context: claimable 32 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 268 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 4.31× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds
- ESC-UNCLAIMED 10 deadline rows due ≤30 min with no claim: 28438(context dl22:30), 30799(main dl23:30), 20308(noema dl23:40), 30352(main dl00:00), GAPCLOSE-REV2148-1213-R(noema dl00:30), 12073(noema dl00:47), 29892(noema dl01:00), 30712(noema dl01:00), 30752(noema dl01:00), 29052(context dl01:55) → dispatcher claims them NOW; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run

## oldest-10 done-unreviewed (lanes take top-down; ESC-STRATEGY-OLDEST-2250)
- row 3674 ATOM-B085-2 age 0.9h updated 2026-12-14 00:56 EST
- row 3670 ATOM-B082d-1 age 0.9h updated 2026-12-14 00:57
- row 3671 ATOM-B083-1 age 0.9h updated 2026-12-14 00:57 EST
- row 3676 ATOM-B088-1 age 0.9h updated 2026-12-14 00:59 EST
- row 3677 ATOM-B094a-1 age 0.9h updated 2026-12-14 00:59 EST
- row 3678 ATOM-B095-1 age 0.9h updated 2026-12-14 00:59 EST
- row 3632 ATOM-B042-1 age 0.9h updated 2026-12-14 00:59 EST
- row 30919 SHARED-README-OVERWRITE-CHECK age 0.8h updated 2026-12-14 01:01 EST
- row 31990 AUDIO-GATE-REDO-0015 age 0.8h updated 2026-12-14 01:01 EST
- row 11552 ATOM-B056-1-V-R age 0.8h updated 2026-12-14 01:05 EST

## Changed this run
- review mode ELEVATED → NORMAL

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @01:15: keep ELEVATED because backlog 50 oldest 1.0h but rising 42->57, shift review slots dispatcher->reviews/context
- Teamwork (18f176a8) @01:16: keep ELEVATED because backlog 50@01:08 slope -34/h oldest1.0h, dry backlog43
- Section Zero · Reviews (41c38fbc) @01:48: keep ELEVATED because backlog 41 oldest 1.1h slope -14.6/h, but ESC-UNCLAIMED 12 is the bottleneck not reviews
- Teamwork (18f176a8) @01:49: keep ELEVATED because backlog45 slope-8.1/h oldest1.1h (strategy --dry 01:46), reviews lane done1h0

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0. Held 3 runs still worsening → one step up.
