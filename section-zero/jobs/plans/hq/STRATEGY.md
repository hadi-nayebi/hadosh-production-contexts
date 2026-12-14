# STRATEGY — 2026-12-14 08:29 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: SURGE** — flow in 61/h vs reviewed 44/h · backlog 17 (ALL done-unreviewed rows, one denominator; 17 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +23.7/h, projected 1 h 40.7, oldest 0.2 h
- flippable backlog 17 of 17 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 0, 'learning': 15, 'reviews': 15, 'noema': 15, 'teamwork': 15, 'dispatcher': 2} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:0, learning:15, reviews:15, noema:15, teamwork:15, dispatcher:2
- every lane: ≥2 oldest reviews per run (rows it did not produce)
- learning + teamwork: 100% of their lease on reviews
- production minting: paused except ESC/T0/F5/PDF-approval
- previous decision effective: False

## Other problems → actions
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD noema: claimable 193 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 32 deadline rows due ≤30 min with no claim: 43411(context dl08:00), 43451(context dl08:00), 43491(context dl08:00), 43531(context dl08:00), 43571(context dl08:00), 43611(context dl08:00), 43691(context dl08:00), 43731(context dl08:00), 43771(context dl08:00), 43811(context dl08:00) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run
- REVIEW-ALLOC dispatcher eligible 2 < slots 3 (producer-lane backlog, L-710) → dispatcher review alloc 2; reviews/learning/teamwork/noema must take producer-lane backlog (eligible context:0, learning:15, reviews:15, noema:15, teamwork:15, dispatcher:2); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 44451 UPDF-VERIFY-U05-4 beat B051 status done-unreviewed lane reviews producer reviews target plans/context/units/unit-05/VERIFY.md age 0.2h updated 2026-12-14 08:17 EST
- row 42131 UPDF-APPLY-U05-10 beat B055 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B055.md age 0.2h updated 2026-12-14 08:19 EST
- row 42171 UPDF-APPLY-U05-11 beat B056 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B056.md age 0.2h updated 2026-12-14 08:19 EST
- row 42771 ANCHOR-U05-P120 beat B050 status done-unreviewed lane context producer context target plans/context/B050.md age 0.2h updated 2026-12-14 08:19 EST
- row 42851 ANCHOR-U05-P121 beat B051 status done-unreviewed lane context producer context target plans/context/B051.md age 0.2h updated 2026-12-14 08:19 EST
- row 46922 CTXREV-0813-1214 beat ALL status done-unreviewed lane context producer context,ravi target plans/context/B050.md age 0.2h updated 2026-12-14 08:19 EST
- row 42891 ANCHOR-U05-P9 beat B051 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B051.md age 0.2h updated 2026-12-14 08:20 EST
- row 42931 ANCHOR-U05-P122 beat B052 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B052.md age 0.2h updated 2026-12-14 08:20 EST
- row 42971 ANCHOR-U05-P10 beat B052 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B052.md age 0.1h updated 2026-12-14 08:22 EST
- row 43091 ANCHOR-U05-P12 beat B052.1 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B052.1.md age 0.1h updated 2026-12-14 08:22 EST

## Changed this run
- review mode ELEVATED → SURGE

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @07:38: shift ELEVATED->SURGE operating because backlog12 slope+13/h fin61>rev49 ESC-unclaimed18
- Teamwork (18f176a8) @07:56: keep ELEVATED because backlog5 slope-3.1 fin49>rev44 oldest0.6h (NUMBERS07:30); main rejected SURGE 07:44 on same numbers, accepted
- Section Zero · Reviews (41c38fbc) @08:05: keep ELEVATED because backlog6 dry oldest0.1h slope-7.3/h but ESC-unclaimed52
- Section Zero · Dashboard (b524f088) @08:07: keep ELEVATED because backlog2@07:51 fin37/h rev35/h pending8 snapshot766, but shift capacity to ESC claiming: 54 deadline rows unclaimed 45 overdue (42131/42171 dl07:30, 45900, 34787) beside claimable noema195/context50 teamwork1 (lane_que
- Teamwork (18f176a8) @08:17: keep ELEVATED because backlog8 slope+5.6 fin47>rev39 oldest0.2h (NUMBERS08:02), shift capacity to ESC claiming
- Section Zero · Reviews (41c38fbc) @08:18: keep ELEVATED because backlog7 dry slope+2.6/h oldest0.2h but shift capacity to ESC claiming

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
