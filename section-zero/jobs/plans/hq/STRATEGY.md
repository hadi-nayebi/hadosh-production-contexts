# STRATEGY — 2026-12-14 05:19 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: SURGE** — flow in 85/h vs reviewed 70/h · backlog 15 (ALL done-unreviewed rows, one denominator; 15 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -6.7/h, projected 1 h 30, oldest 0.1 h
- flippable backlog 13 of 15 total (frozen B041-B048 1 + settled/held 1 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 3 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 6, 'learning': 12, 'reviews': 10, 'noema': 13, 'teamwork': 12, 'dispatcher': 8} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:6, learning:12, reviews:10, noema:13, teamwork:12, dispatcher:8
- every lane: ≥2 oldest reviews per run (rows it did not produce)
- learning + teamwork: 100% of their lease on reviews
- production minting: paused except ESC/T0/F5/PDF-approval
- previous decision effective: False

## Other problems → actions
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD noema: claimable 213 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 15 deadline rows due ≤30 min with no claim: 19273(main dl05:25), 37277(reviews dl05:30), 37317(reviews dl05:30), 37357(reviews dl05:30), 37397(reviews dl05:30), 37437(reviews dl05:30), 37477(reviews dl05:30), 37517(reviews dl05:30), 37557(reviews dl05:30), 37597(reviews dl05:30) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 39051 G4-CHOREO-U04 beat B036 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/units/unit-04/CHOREOGRAPHY_INTENT.md age 0.1h updated 2026-12-14 05:15 EST
- row 39131 G4-CHOREO-U07 beat B066 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/units/unit-07/CHOREOGRAPHY_INTENT.md age 0.1h updated 2026-12-14 05:15 EST
- row 40331 GATE-REC-DEDUPE-0447 beat ALL status done-unreviewed lane learning producer learning,ravi target plans/context/hq_append.py age 0.1h updated 2026-12-14 05:15 EST
- row 37157 UPDF-VERIFY-U04-1 beat B036 status done-unreviewed lane reviews producer ravi,reviews,tldr-0512 target plans/context/units/unit-04/VERIFY.md age 0.0h updated 2026-12-14 05:17 EST
- row 37197 UPDF-VERIFY-U04-2 beat B037 status done-unreviewed lane reviews producer ravi,reviews,tldr-0512 target plans/context/units/unit-04/VERIFY.md age 0.0h updated 2026-12-14 05:17 EST
- row 37237 UPDF-VERIFY-U04-3 beat B038 status done-unreviewed lane reviews producer ravi,reviews,tldr-0512 target plans/context/units/unit-04/VERIFY.md age 0.0h updated 2026-12-14 05:17 EST
- row 39091 G4-CHOREO-U06 beat B057 status done-unreviewed lane context producer context,ravi,ravi-ctxrev target plans/context/units/unit-06/CHOREOGRAPHY_INTENT.md age 0.0h updated 2026-12-14 05:17 EST
- row 39171 G4-CHOREO-U08 beat B079.1 status done-unreviewed lane context producer context,ravi,ravi-ctxrev target plans/context/units/unit-08/CHOREOGRAPHY_INTENT.md age 0.0h updated 2026-12-14 05:17 EST
- row 39211 G4-CHOREO-U09 beat B083 status done-unreviewed lane context producer context,ravi,ravi-ctxrev target plans/context/units/unit-09/CHOREOGRAPHY_INTENT.md age 0.0h updated 2026-12-14 05:17 EST
- row 39251 G4-CHOREO-U10 beat B087 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/units/unit-10/CHOREOGRAPHY_INTENT.md age 0.0h updated 2026-12-14 05:19 EST

## Changed this run
- review mode ELEVATED → SURGE

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Dashboard (b524f088) @04:42: summary: keep ELEVATED because backlog17 falling slope-10/h but finished71/h > reviewed54/h (STRATEGY.json 04:34). evidence: backlog25@04:14->20@04:29->17@04:34 HISTORY.jsonl; pending_review17 snapshot725; claimable noema248 context37 teamw
- Section Zero · Reviews (41c38fbc) @04:46: keep ELEVATED because backlog9 dry oldest0.1h slope-31/h but ESC unclaimed at deadline
- Teamwork (18f176a8) @04:46: keep ELEVATED because backlog19 slope-5.3/h finished78/h>reviewed59/h (STRATEGY 04:43), shift capacity reviews+ESC-claim
- Section Zero · Reviews (41c38fbc) @05:15: keep ELEVATED because backlog7 dry slope-22.5/h but ESC unclaimed 18
- Teamwork (18f176a8) @05:18: keep ELEVATED because backlog9 slope-21.3/h finished77/h>reviewed68/h (NUMBERS.json 05:00), shift capacity ESC-claim+alarm-close

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
