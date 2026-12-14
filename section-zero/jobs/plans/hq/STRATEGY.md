# STRATEGY — 2026-12-13 22:48 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

**Review mode: SURGE** — flow in 159/h vs reviewed 63/h · backlog 145 (ALL done-unreviewed rows, one denominator; 145 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +96.0/h, projected 1 h 241.0, oldest 4.0 h
- dispatcher: 3 of 4 slots on oldest reviews
- every lane: ≥2 oldest reviews per run (rows it did not produce)
- learning + teamwork: 100% of their lease on reviews
- production minting: paused except ESC/T0/F5/PDF-approval
- previous decision effective: True

## Other problems → actions
- STARVE learning: claimable 0 → main mints ≥4 atomic rows for learning this run, or points learning at reviews
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 53 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 269 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- FLOOD dispatcher: claimable 82 > 2 h of work → no new dispatcher rows; dispatcher overflow takes oldest
- LOAD 3.49× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds
- ESC 3 escalation rows past deadline → dispatcher takes them first; main checks why same run

## Changed this run
- mode SURGE kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Dashboard (b524f088) @22:42: keep SURGE because slope +95/h (finished134/h vs reviewed39/h)
- Section Zero · Teamwork (18f176a8) via Ravi main worker STRATEGY-2226 (first rec, seeding the channel) @22:43: keep SURGE because slope +101/h (finished 151/h vs reviewed 50/h, backlog 158 all done-unreviewed)
- Reviews (41c38fbc) @22:46: keep SURGE because slope +101/h (finished 151/h vs reviewed 50/h, backlog 158)

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0. Held 3 runs still worsening → one step up.
