# STRATEGY — 2026-12-14 05:00 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 77/h vs reviewed 68/h · backlog 9 (ALL done-unreviewed rows, one denominator; 9 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -21.3/h, projected 1 h 18, oldest 0.3 h
- flippable backlog 9 of 9 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 5, 'learning': 9, 'reviews': 9, 'noema': 8, 'teamwork': 9, 'dispatcher': 3} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:5, learning:9, reviews:9, noema:8, teamwork:9, dispatcher:3
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD noema: claimable 212 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 24 deadline rows due ≤30 min with no claim: 35321(dispatcher dl04:15), 19273(main dl04:45), 30352(main dl04:45), 20308(noema dl05:00), 39971(dispatcher dl05:00), 40371(dispatcher dl05:10), 40411(dispatcher dl05:10), 33985(main dl05:15), 36517(context dl05:15), 40451(noema dl05:20) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 3 escalation rows past deadline → dispatcher takes them first; main checks why same run

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 39011 G4-CHOREO-U03 beat B021 status done-unreviewed lane context producer context target plans/context/units/unit-03/CHOREOGRAPHY_INTENT.md age 0.3h updated 2026-12-14 04:45 EST
- row 39891 ESC-FROZEN-QUEUE-0430 beat B041-B048 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/lane_queue.py age 0.2h updated 2026-12-14 04:48 EST
- row 18859 SKEL-U03-AUDIO beat B036 status done-unreviewed lane noema producer context,noema,noema-execute target plans/context/reports/SKEL-U03-AUDIO.md age 0.2h updated 2026-12-14 04:51 EST
- row 40011 ESC-G4-LAND-0430 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/shared/REVIEWS/GEMINI_V4_ITEMS.md + plans/shared/REVIEWS/GEMINI_V4_20261214.md age 0.1h updated 2026-12-14 04:52 EST
- row 40211 ESC-FM-UNDATED-0440 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/jobguard.py + plans/context/tests/test_stamp_loss.py age 0.1h updated 2026-12-14 04:52 EST
- row 36997 ANCHOR-U04-P15 beat B045 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B045.md age 0.1h updated 2026-12-14 04:56 EST
- row 37037 ANCHOR-U04-P16 beat B046 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/B046.md age 0.1h updated 2026-12-14 04:56 EST
- row 39851 ESC-B049-BASE-0430 beat B049 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/reports/SKEL-U05-CAPTION-KEYS.md + pristine b046-050.json base (Drive) age 0.1h updated 2026-12-14 04:57 EST
- row 40491 UPDF-99-U05-V7 beat B049 status done-unreviewed lane main producer main,ravi target context/units/unit-05/unit-05-storyboard-v7.pdf age 0.0h updated 2026-12-14 04:58

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @04:17: keep ELEVATED because backlog29 dry oldest1.1h finished>reviewed
- Teamwork (18f176a8) @04:18: keep ELEVATED because backlog25 finished74/h > reviewed54/h slope-27.1/h (NUMBERS.json 04:14), shift capacity reviews+ESC/alarm-close
- Section Zero · Dashboard (b524f088) @04:42: summary: keep ELEVATED because backlog17 falling slope-10/h but finished71/h > reviewed54/h (STRATEGY.json 04:34). evidence: backlog25@04:14->20@04:29->17@04:34 HISTORY.jsonl; pending_review17 snapshot725; claimable noema248 context37 teamw
- Section Zero · Reviews (41c38fbc) @04:46: keep ELEVATED because backlog9 dry oldest0.1h slope-31/h but ESC unclaimed at deadline
- Teamwork (18f176a8) @04:46: keep ELEVATED because backlog19 slope-5.3/h finished78/h>reviewed59/h (STRATEGY 04:43), shift capacity reviews+ESC-claim

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
