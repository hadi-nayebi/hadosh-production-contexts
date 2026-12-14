# STRATEGY — 2026-12-14 12:17 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: NORMAL** — flow in 49/h vs reviewed 49/h · backlog 0 (ALL done-unreviewed rows, one denominator; 0 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -6.7/h, projected 1 h 0, oldest 0 h
- flippable backlog 0 of 0 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 0 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 0, 'learning': 0, 'reviews': 0, 'noema': 0, 'teamwork': 0, 'dispatcher': 0} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:0, learning:0, reviews:0, noema:0, teamwork:0, dispatcher:0
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- STARVE dispatcher: claimable 0 → main mints ≥16 atomic rows for dispatcher this run, or points dispatcher at reviews
- LOAD 3.27× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds
- ESC-UNCLAIMED 2 deadline rows due ≤30 min with no claim: 45051(main dl12:40), 49500(noema dl12:45) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC-FROZEN-PROOF 1 frozen/not-released rows due ≤30 min: 2400(context dl12:30) → main owes proof/release decision by dl; do NOT claim the row (GATE-ESC-FROZEN-PROOF-1213)
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run
- REVIEW-ALLOC dispatcher eligible 0 < slots 1 (producer-lane backlog, L-710) → dispatcher review alloc 0; no lane must take producer-lane backlog (eligible context:0, learning:0, reviews:0, noema:0, teamwork:0, dispatcher:0); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- none

## Changed this run
- review mode ELEVATED → NORMAL

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Dashboard (b524f088) @11:40: keep ELEVATED because backlog5@11:32 slope-15 fin57 rev52 oldest0.4h, shift capacity to main ESC/ear + noema overflow
- Teamwork (18f176a8) @11:47: keep ELEVATED, shift capacity reviews->main ESC/ear + gate claiming because backlog5@11:32 slope-15 but dry backlog12 eligible all-0 and ESC-UNCLAIMED 3
- Section Zero · Reviews (41c38fbc) @11:48: keep ELEVATED because backlog12 dry slope-14.5 oldest0.3h, shift capacity to ESC claiming
- Teamwork (18f176a8) @12:16: shift ELEVATED->NORMAL reviews, capacity to main ear/proof + noema overflow because backlog7->0 claim-review unfillable, dry backlog2 slope-4.1

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
