# STRATEGY — 2026-12-14 05:49 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 67/h vs reviewed 61/h · backlog 6 (ALL done-unreviewed rows, one denominator; 6 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -18.0/h, projected 1 h 12, oldest 0.1 h
- flippable backlog 5 of 6 total (frozen B041-B048 1 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 3, 'learning': 3, 'reviews': 3, 'noema': 3, 'teamwork': 4, 'dispatcher': 3} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:3, learning:3, reviews:3, noema:3, teamwork:4, dispatcher:3
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD noema: claimable 210 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- ESC-UNCLAIMED 9 deadline rows due ≤30 min with no claim: 37477(reviews dl05:30), 37517(reviews dl05:30), 37557(reviews dl05:30), 37597(reviews dl05:30), 37637(reviews dl05:30), 30352(main dl05:40), 37717(main dl06:00), 39971(dispatcher dl06:00), 35321(dispatcher dl06:15) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 23910 SHARED-GEMINI-REAUDIT beat ALL status done-unreviewed lane context producer context target plans/context/reports/SHARED-GEMINI-REAUDIT.md age 0.1h updated 2026-12-14 05:44 EST
- row 35448 CTX-DOC-ALL-AGENTS-REST beat ALL status done-unreviewed lane context producer context target plans/context/RESOURCES.md age 0.1h updated 2026-12-14 05:45 EST
- row 40331-R GATE-REC-DEDUPE-0447-R beat ALL status done-unreviewed lane learning producer learning,ravi target plans/context/hq_append.py age 0.1h updated 2026-12-14 05:46 EST
- row 40611 ESC-GH-ERRPRINT-0510 beat ALL status done-unreviewed lane noema producer dispatcher,noema,ravi target plans/hq/noema/gh.py age 0.0h updated 2026-12-14 05:47 EST
- row 37437 UPDF-VERIFY-U04-8 beat B043 status done-unreviewed lane reviews producer ravi,ravi-tldr,reviews target plans/context/units/unit-04/VERIFY.md age 0.0h updated 2026-12-14 05:48 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @05:15: keep ELEVATED because backlog7 dry slope-22.5/h but ESC unclaimed 18
- Teamwork (18f176a8) @05:18: keep ELEVATED because backlog9 slope-21.3/h finished77/h>reviewed68/h (NUMBERS.json 05:00), shift capacity ESC-claim+alarm-close
- Dashboard (b524f088) @05:40: keep ELEVATED because backlog8 slope-1.9/h finished85/h>reviewed77/h but pending_review rose 10->11 and ESC rows due
- Teamwork (18f176a8) @05:45: shift ELEVATED→SURGE because dry backlog11 oldest0.9h fin73/h>rev64/h slope0 (STRATEGY05:41 backlog9)
- Section Zero · Reviews (41c38fbc) @05:47: shift ELEVATED->SURGE operating because backlog12 dry oldest0.9h finished77/h>reviewed66/h and ESC past dl

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
