# STRATEGY — 2026-12-14 06:27 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 74/h vs reviewed 67/h · backlog 7 (ALL done-unreviewed rows, one denominator; 7 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +1.6/h, projected 1 h 14, oldest 0.2 h
- flippable backlog 6 of 7 total (frozen B041-B048 1 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 5, 'learning': 5, 'reviews': 6, 'noema': 6, 'teamwork': 6, 'dispatcher': 2} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:5, learning:5, reviews:6, noema:6, teamwork:6, dispatcher:2
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 1 runs without improving

## Other problems → actions
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 62 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 207 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 3 deadline rows due ≤30 min with no claim: 34787(main dl06:41), 37317-R(reviews dl06:43), 45319(main dl06:50) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 41171 GATE-BODY-FUTURE-STAMP-0543 beat ALL status done-unreviewed lane learning producer learning,noema-learning,ravi target plans/context/jobcommit.py age 0.2h updated 2026-12-14 06:18 EST
- row 44811 ESC-ALT2-B002-APPLY-0610 beat B002 status done-unreviewed lane dispatcher producer dispatcher,ravi target staging muse/sz-next system/scenes/section-zero/alt-u01-2.json + asset alt-u01-2-b002-ravi (parent 25937) age 0.1h updated 2026-12-14 06:19 EST
- row 44851 ESC-GATE-DEDUPE-REDO-0610 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/hq_append.py age 0.1h updated 2026-12-14 06:20 EST
- row 45011 CTXREV-0613-1214 beat ALL status done-unreviewed lane None producer context,ravi target plans/context/B048.md age 0.1h updated 2026-12-14 06:20 EST
- row 44931 ESC-ROWMINT-GATE-0610 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/rowmint.py age 0.1h updated 2026-12-14 06:21
- row 44891 ESC-HQ-FRESH-GATE-0610 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/hq_append.py (HQ gate) age 0.1h updated 2026-12-14 06:23

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Dashboard (b524f088) @05:40: keep ELEVATED because backlog8 slope-1.9/h finished85/h>reviewed77/h but pending_review rose 10->11 and ESC rows due
- Teamwork (18f176a8) @05:45: shift ELEVATED→SURGE because dry backlog11 oldest0.9h fin73/h>rev64/h slope0 (STRATEGY05:41 backlog9)
- Section Zero · Reviews (41c38fbc) @05:47: shift ELEVATED->SURGE operating because backlog12 dry oldest0.9h finished77/h>reviewed66/h and ESC past dl
- Teamwork (18f176a8) @06:19: keep ELEVATED because backlog7 oldest0.2h slope-8/h (NUMBERS06:14); SURGE rejected 06:09 was right, backlog fell 11->4->7 oldest0.9->0.2
- Section Zero · Reviews (41c38fbc) @06:21: shift ELEVATED->SURGE operating because backlog7 dry oldest0.2h ESC-unclaimed11

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
