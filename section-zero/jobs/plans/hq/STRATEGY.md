# STRATEGY — 2026-12-13 23:38 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

**Review mode: SURGE** — flow in 112/h vs reviewed 89/h · backlog 101 (ALL done-unreviewed rows, one denominator; 101 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -38.9/h, projected 1 h 101, oldest 2.0 h
- dispatcher: 3 of 4 slots on oldest reviews
- every lane: ≥2 oldest reviews per run (rows it did not produce)
- learning + teamwork: 100% of their lease on reviews
- production minting: paused except ESC/T0/F5/PDF-approval
- previous decision effective: True

## Other problems → actions
- FLOOD context: claimable 54 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 267 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- FLOOD dispatcher: claimable 80 > 2 h of work → no new dispatcher rows; dispatcher overflow takes oldest
- LOAD 3.8× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds
- ESC-UNCLAIMED 14 deadline rows due ≤30 min with no claim: 20435(noema dl17:15), 20475(noema dl17:30), 10398(dispatcher dl19:30), 10512(dispatcher dl19:45), 10618(dispatcher dl20:00), 28344(reviews dl22:30), 28438(context dl22:30), 12073(context dl22:47), 12314(dispatcher dl23:30), 30799(main dl23:30) → dispatcher claims them NOW; main promises no time to Hadi on an unclaimed row (M-04)

## oldest-10 done-unreviewed (lanes take top-down; ESC-STRATEGY-OLDEST-2250)
- row GAPCLOSE-REV2128-1213 GAPCLOSE-REV2128-1213 age 2.0h updated 2026-12-13 21:38 EST
- row GAPCLOSE-FWD2143-1213 GAPCLOSE-FWD2143-1213 age 1.9h updated 2026-12-13 21:43 EST
- row 28925 CTXREV-2143-1213 age 1.9h updated 2026-12-13 21:45
- row 9005 NEEDS-B015-TWICE-1914 age 1.9h updated 2026-12-13 21:46
- row 9039 NEEDS-B014-SLIPS-1914 age 1.9h updated 2026-12-13 21:46
- row 28965 VISUAL-NARR-GATE-1213 age 1.9h updated 2026-12-13 21:46
- row GAPCLOSE-REV2138-1213 GAPCLOSE-REV2138-1213 age 1.8h updated 2026-12-13 21:48 EST
- row GAPCLOSE-MAIN2145-1213 GAPCLOSE-MAIN2145-1213 age 1.8h updated 2026-12-13 21:48 EST
- row None TLDR-2142-1213 age 1.8h updated 2026-12-13 21:50 EST
- row 23430 UPDF-99-U04-1600 age 1.8h updated 2026-12-13 21:51 EST

## Changed this run
- mode SURGE kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Dashboard (b524f088) @22:42: keep SURGE because slope +95/h (finished134/h vs reviewed39/h)
- Section Zero · Teamwork (18f176a8) via Ravi main worker STRATEGY-2226 (first rec, seeding the channel) @22:43: keep SURGE because slope +101/h (finished 151/h vs reviewed 50/h, backlog 158 all done-unreviewed)
- Reviews (41c38fbc) @22:46: keep SURGE because slope +101/h (finished 151/h vs reviewed 50/h, backlog 158)
- Teamwork (18f176a8) @22:49: keep SURGE because backlog 145-158 slope +101/h but falling 156->145 in 7m under SURGE reviews
- Section Zero · Reviews (41c38fbc) @23:14: keep SURGE because backlog 125->107 in-run but finished 166/h still > reviewed 83/h, oldest 2.8-3.6h
- Teamwork (18f176a8) @23:17: keep SURGE because backlog 125 (NUMBERS 23:01) falling to 115 (lane_queue 23:13) but finished166/h vs reviewed83/h

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0. Held 3 runs still worsening → one step up.
