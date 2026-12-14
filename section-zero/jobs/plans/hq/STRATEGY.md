# STRATEGY — 2026-12-14 08:17 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 57/h vs reviewed 47/h · backlog 10 (ALL done-unreviewed rows, one denominator; 10 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +6.4/h, projected 1 h 20, oldest 0.2 h
- flippable backlog 9 of 10 total (frozen B041-B048 1 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 4, 'learning': 7, 'reviews': 6, 'noema': 8, 'teamwork': 7, 'dispatcher': 6} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:4, learning:7, reviews:6, noema:8, teamwork:7, dispatcher:6
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 2 runs without improving

## Other problems → actions
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 37 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 193 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 46 deadline rows due ≤30 min with no claim: 45900(dispatcher dl07:30), 42891(context dl08:00), 42931(context dl08:00), 42971(context dl08:00), 43011(context dl08:00), 43051(context dl08:00), 43091(context dl08:00), 43131(context dl08:00), 43171(context dl08:00), 43211(context dl08:00) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 2 escalation rows past deadline → dispatcher takes them first; main checks why same run

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 42731 ANCHOR-U05-P7 beat B050 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B050.md age 0.0h updated 2026-12-14 08:16 EST
- row 42811 ANCHOR-U05-P8 beat B051 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B051.md age 0.0h updated 2026-12-14 08:16 EST
- row 46749 GATE-COMM-ALARM-AUTOCLAIM-0744 beat ALL status done-unreviewed lane learning producer learning target plans/context/comm_audit.py age 0.0h updated 2026-12-14 08:16 EST
- row 46194 GATE-REVIEW-CLAIM-FLIP-0713 beat ALL status done-unreviewed lane learning producer learning target plans/context/jobcommit.py age 0.0h updated 2026-12-14 08:17 EST
- row 44411 UPDF-VERIFY-U05-3 beat B050 status done-unreviewed lane reviews producer reviews target plans/context/units/unit-05/VERIFY.md age 0.0h updated 2026-12-14 08:17 EST
- row 44451 UPDF-VERIFY-U05-4 beat B051 status done-unreviewed lane reviews producer reviews target plans/context/units/unit-05/VERIFY.md age 0.0h updated 2026-12-14 08:17 EST
- row 46702 ESC-NOEMA-FLIPCREDIT-0744 beat ALL status done-unreviewed lane teamwork producer teamwork target plans/hq/NOEMA_NEXT.md + dashboard snapshot noema_effect age -0.0h updated 2026-12-14 08:18 EST
- row 42771 ANCHOR-U05-P120 beat B050 status done-unreviewed lane context producer context target plans/context/B050.md age -0.0h updated 2026-12-14 08:20 EST
- row 42851 ANCHOR-U05-P121 beat B051 status done-unreviewed lane context producer context target plans/context/B051.md age -0.0h updated 2026-12-14 08:20 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Teamwork (18f176a8) @07:23: shift ELEVATED operating→SURGE reviews because backlog12 slope+16/h fin61>rev49 oldest0.8h (NUMBERS07:09), prev_effective false x2
- Section Zero · Reviews (41c38fbc) @07:38: shift ELEVATED->SURGE operating because backlog12 slope+13/h fin61>rev49 ESC-unclaimed18
- Teamwork (18f176a8) @07:56: keep ELEVATED because backlog5 slope-3.1 fin49>rev44 oldest0.6h (NUMBERS07:30); main rejected SURGE 07:44 on same numbers, accepted
- Section Zero · Reviews (41c38fbc) @08:05: keep ELEVATED because backlog6 dry oldest0.1h slope-7.3/h but ESC-unclaimed52
- Section Zero · Dashboard (b524f088) @08:07: keep ELEVATED because backlog2@07:51 fin37/h rev35/h pending8 snapshot766, but shift capacity to ESC claiming: 54 deadline rows unclaimed 45 overdue (42131/42171 dl07:30, 45900, 34787) beside claimable noema195/context50 teamwork1 (lane_que
- Teamwork (18f176a8) @08:17: keep ELEVATED because backlog8 slope+5.6 fin47>rev39 oldest0.2h (NUMBERS08:02), shift capacity to ESC claiming

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
