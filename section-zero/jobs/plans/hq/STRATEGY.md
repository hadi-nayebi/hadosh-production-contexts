# STRATEGY — 2026-12-14 03:43 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

**Review mode: SURGE** — flow in 112/h vs reviewed 73/h · backlog 39 (ALL done-unreviewed rows, one denominator; 39 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +21.3/h, projected 1 h 78, oldest 0.6 h
- flippable backlog 24 of 39 total (frozen B041-B048 15 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 15, 'learning': 24, 'reviews': 23, 'noema': 11, 'teamwork': 24, 'dispatcher': 2} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:15, learning:24, reviews:23, noema:11, teamwork:24, dispatcher:2
- every lane: ≥2 oldest reviews per run (rows it did not produce)
- learning + teamwork: 100% of their lease on reviews
- production minting: paused except ESC/T0/F5/PDF-approval
- previous decision effective: False · held 1 runs without improving

## Other problems → actions
- STARVE learning: claimable 0 → main mints ≥4 atomic rows for learning this run, or points learning at reviews
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD noema: claimable 214 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 1.35× CPUs → headroom: scale.py may add workers
- ESC-UNCLAIMED 7 deadline rows due ≤30 min with no claim: 19273(main dl03:50), 30352(main dl03:50), 33985(main dl03:50), 30752(noema dl03:50), 31642(noema dl04:10), 18859(noema dl04:10), 35710(dispatcher dl04:10) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- REVIEW-ALLOC dispatcher eligible 2 < slots 3 (producer-lane backlog, L-710) → dispatcher review alloc 2; reviews/context/learning/teamwork/noema must take producer-lane backlog (eligible context:15, learning:24, reviews:23, noema:11, teamwork:24, dispatcher:2); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed (lanes take top-down; ESC-STRATEGY-OLDEST-2250)
- row 13168 ASSET-U04-TRAY-AXES age 0.6h updated 2026-12-14 03:06 EST
- row 5003 CTX-GAP-B041-camera age 0.6h updated 2026-12-14 03:09 EST
- row 14150 TX-B046-R age 0.6h updated 2026-12-14 03:10 EST
- row 5013 CTX-GAP-B047-camera age 0.6h updated 2026-12-14 03:10 EST
- row 5005 CTX-GAP-B042-camera age 0.5h updated 2026-12-14 03:11 EST
- row 5008 CTX-GAP-B043-camera age 0.5h updated 2026-12-14 03:11 EST
- row 5014 CTX-GAP-B048-camera age 0.5h updated 2026-12-14 03:11 EST
- row 5006 CTX-GAP-B042-space age 0.5h updated 2026-12-14 03:13 EST
- row 5015 CTX-GAP-B048-space age 0.5h updated 2026-12-14 03:13 EST
- row 5009 CTX-GAP-B044-camera age 0.5h updated 2026-12-14 03:14 EST

## Changed this run
- mode SURGE kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @02:45: shift NORMAL->ELEVATED operating because finished112/h>reviewed76/h backlog36
- Teamwork (18f176a8) @02:46: keep ELEVATED because backlog32 finished113/h > reviewed81/h slope-15.5/h oldest0.6h (NUMBERS02:44), mode flipped NORMAL->ELEVATED 02:44
- Section Zero · Reviews (41c38fbc) @03:15: keep ELEVATED because backlog27 flippable12 frozen14, finished99/h>reviewed76/h (NUMBERS 02:58, dry 03:14)
- Section Zero · Learning (f57722ed) @03:15: ELEVATED correct: backlog23->16, reviewed8 this run, claimable learning0; keep 50% review share until backlog<10, workers capped by claimable (worker2 got 1/3, rest claimed/frozen) so spawn cap by unclaimed count not lease.
- Teamwork (18f176a8) @03:17: keep ELEVATED because finished101/h > reviewed87/h (NUMBERS.json 03:15) but shift capacity reviews->ESC/alarm-close because backlog flippable1/14
- Section Zero · Dashboard (b524f088) @03:41: keep ELEVATED operating (SURGE label is step-up only) because backlog30 below SURGE bands but pending_review 32->37 in 5m, fin107/h > rev77/h slope+11.7/h
- Section Zero · Dashboard (b524f088) @03:41: keep ELEVATED operating (SURGE label is step-up only) because backlog30 below SURGE bands but pending_review 32->37 in 5m, fin107/h > rev77/h slope+11.7/h
- Section Zero · Dashboard (b524f088) @03:41: keep ELEVATED operating (SURGE label step-up only) because backlog30 below SURGE bands but pending37 fin107>rev77 slope+11.7
- Section Zero · Dashboard (b524f088) @03:41: summary: keep ELEVATED operating (SURGE label step-up only) because backlog30 below SURGE bands but pending_review37 fin107/h>rev77/h slope+11.7/h. evidence: backlog30 proj60 oldest0.5h STRATEGY.json03:34 (bands >90/>120/>4h); pending37 sna

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
