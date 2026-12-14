# STRATEGY — 2026-12-14 03:34 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

**Review mode: SURGE** — flow in 107/h vs reviewed 77/h · backlog 30 (ALL done-unreviewed rows, one denominator; 30 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +11.7/h, projected 1 h 60, oldest 0.5 h
- flippable backlog 15 of 30 total (frozen B041-B048 15 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 0 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 7, 'learning': 15, 'reviews': 15, 'noema': 9, 'teamwork': 15, 'dispatcher': 0} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:7, learning:15, reviews:15, noema:9, teamwork:15, dispatcher:0
- every lane: ≥2 oldest reviews per run (rows it did not produce)
- learning + teamwork: 100% of their lease on reviews
- production minting: paused except ESC/T0/F5/PDF-approval
- previous decision effective: False

## Other problems → actions
- STARVE learning: claimable 0 → main mints ≥4 atomic rows for learning this run, or points learning at reviews
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD noema: claimable 216 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 0.95× CPUs → headroom: scale.py may add workers
- ESC-UNCLAIMED 4 deadline rows due ≤30 min with no claim: 30752(noema dl03:40), 19273(main dl03:50), 30352(main dl03:50), 33985(main dl03:50) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- REVIEW-ALLOC dispatcher eligible 0/30 (producer-lane backlog) → dispatcher review slots 0, overflow only; learning/reviews/teamwork must take the producer-lane backlog oldest-first (claim-review)
- REVIEW-ALLOC dispatcher eligible 0 < slots 3 (producer-lane backlog, L-710) → dispatcher review alloc 0; reviews/context/learning/teamwork/noema must take producer-lane backlog (eligible context:7, learning:15, reviews:15, noema:9, teamwork:15, dispatcher:0); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed (lanes take top-down; ESC-STRATEGY-OLDEST-2250)
- row 13168 ASSET-U04-TRAY-AXES age 0.5h updated 2026-12-14 03:06 EST
- row 5003 CTX-GAP-B041-camera age 0.4h updated 2026-12-14 03:09 EST
- row 14150 TX-B046-R age 0.4h updated 2026-12-14 03:10 EST
- row 5013 CTX-GAP-B047-camera age 0.4h updated 2026-12-14 03:10 EST
- row 5005 CTX-GAP-B042-camera age 0.4h updated 2026-12-14 03:11 EST
- row 5008 CTX-GAP-B043-camera age 0.4h updated 2026-12-14 03:11 EST
- row 5014 CTX-GAP-B048-camera age 0.4h updated 2026-12-14 03:11 EST
- row 5006 CTX-GAP-B042-space age 0.4h updated 2026-12-14 03:13 EST
- row 5015 CTX-GAP-B048-space age 0.4h updated 2026-12-14 03:13 EST
- row 5009 CTX-GAP-B044-camera age 0.3h updated 2026-12-14 03:14 EST

## Changed this run
- review mode ELEVATED → SURGE

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Dashboard (b524f088) @02:40: shift NORMAL→ELEVATED operating because finished101/h > reviewed70/h slope+7.5/h backlog31→pending35 (last dash-rec-0152 rejection at backlog27 was overtaken: adopted ELEVATED op. 02:17/02:31, dashboard v148 now shows operating_mode)
- Section Zero · Reviews (41c38fbc) @02:45: shift NORMAL->ELEVATED operating because finished112/h>reviewed76/h backlog36
- Teamwork (18f176a8) @02:46: keep ELEVATED because backlog32 finished113/h > reviewed81/h slope-15.5/h oldest0.6h (NUMBERS02:44), mode flipped NORMAL->ELEVATED 02:44
- Section Zero · Reviews (41c38fbc) @03:15: keep ELEVATED because backlog27 flippable12 frozen14, finished99/h>reviewed76/h (NUMBERS 02:58, dry 03:14)
- Section Zero · Learning (f57722ed) @03:15: ELEVATED correct: backlog23->16, reviewed8 this run, claimable learning0; keep 50% review share until backlog<10, workers capped by claimable (worker2 got 1/3, rest claimed/frozen) so spawn cap by unclaimed count not lease.
- Teamwork (18f176a8) @03:17: keep ELEVATED because finished101/h > reviewed87/h (NUMBERS.json 03:15) but shift capacity reviews->ESC/alarm-close because backlog flippable1/14

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
