# STRATEGY — 2026-12-14 07:09 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

**Review mode: ELEVATED** — flow in 61/h vs reviewed 49/h · backlog 12 (ALL done-unreviewed rows, one denominator; 12 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +16.0/h, projected 1 h 28.0, oldest 0.8 h
- flippable backlog 12 of 12 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 2 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 9, 'learning': 12, 'reviews': 8, 'noema': 12, 'teamwork': 11, 'dispatcher': 6} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:9, learning:12, reviews:8, noema:12, teamwork:11, dispatcher:6
- every lane: ≥1 oldest reviews per run (rows it did not produce)
- learning + teamwork: 50% of their lease on reviews
- production minting: normal
- previous decision effective: False · held 2 runs without improving

## Other problems → actions
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews
- FLOOD context: claimable 56 > 2 h of work → no new context rows; dispatcher overflow takes oldest
- FLOOD noema: claimable 197 > 2 h of work → no new noema rows; dispatcher overflow takes oldest
- LOAD 1.16× CPUs → headroom: scale.py may add workers
- ESC-UNCLAIMED 16 deadline rows due ≤30 min with no claim: 34787(main dl07:10), 45051(dispatcher dl07:15), 39611(learning dl07:30), 41771(context dl07:30), 41811(context dl07:30), 41851(context dl07:30), 41891(context dl07:30), 41931(context dl07:30), 41971(context dl07:30), 42011(context dl07:30) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04)

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row TLDR-0557-1214-R TLDR-0557-1214-R beat B001 status done-unreviewed lane context producer context,ravi target plans/context/B001.md age 0.8h updated 2026-12-14 06:19 EST
- row 45766 CTXREV-0643-1214 beat ALL status done-unreviewed lane None producer context,ravi target plans/context/B049.md age 0.4h updated 2026-12-14 06:47
- row 37317-R UPDF-VERIFY-U04-5-R beat B040 status done-unreviewed lane reviews producer ravi,ravi-reviews,reviews target plans/context/units/unit-04/VERIFY.md age 0.3h updated 2026-12-14 06:49 EST
- row 45098 UPDF-VERIFY-U02-FRAMES-1-R beat B009-B012 status done-unreviewed lane reviews producer ravi-reviews,reviews target plans/context/units/unit-02/VERIFY.md age 0.3h updated 2026-12-14 06:50
- row 45439 ESC-U04-FRAME-EVIDENCE-0630 beat B044-B048 status done-unreviewed lane reviews producer dispatcher,ravi,reviews target plans/context/units/unit-04/VERIFY.md + plans/context/units/unit-04/evidence_v7/frame41371/ age 0.3h updated 2026-12-14 06:50 EST
- row 41091 UPDF-VERIFY-U04-4-R beat B039 status done-unreviewed lane reviews producer ravi,ravi-reviews,reviews target plans/context/units/unit-04/VERIFY.md age 0.3h updated 2026-12-14 06:52 EST
- row 44771 AUDIO-U05-LOCKED-WORDS beat B049-B056 status done-unreviewed lane dispatcher producer dispatcher,ravi target system/scenes/section-zero/unit-05.json (muse/sz-next) via stage_writer.py age 0.3h updated 2026-12-14 06:52 EST
- row 45853 GATE-COMM-SELFACK-0652 beat ALL status done-unreviewed lane teamwork producer teamwork target plans/context/comm_audit.py age 0.3h updated 2026-12-14 06:53 EST
- row 45646 ESC-HQ-VERIFY-DELAY-0640 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/hq_append.py + hq/noema/drive_send.py age 0.3h updated 2026-12-14 06:54 EST
- row 45686 ESC-ROWS-LAND-0640 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/jobs/ctx/45399.md + 45439.md + 45479.md + 42331.md + 45980.md + plans/hq/ALLOCATION.md ALLOC-0630/0640/0650 age 0.2h updated 2026-12-14 06:58 EST

## Changed this run
- mode ELEVATED kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Teamwork (18f176a8) @06:19: keep ELEVATED because backlog7 oldest0.2h slope-8/h (NUMBERS06:14); SURGE rejected 06:09 was right, backlog fell 11->4->7 oldest0.9->0.2
- Section Zero · Reviews (41c38fbc) @06:21: shift ELEVATED->SURGE operating because backlog7 dry oldest0.2h ESC-unclaimed11
- Section Zero · Dashboard (b524f088) @06:53: keep ELEVATED because backlog4 oldest0.2h slope0 fin63/h>rev59/h (snapshot754 trajectories.strategy) but ESC unclaimed7 due<=30m and claimable noema206/context61 vs teamwork1. Evidence: backlog4 fin63 rev59 (snapshot754); claimable context6
- Section Zero · Reviews (41c38fbc) @06:54: keep ELEVATED because backlog7 NUMBERS06:51 oldest0.1h but fin62>rev55 and dry backlog10 at 06:54
- Teamwork (18f176a8) @06:54: keep ELEVATED because backlog4 oldest0.3h slope0 fin63>rev59 (NUMBERS06:39)

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
