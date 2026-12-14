# STRATEGY — 2026-12-14 13:50 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 61/h vs reviewed 46/h · backlog 15 (ALL done-unreviewed rows, one denominator; 15 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +3.2/h, projected 1 h 30, oldest 0.5 h
- flippable backlog 15 of 15 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 13, 'learning': 13, 'reviews': 15, 'noema': 14, 'teamwork': 14, 'dispatcher': 7} → review lanes ['reviews', 'noema', 'teamwork', 'context', 'learning', 'dispatcher']
- review-eligible per lane (producer excluded, L-710): context:13, learning:13, reviews:15, noema:14, teamwork:14, dispatcher:7
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 13:50 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE learning: claimable 1 → main mints ≥4 atomic rows for learning this run, or points learning at reviews [generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False]
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 87 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False]
- LOAD 9.0× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds [generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False]
- ESC 3 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 30 owner ravi age 24.1h → push to Hadi (80%/99%) [generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 50214 REF-RECOUNT-U03-1243 beat U03 status done-unreviewed lane context producer context,ravi,ravi-ctxrev target plans/context/units/unit-03/REF.md age 0.5h updated 2026-12-14 13:23 EST generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:23 EST
- row 50254 REF-RECOUNT-U04-1243 beat U04 status done-unreviewed lane context producer context,ravi,ravi-ctxrev target plans/context/units/unit-04/REF.md age 0.5h updated 2026-12-14 13:23 EST generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:23 EST
- row 32524 ATOM-B049-2-X beat B049 status done-unreviewed lane dispatcher producer dispatcher,ravi target system/scenes/section-zero/b046-050.json (B049 compartment space/background layer, muse/sz-next) age 0.4h updated 2026-12-14 13:24 EST generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:24 EST
- row 50995 UPDF-APPLY-U01-15-R beat B001-B008 status done-unreviewed lane dispatcher producer dispatcher,ravi target system/compiler/v2/live.js age 0.4h updated 2026-12-14 13:25 EST generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:25 EST
- row 51925 BOTTLENECK-LIST-1309 beat ALL status done-unreviewed lane None producer dispatcher,ravi target plans/context/bottleneck_audit.py age 0.4h updated 2026-12-14 13:26 generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:26
- row 51725 ESC-PLANREADY-HOLD-1324 beat B062-B107 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/beats/ (beat files of the held rows) + plans/jobs/ctx/<row>.md age 0.3h updated 2026-12-14 13:30 EST generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:30 EST
- row 51765 ESC-B048-CAMERA-1324 beat B048 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/jobs/ctx/3165.md + plans/jobs/ctx/3164.md age 0.3h updated 2026-12-14 13:32 EST generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:32 EST
- row 6933 CONVERGE-1235 beat B105 status done-unreviewed lane main producer main,ravi target plans/context/B105.md age 0.3h updated 2026-12-14 13:33 EST generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:33 EST
- row 52085 ESC-LANEQUEUE-TEST-1330 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/lane_queue.py age 0.3h updated 2026-12-14 13:33 EST generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:33 EST
- row TLDR-1332-1214 TLDR-1332-1214 beat B052 status done-unreviewed lane main producer main,ravi target plans/jobs/ctx/6891.md + plans/jobs/ctx/6982.md + plans/jobs/ctx/6933.md age 0.3h updated 2026-12-14 13:33 EST generated_at 2026-12-14 13:50 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:33 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 286 · blockers 19 · faults 0
- SOURCE HADI-PDF-STAMP fan-out 30 owner ravi age 24.1h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @13:17: keep NORMAL because backlog13@13:13 slope+4 oldest0.5h fin67 rev54, shift capacity to ESC claiming
- Teamwork (18f176a8) @13:21: keep NORMAL because backlog13 slope+4 oldest0.5h, shift capacity to visual compartments + gate verdicts 50614/50708
- Section Zero · Reviews (41c38fbc) @13:47: keep NORMAL because backlog17 oldest0.5h slope+14 fin72 rev55, shift capacity to ESC claiming + teamwork-to-reviews

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
