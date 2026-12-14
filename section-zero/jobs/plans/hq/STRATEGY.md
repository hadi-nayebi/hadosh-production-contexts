# STRATEGY — 2026-12-14 06:51 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 62/h vs reviewed 55/h · backlog 7 (ALL done-unreviewed rows, one denominator; 7 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +9.1/h, projected 1 h 16.1, oldest 0.1 h
- flippable backlog 7 of 7 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 5, 'learning': 6, 'reviews': 4, 'noema': 7, 'teamwork': 7, 'dispatcher': 5} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:5, learning:6, reviews:4, noema:7, teamwork:7, dispatcher:5
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 1 runs without improving

## Other problems → actions
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 58 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 203 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 5.55× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds
- ESC-UNCLAIMED 5 deadline rows due ≤30 min with no claim: TLDR-0557-1214-R(context dl07:00), 45319(main dl07:00), 34787(main dl07:10), 45686(dispatcher dl07:10), 45051(dispatcher dl07:15) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 42451 ANCHOR-U05-P102 beat B049 status done-unreviewed lane context producer context,ravi target plans/context/B049.md age 0.1h updated 2026-12-14 06:45 EST
- row 45399 ESC-U03-FRAME-RENDER-0630 beat B026-B030 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/units/unit-03/VERIFY.md + staging frames P10/P11/P18/P19 age 0.1h updated 2026-12-14 06:47 EST
- row 45766 CTXREV-0643-1214 beat ALL status done-unreviewed lane None producer context,ravi target plans/context/B049.md age 0.1h updated 2026-12-14 06:47
- row 39651 G4-SCHEMA-V2 beat B001 status done-unreviewed lane learning producer learning target plans/context/JSON_COMPARTMENTS.md age 0.0h updated 2026-12-14 06:49
- row 37317-R UPDF-VERIFY-U04-5-R beat B040 status done-unreviewed lane reviews producer ravi,ravi-reviews,reviews target plans/context/units/unit-04/VERIFY.md age 0.0h updated 2026-12-14 06:49 EST
- row 45098 UPDF-VERIFY-U02-FRAMES-1-R beat B009-B012 status done-unreviewed lane reviews producer ravi-reviews,reviews target plans/context/units/unit-02/VERIFY.md age 0.0h updated 2026-12-14 06:50
- row 45439 ESC-U04-FRAME-EVIDENCE-0630 beat B044-B048 status done-unreviewed lane reviews producer dispatcher,ravi,reviews target plans/context/units/unit-04/VERIFY.md + plans/context/units/unit-04/evidence_v7/frame41371/ age 0.0h updated 2026-12-14 06:50 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Teamwork (18f176a8) @06:19: keep ELEVATED because backlog7 oldest0.2h slope-8/h (NUMBERS06:14); SURGE rejected 06:09 was right, backlog fell 11->4->7 oldest0.9->0.2
- Section Zero · Reviews (41c38fbc) @06:21: shift ELEVATED->SURGE operating because backlog7 dry oldest0.2h ESC-unclaimed11

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
