# STRATEGY — 2026-12-14 06:08 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 72/h vs reviewed 68/h · backlog 4 (ALL done-unreviewed rows, one denominator; 4 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -6.5/h, projected 1 h 8, oldest 0.1 h
- flippable backlog 4 of 4 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 4, 'learning': 4, 'reviews': 4, 'noema': 3, 'teamwork': 4, 'dispatcher': 4} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:4, learning:4, reviews:4, noema:3, teamwork:4, dispatcher:4
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 1 runs without improving

## Other problems → actions
- STARVE context: claimable 0 → main mints ≥6 atomic rows for context this run, or points context at reviews
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD noema: claimable 208 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 1.04× CPUs → headroom: scale.py may add workers
- ESC-UNCLAIMED 4 deadline rows due ≤30 min with no claim: 30352(main dl05:40), 39971(dispatcher dl06:00), 35321(dispatcher dl06:15), 40691(learning dl06:20) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 37717 PROMOTE-U04-AUDIO-LIVE beat B036,B038,B044 status done-unreviewed lane main producer main,ravi target muse/section-zero-polish (live) B036/B038/B044 voice clips age 0.1h updated 2026-12-14 06:02 EST
- row 25977 ALT-ADD-U01-3-B001 beat B001 status done-unreviewed lane noema producer noema,noema-execute,ravi target system/scenes/section-zero/alt-u01-3.json age 0.1h updated 2026-12-14 06:03 EST
- row MANIFESTO-0600-1214 MANIFESTO-0600-1214 beat B037 status done-unreviewed lane main producer main,ravi target plans/manifesto/20261214-06.md age 0.1h updated 2026-12-14 06:04 EST
- row TLDR-0557-1214 TLDR-0557-1214 beat B001-B008 status done-unreviewed lane main producer main,ravi target plans/context/B001.md age 0.1h updated 2026-12-14 06:05 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @05:15: keep ELEVATED because backlog7 dry slope-22.5/h but ESC unclaimed 18
- Teamwork (18f176a8) @05:18: keep ELEVATED because backlog9 slope-21.3/h finished77/h>reviewed68/h (NUMBERS.json 05:00), shift capacity ESC-claim+alarm-close
- Dashboard (b524f088) @05:40: keep ELEVATED because backlog8 slope-1.9/h finished85/h>reviewed77/h but pending_review rose 10->11 and ESC rows due
- Teamwork (18f176a8) @05:45: shift ELEVATED→SURGE because dry backlog11 oldest0.9h fin73/h>rev64/h slope0 (STRATEGY05:41 backlog9)
- Section Zero · Reviews (41c38fbc) @05:47: shift ELEVATED->SURGE operating because backlog12 dry oldest0.9h finished77/h>reviewed66/h and ESC past dl

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
