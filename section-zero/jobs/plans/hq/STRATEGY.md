# STRATEGY — 2026-12-14 03:58 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 93/h vs reviewed 70/h · backlog 23 (ALL done-unreviewed rows, one denominator; 23 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -6.0/h, projected 1 h 46, oldest 0.8 h
- flippable backlog 10 of 23 total (frozen B041-B048 13 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 8, 'learning': 10, 'reviews': 10, 'noema': 6, 'teamwork': 10, 'dispatcher': 1} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:8, learning:10, reviews:10, noema:6, teamwork:10, dispatcher:1
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE learning: claimable 1 → main mints ≥4 atomic rows for learning this run, or points learning at reviews
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 33 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 213 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 6 deadline rows due ≤30 min with no claim: 31642(noema dl04:10), 18859(noema dl04:10), 19273(main dl04:15), 30352(main dl04:15), 33985(main dl04:15), 30712(noema dl04:20) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- REVIEW-ALLOC dispatcher eligible 1 < slots 2 (producer-lane backlog, L-710) → dispatcher review alloc 1; reviews/context/learning/teamwork/noema must take producer-lane backlog (eligible context:8, learning:10, reviews:10, noema:6, teamwork:10, dispatcher:1); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 1606 CTX-ASSET-B001 beat B001 status done-unreviewed lane noema producer dispatcher,noema,ravi target plans/context/B001.md age 0.4h updated 2026-12-14 03:37 EST
- row 1623 CTX-ASSET-B018 beat B018 status done-unreviewed lane noema producer dispatcher,noema,ravi target plans/context/B018.md age 0.3h updated 2026-12-14 03:39 EST
- row 35575 GHOST-0240-2-TERMINAL beat B036 status done-unreviewed lane dispatcher producer dispatcher target plans/jobs/ctx/31642.md + 18859.md + 29892.md + 30712.md age 0.3h updated 2026-12-14 03:39 EST
- row 1622 CTX-ASSET-B017 beat B017 status done-unreviewed lane noema producer dispatcher,noema,ravi target plans/context/B017.md age 0.3h updated 2026-12-14 03:41 EST
- row 29892 UPDF-VERIFY-U03-FRAMES-1-R beat B021 status done-unreviewed lane dispatcher producer dispatcher,ravi target staging b021-025 fragment via stage_writer.py (B021 tray boats/labels visibility) age 0.2h updated 2026-12-14 03:48 EST
- row 35750 CTXREV-0343-1214 beat ALL status done-unreviewed lane None producer context,ravi target plans/context/rolling.py age 0.2h updated 2026-12-14 03:48 EST
- row UPDF-FIX-U14P11-1214 UPDF-FIX-U14P11-1214 beat B107.2 status done-unreviewed lane None producer context,dispatcher,noema target plans/context/units/unit-14/ P11 panel + v4 PDF (Drive readback sha+bytes) age 0.2h updated 2026-12-14 03:49 EST
- row 35710 ESC-GH-PREFETCH-0340 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/strategy.py (STRATEGY oldest/flippable prefetch) + lane brief GH budget shape age 0.1h updated 2026-12-14 03:53 EST
- row 35623 AUDIO-PENDING-PARK-0344 beat B036 status done-unreviewed lane dispatcher producer dispatcher target plans/jobs/ctx pending rows waiting_for AUDIO-BASE-100 age 0.1h updated 2026-12-14 03:54 EST
- row 35837 ESC-LESSONS-ROTATE-0350 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/hq/LESSONS.md age 0.1h updated 2026-12-14 03:54 EST

## Changed this run
- review mode SURGE → ELEVATED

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
