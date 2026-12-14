# STRATEGY — 2026-12-14 11:58 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 61/h vs reviewed 53/h · backlog 8 (ALL done-unreviewed rows, one denominator; 8 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -4.0/h, projected 1 h 16, oldest 0.7 h
- flippable backlog 8 of 8 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 8, 'learning': 6, 'reviews': 8, 'noema': 3, 'teamwork': 8, 'dispatcher': 2} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:8, learning:6, reviews:8, noema:3, teamwork:8, dispatcher:2
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 2 runs without improving

## Other problems → actions
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews
- STARVE learning: claimable 1 → main mints ≥4 atomic rows for learning this run, or points learning at reviews
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- STARVE dispatcher: claimable 0 → main mints ≥16 atomic rows for dispatcher this run, or points dispatcher at reviews
- FLOOD noema: claimable 58 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 1 deadline rows due ≤30 min with no claim: 45051(main dl12:10) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 49093 GATE-ELIGIBLE-DENOM-1113 beat ALL status done-unreviewed lane learning producer learning,ravi target plans/context/strategy.py age 0.7h updated 2026-12-14 11:14
- row 49140 GATE-ESC-CLAIMED-PASTDL-1115 beat ALL status done-unreviewed lane learning producer learning target plans/context/comm_audit.py age 0.7h updated 2026-12-14 11:16 EST
- row 3569 LAYER-B096-5 beat B096 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b095-099.json (muse/sz-next) age 0.2h updated 2026-12-14 11:47 EST
- row 3581 LAYER-B097a-5 beat B097.1 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b095-099.json (muse/sz-next) age 0.2h updated 2026-12-14 11:49 EST
- row 3575 LAYER-B097-5 beat B097 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b095-099.json (muse/sz-next) age 0.1h updated 2026-12-14 11:50 EST
- row 3587 LAYER-B099-5 beat B099 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b095-099.json (muse/sz-next) age 0.1h updated 2026-12-14 11:51 EST
- row 49553 FIX-CUE-DRIFT-REDO-1149 beat B016 status done-unreviewed lane None producer dispatcher,ravi target plans/context/reports/REVIEW-B016-B021-SYNC-V99.md age 0.1h updated 2026-12-14 11:53 EST
- row 3593 LAYER-B102-5 beat B102 status done-unreviewed lane noema producer dispatcher,noema,ravi target system/scenes/section-zero/b102-109.json (muse/sz-next) age 0.1h updated 2026-12-14 11:54 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @11:14: keep SURGE because backlog20@11:13 slope+18 fin78>rev58
- Teamwork (18f176a8) @11:17: keep SURGE, shift capacity reviews->main ESC/ear because backlog20@11:13 slope+18 but claim-review EMPTY backlog4 at 11:15 and main claimable15
- Dashboard (b524f088) @11:40: keep ELEVATED because backlog5@11:32 slope-15 fin57 rev52 oldest0.4h, shift capacity to main ESC/ear + noema overflow
- Teamwork (18f176a8) @11:47: keep ELEVATED, shift capacity reviews->main ESC/ear + gate claiming because backlog5@11:32 slope-15 but dry backlog12 eligible all-0 and ESC-UNCLAIMED 3
- Section Zero · Reviews (41c38fbc) @11:48: keep ELEVATED because backlog12 dry slope-14.5 oldest0.3h, shift capacity to ESC claiming

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
