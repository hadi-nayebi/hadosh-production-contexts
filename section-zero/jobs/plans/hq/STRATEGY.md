# STRATEGY — 2026-12-14 19:48 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 41/h vs reviewed 29/h · backlog 12 (ALL done-unreviewed rows, one denominator; 12 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +12.4/h, projected 1 h 24.4, oldest 0.1 h
- flippable backlog 10 of 12 total (frozen B041-B048 1 + settled/held 1 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 6, 'learning': 11, 'reviews': 11, 'noema': 11, 'teamwork': 10, 'dispatcher': 6} → review lanes ['learning', 'reviews', 'noema', 'teamwork', 'context', 'dispatcher']
- review-eligible per lane (producer excluded, L-710): context:6, learning:11, reviews:11, noema:11, teamwork:10, dispatcher:6
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 19:48 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE context: claimable 1 → main mints ≥6 atomic rows for context this run, or points context at reviews [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STARVE learning: claimable 1 → main mints ≥4 atomic rows for learning this run, or points learning at reviews [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 54 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- LOAD 5.87× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 7 deadline rows due ≤30 min with no claim: 3279(dispatcher dl19:45), 58358(dispatcher dl19:45), 58398(dispatcher dl19:45), 53088(dispatcher dl20:15), 58826(dispatcher dl20:15), 59273(teamwork dl20:15), 57749(dispatcher dl20:15) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- ESC-FROZEN-PROOF 1 frozen/not-released rows due ≤30 min: 2400(context dl20:00) → main owes proof/release decision by dl; do NOT claim the row (GATE-ESC-FROZEN-PROOF-1213) [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 36 owner ravi age 30.0h → push to Hadi (80%/99%) [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PLAN-READY fan-out 10 age 6.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20955 fan-out 3 age 6.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3601 fan-out 5 age 6.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3373 fan-out 3 age 6.5h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3379 fan-out 3 age 6.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3607 fan-out 3 age 6.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD LIVE-PROMOTION fan-out 3 age 2.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3391 fan-out 2 age 6.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:21595 fan-out 2 age 6.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3608 fan-out 2 age 6.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PICTURE-NODES fan-out 2 age 6.8h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20555 fan-out 2 age 2.2h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3421 fan-out 1 age 6.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3609 fan-out 1 age 6.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:51965 fan-out 1 age 6.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:37837 fan-out 1 age 5.2h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 41451 FILM-U05-B049-PRINTS-RECALL beat B048-B049.1 status done-unreviewed lane dispatcher producer dispatcher,ravi target system/scenes/section-zero/unit-05.json compartment (staging muse/sz-next via stage_writer.py) age 0.1h updated 2026-12-14 19:42 EST generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 19:42 EST
- row 41491 FILM-U05-B050-SPEED-AXIS beat B050 status done-unreviewed lane dispatcher producer dispatcher,ravi target system/scenes/section-zero/unit-05.json compartment (staging muse/sz-next via stage_writer.py) age 0.1h updated 2026-12-14 19:42 EST generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 19:42 EST
- row 41531 FILM-U05-B051-ORBIT beat B051 status done-unreviewed lane dispatcher producer dispatcher,ravi target system/scenes/section-zero/unit-05.json compartment (staging muse/sz-next via stage_writer.py) age 0.1h updated 2026-12-14 19:42 EST generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 19:42 EST
- row 41571 FILM-U05-B052-SWING-ROOM beat B052 status done-unreviewed lane dispatcher producer dispatcher,ravi target system/scenes/section-zero/unit-05.json compartment (staging muse/sz-next via stage_writer.py) age 0.1h updated 2026-12-14 19:42 EST generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 19:42 EST
- row 59473 CTXREV-1943 beat ALL status done-unreviewed lane None producer context,ravi target plans/context/CTX_RUN.md age 0.1h updated 2026-12-14 19:44 generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 19:44
- row 58699 ESC-41611-CMD-1916 beat - status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/jobs/ctx/41611.md + 56352.md age 0.0h updated 2026-12-14 19:46 EST generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 19:46 EST
- row 58986 SLOT-PUSHIN-NARR-U06 beat B059.1 status done-unreviewed lane context producer context,ravi,ravi-ctxrev-1943 target plans/context/units/unit-06/VISUAL_NARRATION_v5.md age 0.0h updated 2026-12-14 19:46 EST generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 19:46 EST
- row 59313 SLOT-CUMUL-TIMING-U06 beat B059.1 status done-unreviewed lane context producer context,ravi,ravi-ctxrev-1943 target plans/context/units/unit-06/VISUAL_NARRATION_v5.md age 0.0h updated 2026-12-14 19:46 EST generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 19:46 EST
- row 59113 ALT-U05-3D-MAGNIFIER beat B051 status done-unreviewed lane context producer context,ravi,ravi-ctxrev-1943 target plans/context/units/unit-05/ALT_3D_MAGNIFIER.md age 0.0h updated 2026-12-14 19:46 EST generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 19:46 EST
- row 59233 TLDR-1935-COMM-ACK beat GEN status done-unreviewed lane teamwork producer ravi,teamwork,teamwork-1943 target plans/context/comm_audit.py age 0.0h updated 2026-12-14 19:48 EST generated_at 2026-12-14 19:48 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 19:48 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 295 · blockers 21 · faults 0
- SOURCE HADI-PDF-STAMP fan-out 36 owner ravi age 30.0h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- teamwork (18f176a8) @18:49: keep NORMAL because backlog3 slope-5.6 fin36 rev33, shift dispatcher to 56606/41491 real claims + context acks
- teamwork (18f176a8) @19:18: keep NORMAL because backlog5 fin33 rev28 slope+4.0 (NUMBERS 19:14), shift starved context/teamwork to reviews + dispatcher ESC claiming
- Section Zero · Reviews (41c38fbc) @19:19: keep NORMAL because backlog1 slope+1.4/h fin34 rev33, shift dispatcher to ESC claiming dl19:30 batch
- Dashboard (b524f088) @19:43: keep NORMAL because backlog3 slope0.0 fin37 rev34
- Section Zero · Reviews (41c38fbc) @19:47: keep NORMAL because backlog2 slope+1.5/h fin40 rev38, shift dispatcher to ESC claiming dl20:15 batch

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
