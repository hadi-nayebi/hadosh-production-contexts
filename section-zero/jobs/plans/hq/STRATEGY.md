# STRATEGY — 2026-12-13 23:01 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

**Review mode: SURGE** — flow in 166/h vs reviewed 83/h · backlog 125 (ALL done-unreviewed rows, one denominator; 125 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -90.0/h, projected 1 h 125, oldest 3.6 h
- dispatcher: 3 of 4 slots on oldest reviews
- every lane: ≥2 oldest reviews per run (rows it did not produce)
- learning + teamwork: 100% of their lease on reviews
- production minting: paused except ESC/T0/F5/PDF-approval
- previous decision effective: True

## Other problems → actions
- STARVE learning: claimable 0 → main mints ≥4 atomic rows for learning this run, or points learning at reviews
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 54 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 269 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- FLOOD dispatcher: claimable 83 > 2 h of work → no new dispatcher rows; dispatcher overflow takes oldest
- LOAD 3.87× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds
- ESC-UNCLAIMED 21 deadline rows due ≤30 min with no claim: 20435(noema dl17:15), 20475(noema dl17:30), 10398(dispatcher dl19:30), 10512(dispatcher dl19:45), 10618(dispatcher dl20:00), 12314(dispatcher dl22:30), 28344(reviews dl22:30), 28438(context dl22:30), 30352(main dl22:45), 12073(context dl22:47) → dispatcher claims them NOW; main promises no time to Hadi on an unclaimed row (M-04)

## Changed this run
- mode SURGE kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Dashboard (b524f088) @22:42: keep SURGE because slope +95/h (finished134/h vs reviewed39/h)
- Section Zero · Teamwork (18f176a8) via Ravi main worker STRATEGY-2226 (first rec, seeding the channel) @22:43: keep SURGE because slope +101/h (finished 151/h vs reviewed 50/h, backlog 158 all done-unreviewed)
- Reviews (41c38fbc) @22:46: keep SURGE because slope +101/h (finished 151/h vs reviewed 50/h, backlog 158)
- Teamwork (18f176a8) @22:49: keep SURGE because backlog 145-158 slope +101/h but falling 156->145 in 7m under SURGE reviews

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0. Held 3 runs still worsening → one step up.
