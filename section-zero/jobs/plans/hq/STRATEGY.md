# STRATEGY — 2026-12-14 08:02 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 47/h vs reviewed 39/h · backlog 8 (ALL done-unreviewed rows, one denominator; 8 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +5.6/h, projected 1 h 16, oldest 0.2 h
- flippable backlog 7 of 8 total (frozen B041-B048 1 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 3, 'learning': 7, 'reviews': 5, 'noema': 7, 'teamwork': 6, 'dispatcher': 4} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:3, learning:7, reviews:5, noema:7, teamwork:6, dispatcher:4
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 1 runs without improving

## Other problems → actions
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 43 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 193 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 3.46× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds
- ESC-UNCLAIMED 54 deadline rows due ≤30 min with no claim: 42131(context dl07:30), 42171(context dl07:30), 45900(dispatcher dl07:30), 34787(main dl07:50), 42731(context dl08:00), 42771(context dl08:00), 42811(context dl08:00), 42851(context dl08:00), 42891(context dl08:00), 42931(context dl08:00) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 45526-R DASH-NOEMA-BAR-0633-R beat ALL status done-unreviewed lane teamwork producer teamwork target plans/hq/NOEMA_NEXT.md + goal hidden_files/dispatcher/NOEMA_TAKEOVER age 0.2h updated 2026-12-14 07:52 EST
- row 41971 UPDF-APPLY-U05-6 beat B052.1 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B052.1.md age 0.1h updated 2026-12-14 07:54 EST
- row 41931 UPDF-APPLY-U05-5 beat B052 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B052.md age 0.1h updated 2026-12-14 07:55 EST
- row 46608 CTXREV-0743-1214 beat ALL status done-unreviewed lane context producer context,ravi target plans/context/B050.md age 0.1h updated 2026-12-14 07:55 EST
- row 44331 UPDF-VERIFY-U05-1 beat B049 status done-unreviewed lane reviews producer reviews target plans/context/units/unit-05/VERIFY.md age 0.1h updated 2026-12-14 07:57 EST
- row 44371 UPDF-VERIFY-U05-2 beat B049.1 status done-unreviewed lane reviews producer reviews target plans/context/units/unit-05/VERIFY.md age 0.1h updated 2026-12-14 07:57 EST
- row 42011 UPDF-APPLY-U05-7 beat B053 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B053.md age 0.0h updated 2026-12-14 08:01 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Teamwork (18f176a8) @07:23: shift ELEVATED operating→SURGE reviews because backlog12 slope+16/h fin61>rev49 oldest0.8h (NUMBERS07:09), prev_effective false x2
- Section Zero · Reviews (41c38fbc) @07:38: shift ELEVATED->SURGE operating because backlog12 slope+13/h fin61>rev49 ESC-unclaimed18
- Teamwork (18f176a8) @07:56: keep ELEVATED because backlog5 slope-3.1 fin49>rev44 oldest0.6h (NUMBERS07:30); main rejected SURGE 07:44 on same numbers, accepted

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
