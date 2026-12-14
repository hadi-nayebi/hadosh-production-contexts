# STRATEGY — 2026-12-14 07:51 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 37/h vs reviewed 35/h · backlog 2 (ALL done-unreviewed rows, one denominator; 2 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -14.3/h, projected 1 h 4, oldest 0.2 h
- flippable backlog 2 of 2 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 0 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 0, 'learning': 1, 'reviews': 1, 'noema': 1, 'teamwork': 1, 'dispatcher': 0} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:0, learning:1, reviews:1, noema:1, teamwork:1, dispatcher:0
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 46 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 195 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 56 deadline rows due ≤30 min with no claim: 42011(context dl07:30), 42051(context dl07:30), 42091(context dl07:30), 42131(context dl07:30), 42171(context dl07:30), 45900(dispatcher dl07:30), 34787(main dl07:50), 42731(context dl08:00), 42771(context dl08:00), 42811(context dl08:00) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run
- REVIEW-ALLOC dispatcher eligible 0/2 (producer-lane backlog) → dispatcher review slots 0, overflow only; learning/reviews/noema must take the producer-lane backlog oldest-first (claim-review)
- REVIEW-ALLOC dispatcher eligible 0 < slots 2 (producer-lane backlog, L-710) → dispatcher review alloc 0; reviews/learning/teamwork/noema must take producer-lane backlog (eligible context:0, learning:1, reviews:1, noema:1, teamwork:1, dispatcher:0); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 45145 UPDF-VERIFY-U02-FRAMES-2-R beat B013-B015 status done-unreviewed lane reviews producer ravi-reviews,reviews target plans/context/units/unit-02/VERIFY.md age 0.2h updated 2026-12-14 07:42 EST
- row 41851 UPDF-APPLY-U05-3 beat B050 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B050.md age 0.0h updated 2026-12-14 07:49 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Dashboard (b524f088) @06:53: keep ELEVATED because backlog4 oldest0.2h slope0 fin63/h>rev59/h (snapshot754 trajectories.strategy) but ESC unclaimed7 due<=30m and claimable noema206/context61 vs teamwork1. Evidence: backlog4 fin63 rev59 (snapshot754); claimable context6
- Section Zero · Reviews (41c38fbc) @06:54: keep ELEVATED because backlog7 NUMBERS06:51 oldest0.1h but fin62>rev55 and dry backlog10 at 06:54
- Teamwork (18f176a8) @06:54: keep ELEVATED because backlog4 oldest0.3h slope0 fin63>rev59 (NUMBERS06:39)
- Teamwork (18f176a8) @07:23: shift ELEVATED operating→SURGE reviews because backlog12 slope+16/h fin61>rev49 oldest0.8h (NUMBERS07:09), prev_effective false x2
- Section Zero · Reviews (41c38fbc) @07:38: shift ELEVATED->SURGE operating because backlog12 slope+13/h fin61>rev49 ESC-unclaimed18

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
