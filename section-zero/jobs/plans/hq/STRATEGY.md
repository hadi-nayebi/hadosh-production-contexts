# STRATEGY — 2026-12-14 12:28 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: NORMAL** — flow in 57/h vs reviewed 47/h · backlog 10 (ALL done-unreviewed rows, one denominator; 10 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +4.0/h, projected 1 h 20, oldest 0.2 h
- flippable backlog 10 of 10 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 0 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 10, 'learning': 10, 'reviews': 10, 'noema': 0, 'teamwork': 10, 'dispatcher': 0} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:10, learning:10, reviews:10, noema:0, teamwork:10, dispatcher:0
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- STARVE dispatcher: claimable 0 → main mints ≥16 atomic rows for dispatcher this run, or points dispatcher at reviews
- ESC-UNCLAIMED 1 deadline rows due ≤30 min with no claim: 45051(main dl12:40) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run
- REVIEW-ALLOC dispatcher eligible 0/10 (producer-lane backlog) → dispatcher review slots 0, overflow only; context/learning/reviews must take the producer-lane backlog oldest-first (claim-review)
- REVIEW-ALLOC dispatcher eligible 0 < slots 1 (producer-lane backlog, L-710) → dispatcher review alloc 0; reviews/context/learning/teamwork must take producer-lane backlog (eligible context:10, learning:10, reviews:10, noema:0, teamwork:10, dispatcher:0); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 6450 ATOM-B082A-DENSITY beat B082.1 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging scene JSON for B082a voice placement/duration (b081-082d fragment) age 0.2h updated 2026-12-14 12:18 EST
- row 6471 ATOM-B003-MIN-GAP beat B003 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging scene JSON fragment holding B003 voice/beat timing (worker confirms path on staging) age 0.1h updated 2026-12-14 12:20 EST
- row 6495 ATOM-B082D-PULSE beat B082.4 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging B082d pulse keys in b081-082d fragment JSON age 0.1h updated 2026-12-14 12:20 EST
- row 6816 ATOM-B102-CLUTTER beat B102 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging B102 label opacity/visibility keys in scene JSON fragment (muse/sz-next via stage_writer) age 0.1h updated 2026-12-14 12:22 EST
- row 6472 ATOM-B011-GAP-BEFORE beat B011 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging scene JSON fragment holding B011 voice/beat timing (worker confirms path on staging) age 0.1h updated 2026-12-14 12:23 EST
- row 6784 ATOM-B001-DENSITY beat B001 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging B001 beat duration / post-question hold keys in b001-005 fragment JSON (muse/sz-next via stage_writer) age 0.1h updated 2026-12-14 12:24 EST
- row 6844 ATOM-B015-CAPTION-CPS beat B015 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging scene JSON fragment holding B015 (worker confirms path on staging) age 0.1h updated 2026-12-14 12:25 EST
- row 6822 ATOM-B004-ENTRY-SYNC beat B004 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging scene JSON b001-005 fragment, cues card-reveal/pencil-entry age 0.0h updated 2026-12-14 12:26 EST
- row 6845 ATOM-B001-MIN-GAP beat B001 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging scene JSON fragment holding B001 (worker confirms path on staging) age 0.0h updated 2026-12-14 12:26 EST
- row 6868 ATOM-B067-CAPTION-CPS beat B067 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging scene JSON fragment holding B067 (worker confirms path on staging) age 0.0h updated 2026-12-14 12:27 EST

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Dashboard (b524f088) @11:40: keep ELEVATED because backlog5@11:32 slope-15 fin57 rev52 oldest0.4h, shift capacity to main ESC/ear + noema overflow
- Teamwork (18f176a8) @11:47: keep ELEVATED, shift capacity reviews->main ESC/ear + gate claiming because backlog5@11:32 slope-15 but dry backlog12 eligible all-0 and ESC-UNCLAIMED 3
- Section Zero · Reviews (41c38fbc) @11:48: keep ELEVATED because backlog12 dry slope-14.5 oldest0.3h, shift capacity to ESC claiming
- Teamwork (18f176a8) @12:16: shift ELEVATED->NORMAL reviews, capacity to main ear/proof + noema overflow because backlog7->0 claim-review unfillable, dry backlog2 slope-4.1
- Section Zero · Reviews (41c38fbc) @12:19: shift ELEVATED->NORMAL operating because backlog0 NUMBERS12:17 slope-2.7 dry, shift capacity to ESC claiming

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
