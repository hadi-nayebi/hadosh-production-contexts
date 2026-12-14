# STRATEGY — 2026-12-14 05:41 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 73/h vs reviewed 64/h · backlog 9 (ALL done-unreviewed rows, one denominator; 9 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +0.0/h, projected 1 h 18, oldest 0.8 h
- flippable backlog 9 of 9 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 0 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 5, 'learning': 9, 'reviews': 9, 'noema': 9, 'teamwork': 9, 'dispatcher': 0} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:5, learning:9, reviews:9, noema:9, teamwork:9, dispatcher:0
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 1 runs without improving

## Other problems → actions
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD noema: claimable 212 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 1.07× CPUs → headroom: scale.py may add workers
- ESC-UNCLAIMED 13 deadline rows due ≤30 min with no claim: 37357(reviews dl05:30), 37397(reviews dl05:30), 37437(reviews dl05:30), 37477(reviews dl05:30), 37517(reviews dl05:30), 37557(reviews dl05:30), 37597(reviews dl05:30), 37637(reviews dl05:30), 30352(main dl05:40), 40331-R(learning dl05:45) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- REVIEW-ALLOC dispatcher eligible 0/9 (producer-lane backlog) → dispatcher review slots 0, overflow only; learning/reviews/noema must take the producer-lane backlog oldest-first (claim-review)
- REVIEW-ALLOC dispatcher eligible 0 < slots 2 (producer-lane backlog, L-710) → dispatcher review alloc 0; reviews/context/learning/teamwork/noema must take producer-lane backlog (eligible context:5, learning:9, reviews:9, noema:9, teamwork:9, dispatcher:0); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 38037 ESC-B035-RENDER-0400 beat B035 status done-unreviewed lane dispatcher producer dispatcher,ravi target staging fragment via stage_writer.py (B035 P29) age 0.8h updated 2026-12-14 04:53 EST
- row 39491 G4-CHOREO-DETAIL-U10 beat B087 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/units/unit-10/CHOREOGRAPHY_DETAIL_G4.md age 0.3h updated 2026-12-14 05:22 EST
- row 38931 G4-CHOREO-U01 beat B001 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/units/unit-01/CHOREOGRAPHY_INTENT.md age 0.3h updated 2026-12-14 05:23 EST
- row 39451 G4-CHOREO-U14 beat B106 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/units/unit-14/CHOREOGRAPHY_INTENT.md age 0.3h updated 2026-12-14 05:24 EST
- row 39571 G4-CHOREO-DETAIL-U12 beat B099 status done-unreviewed lane context producer context,dispatcher,ravi target plans/context/units/unit-12/CHOREOGRAPHY_DETAIL_G4.md age 0.3h updated 2026-12-14 05:25 EST
- row 40771 ESC-PUSHER-40611-0520 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/jobs/ctx/40611.md + plans/hq/ALLOCATION.md (ALLOC-0510/0520) on muse/sz-jobs age 0.2h updated 2026-12-14 05:29 EST
- row 40811 DASH-UTC-STATUS-0530 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target hidden_files/dispatcher/LOG.md STATUS writer (dispatcher cron) + plans/jobs/ctx claim stamps age 0.1h updated 2026-12-14 05:35 EST
- row 40851 ESC-U04-CAPTION-APPLY-0530 beat B037 status done-unreviewed lane dispatcher producer dispatcher,ravi target staging muse/sz-next B037-B040 caption keys via stage_writer.py (parent 20308 payload) age 0.1h updated 2026-12-14 05:35 EST
- row 40171 GATE-GAP-AUTOSETTLE-0413-R beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/lane_queue.py age 0.1h updated 2026-12-14 05:38 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Dashboard (b524f088) @04:42: summary: keep ELEVATED because backlog17 falling slope-10/h but finished71/h > reviewed54/h (STRATEGY.json 04:34). evidence: backlog25@04:14->20@04:29->17@04:34 HISTORY.jsonl; pending_review17 snapshot725; claimable noema248 context37 teamw
- Section Zero · Reviews (41c38fbc) @04:46: keep ELEVATED because backlog9 dry oldest0.1h slope-31/h but ESC unclaimed at deadline
- Teamwork (18f176a8) @04:46: keep ELEVATED because backlog19 slope-5.3/h finished78/h>reviewed59/h (STRATEGY 04:43), shift capacity reviews+ESC-claim
- Section Zero · Reviews (41c38fbc) @05:15: keep ELEVATED because backlog7 dry slope-22.5/h but ESC unclaimed 18
- Teamwork (18f176a8) @05:18: keep ELEVATED because backlog9 slope-21.3/h finished77/h>reviewed68/h (NUMBERS.json 05:00), shift capacity ESC-claim+alarm-close
- Dashboard (b524f088) @05:40: keep ELEVATED because backlog8 slope-1.9/h finished85/h>reviewed77/h but pending_review rose 10->11 and ESC rows due

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
