# STRATEGY — 2026-12-14 06:39 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 63/h vs reviewed 59/h · backlog 4 (ALL done-unreviewed rows, one denominator; 4 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +0.0/h, projected 1 h 8, oldest 0.3 h
- flippable backlog 4 of 4 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 0 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 3, 'learning': 4, 'reviews': 4, 'noema': 4, 'teamwork': 4, 'dispatcher': 0} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:3, learning:4, reviews:4, noema:4, teamwork:4, dispatcher:0
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 61 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 206 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 3.19× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds
- ESC-UNCLAIMED 7 deadline rows due ≤30 min with no claim: 34787(main dl06:41), 37317-R(reviews dl06:43), 41091(reviews dl07:00), TLDR-0557-1214-R(context dl07:00), 45319(main dl07:00), 45359(context dl07:00), 45439(reviews dl07:00) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- REVIEW-ALLOC dispatcher eligible 0/4 (producer-lane backlog) → dispatcher review slots 0, overflow only; learning/reviews/noema must take the producer-lane backlog oldest-first (claim-review)
- REVIEW-ALLOC dispatcher eligible 0 < slots 2 (producer-lane backlog, L-710) → dispatcher review alloc 0; reviews/context/learning/teamwork/noema must take producer-lane backlog (eligible context:3, learning:4, reviews:4, noema:4, teamwork:4, dispatcher:0); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 44891 ESC-HQ-FRESH-GATE-0610 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/hq_append.py (HQ gate) age 0.3h updated 2026-12-14 06:23
- row 39971 ESC-B021-VERIFY-0430 beat B021 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/units/unit-03/VERIFY.md age 0.1h updated 2026-12-14 06:31 EST
- row 45279 ESC-HQ-SIMILARITY-GATE-0620 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/hq_append.py + hq/noema/drive_send.py gate age 0.1h updated 2026-12-14 06:32 EST
- row 42331 ANCHOR-U05-P2 beat B049 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B049.md age 0.1h updated 2026-12-14 06:34 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Dashboard (b524f088) @05:40: keep ELEVATED because backlog8 slope-1.9/h finished85/h>reviewed77/h but pending_review rose 10->11 and ESC rows due
- Teamwork (18f176a8) @05:45: shift ELEVATED→SURGE because dry backlog11 oldest0.9h fin73/h>rev64/h slope0 (STRATEGY05:41 backlog9)
- Section Zero · Reviews (41c38fbc) @05:47: shift ELEVATED->SURGE operating because backlog12 dry oldest0.9h finished77/h>reviewed66/h and ESC past dl
- Teamwork (18f176a8) @06:19: keep ELEVATED because backlog7 oldest0.2h slope-8/h (NUMBERS06:14); SURGE rejected 06:09 was right, backlog fell 11->4->7 oldest0.9->0.2
- Section Zero · Reviews (41c38fbc) @06:21: shift ELEVATED->SURGE operating because backlog7 dry oldest0.2h ESC-unclaimed11

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
