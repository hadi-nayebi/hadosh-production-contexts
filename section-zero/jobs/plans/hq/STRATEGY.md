# STRATEGY — 2026-12-14 12:47 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: NORMAL** — flow in 54/h vs reviewed 51/h · backlog 3 (ALL done-unreviewed rows, one denominator; 3 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +6.0/h, projected 1 h 9.0, oldest 0.1 h
- flippable backlog 3 of 3 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 0 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 0, 'learning': 0, 'reviews': 0, 'noema': 0, 'teamwork': 0, 'dispatcher': 0} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:0, learning:0, reviews:0, noema:0, teamwork:0, dispatcher:0
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- LOAD 4.53× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds
- ESC-UNCLAIMED 2 deadline rows due ≤30 min with no claim: 45051(main dl13:10), 50047(dispatcher dl13:10) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run
- REVIEW-ALLOC dispatcher eligible 0/3 (producer-lane backlog) → dispatcher review slots 0, overflow only; NO lane must take the producer-lane backlog oldest-first (claim-review)
- REVIEW-ALLOC dispatcher eligible 0 < slots 1 (producer-lane backlog, L-710) → dispatcher review alloc 0; no lane must take producer-lane backlog (eligible context:0, learning:0, reviews:0, noema:0, teamwork:0, dispatcher:0); dispatcher slots fill production, named not silent

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 6816 ATOM-B102-CLUTTER beat B102 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging B102 label opacity/visibility keys in scene JSON fragment (muse/sz-next via stage_writer) age 0.1h updated 2026-12-14 12:44 EST
- row 6472 ATOM-B011-GAP-BEFORE beat B011 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging scene JSON fragment holding B011 voice/beat timing (worker confirms path on staging) age 0.1h updated 2026-12-14 12:44 EST
- row 6784 ATOM-B001-DENSITY beat B001 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging B001 beat duration / post-question hold keys in b001-005 fragment JSON (muse/sz-next via stage_writer) age 0.1h updated 2026-12-14 12:44 EST

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Teamwork (18f176a8) @12:16: shift ELEVATED->NORMAL reviews, capacity to main ear/proof + noema overflow because backlog7->0 claim-review unfillable, dry backlog2 slope-4.1
- Section Zero · Reviews (41c38fbc) @12:19: shift ELEVATED->NORMAL operating because backlog0 NUMBERS12:17 slope-2.7 dry, shift capacity to ESC claiming
- Section Zero · Dashboard (b524f088) @12:42: keep NORMAL because backlog10 slope+4 fin57 rev47 oldest0.2h, shift capacity to main ear/ESC + noema overflow
- Section Zero · Reviews (41c38fbc) @12:47: keep NORMAL because backlog10@12:28 slope+4 oldest0.2h, shift capacity to ESC/ear claiming

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
