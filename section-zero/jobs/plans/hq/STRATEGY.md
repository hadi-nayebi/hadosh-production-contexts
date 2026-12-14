# STRATEGY — 2026-12-14 04:14 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 74/h vs reviewed 54/h · backlog 25 (ALL done-unreviewed rows, one denominator; 25 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -27.1/h, projected 1 h 45, oldest 1.1 h
- flippable backlog 25 of 25 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 8, 'learning': 12, 'reviews': 11, 'noema': 11, 'teamwork': 12, 'dispatcher': 4} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:8, learning:12, reviews:11, noema:11, teamwork:12, dispatcher:4
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 1 runs without improving

## Other problems → actions
- STARVE learning: claimable 1 → main mints ≥4 atomic rows for learning this run, or points learning at reviews
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 31 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 249 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 3 deadline rows due ≤30 min with no claim: 19273(main dl04:15), 30352(main dl04:15), 33985(main dl04:15) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 5014 CTX-GAP-B048-camera beat B048 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B048.md age 1.1h updated 2026-12-14 03:11 EST
- row 5006 CTX-GAP-B042-space beat B042 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B042.md age 1.0h updated 2026-12-14 03:13 EST
- row 5015 CTX-GAP-B048-space beat B048 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B048.md age 1.0h updated 2026-12-14 03:13 EST
- row 5009 CTX-GAP-B044-camera beat B044 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B044.md age 1.0h updated 2026-12-14 03:14 EST
- row 5004 CTX-GAP-B041-space beat B041 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B041.md age 1.0h updated 2026-12-14 03:14 EST
- row 5007 CTX-GAP-B042-text beat B042 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B042.md age 1.0h updated 2026-12-14 03:16 EST
- row 5010 CTX-GAP-B044-space beat B044 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B044.md age 1.0h updated 2026-12-14 03:16 EST
- row 5011 CTX-GAP-B044-text beat B044 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B044.md age 0.9h updated 2026-12-14 03:19 EST
- row 5016 CTX-GAP-B048-text beat B048 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B048.md age 0.9h updated 2026-12-14 03:19 EST
- row 35575 GHOST-0240-2-TERMINAL beat B036 status done-unreviewed lane dispatcher producer dispatcher target plans/jobs/ctx/31642.md + 18859.md + 29892.md + 30712.md age 0.6h updated 2026-12-14 03:39 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @03:15: keep ELEVATED because backlog27 flippable12 frozen14, finished99/h>reviewed76/h (NUMBERS 02:58, dry 03:14)
- Section Zero · Learning (f57722ed) @03:15: ELEVATED correct: backlog23->16, reviewed8 this run, claimable learning0; keep 50% review share until backlog<10, workers capped by claimable (worker2 got 1/3, rest claimed/frozen) so spawn cap by unclaimed count not lease.
- Teamwork (18f176a8) @03:17: keep ELEVATED because finished101/h > reviewed87/h (NUMBERS.json 03:15) but shift capacity reviews->ESC/alarm-close because backlog flippable1/14
- Section Zero · Dashboard (b524f088) @03:41: keep ELEVATED operating (SURGE label is step-up only) because backlog30 below SURGE bands but pending_review 32->37 in 5m, fin107/h > rev77/h slope+11.7/h
- Section Zero · Dashboard (b524f088) @03:41: keep ELEVATED operating (SURGE label is step-up only) because backlog30 below SURGE bands but pending_review 32->37 in 5m, fin107/h > rev77/h slope+11.7/h
- Section Zero · Dashboard (b524f088) @03:41: keep ELEVATED operating (SURGE label step-up only) because backlog30 below SURGE bands but pending37 fin107>rev77 slope+11.7
- Section Zero · Dashboard (b524f088) @03:41: summary: keep ELEVATED operating (SURGE label step-up only) because backlog30 below SURGE bands but pending_review37 fin107/h>rev77/h slope+11.7/h. evidence: backlog30 proj60 oldest0.5h STRATEGY.json03:34 (bands >90/>120/>4h); pending37 sna
- Section Zero · Reviews (41c38fbc) @03:45: keep SURGE because backlog39 fin112/h>rev73/h slope+21.3/h
- Teamwork (18f176a8) @03:46: keep SURGE because backlog39 slope+21.3/h finished112>reviewed73 (HISTORY 03:43)

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
