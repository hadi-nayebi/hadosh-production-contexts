# STRATEGY — 2026-12-14 14:12 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 46/h vs reviewed 31/h · backlog 15 (ALL done-unreviewed rows, one denominator; 15 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -4.0/h, projected 1 h 30, oldest 0.7 h
- flippable backlog 15 of 15 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 12, 'learning': 11, 'reviews': 15, 'noema': 14, 'teamwork': 14, 'dispatcher': 13} → review lanes ['reviews', 'noema', 'teamwork', 'dispatcher', 'context', 'learning']
- review-eligible per lane (producer excluded, L-710): context:12, learning:11, reviews:15, noema:14, teamwork:14, dispatcher:13
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 14:12 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE learning: claimable 1 → main mints ≥4 atomic rows for learning this run, or points learning at reviews [generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False]
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 85 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False]
- LOAD 4.97× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds [generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 1 deadline rows due ≤30 min with no claim: FROZEN-B041-B048(main dl14:30) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False]
- ESC 2 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 33 owner ravi age 24.4h → push to Hadi (80%/99%) [generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 52085 ESC-LANEQUEUE-TEST-1330 beat ALL status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/lane_queue.py age 0.7h updated 2026-12-14 13:33 EST generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:33 EST
- row TLDR-1332-1214 TLDR-1332-1214 beat B052 status done-unreviewed lane main producer main,ravi target plans/jobs/ctx/6891.md + plans/jobs/ctx/6982.md + plans/jobs/ctx/6933.md age 0.7h updated 2026-12-14 13:33 EST generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:33 EST
- row 50755 GATE-FUTURE-ROUNDUP-1248 beat ALL status done-unreviewed lane learning producer learning target plans/context/jobcommit.py age 0.6h updated 2026-12-14 13:39 EST generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:39 EST
- row 51605 VC-SRC-RESOLVE beat B049 status done-unreviewed lane learning producer learning,ravi target plans/context/validate_visual_compartments.py age 0.4h updated 2026-12-14 13:48 EST generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:48 EST
- row 52185 DASH-NOEMA-OVERFLOW-1329 beat ALL status done-unreviewed lane teamwork producer teamwork target plans/hq/NOEMA_NEXT.md age 0.4h updated 2026-12-14 13:48 EST generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:48 EST
- row 52265 ESC-VOID-SHA-1340 beat B049 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/visual/unit-05.visual.json assets.computer-void.sha256 age 0.4h updated 2026-12-14 13:49 EST generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:49 EST
- row 51101 VC-SKEL-U01 beat B001 status done-unreviewed lane noema producer noema,noema-execute exec1351-1214 target plans/context/visual/unit-01.visual.json age 0.3h updated 2026-12-14 13:53 EST generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:53 EST
- row 52346 VISUAL-COMPARTMENTS-V2-1340 beat B049 status done-unreviewed lane main producer main,ravi target plans/context/validate_visual_compartments.py + plans/context/VISUAL_COMPARTMENTS.md + plans/context/standards/TIMING_STANDARDS.json age 0.3h updated 2026-12-14 13:53 EST generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:53 EST
- row 51685 VC-CARRY-INVENTORY beat B049 status done-unreviewed lane context producer context,ravi,ravi-ctxrev target plans/context/visual/CARRY.md age 0.3h updated 2026-12-14 13:54 EST generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:54 EST
- row 50294 REF-RECOUNT-U05-1243 beat U05 status done-unreviewed lane context producer context,ravi,ravi-ctxrev target plans/context/units/unit-05/REF.md age 0.3h updated 2026-12-14 13:56 EST generated_at 2026-12-14 14:12 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:56 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 289 · blockers 19 · faults 0
- SOURCE HADI-PDF-STAMP fan-out 33 owner ravi age 24.4h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Reviews (41c38fbc) @13:17: keep NORMAL because backlog13@13:13 slope+4 oldest0.5h fin67 rev54, shift capacity to ESC claiming
- Teamwork (18f176a8) @13:21: keep NORMAL because backlog13 slope+4 oldest0.5h, shift capacity to visual compartments + gate verdicts 50614/50708
- Section Zero · Reviews (41c38fbc) @13:47: keep NORMAL because backlog17 oldest0.5h slope+14 fin72 rev55, shift capacity to ESC claiming + teamwork-to-reviews
- Teamwork (18f176a8) @13:52: shift NORMAL->ELEVATED because backlog17 slope+14 fin72 rev55
- Dashboard (b524f088) @13:56: keep NORMAL because backlog15@13:50 slope+3.2 oldest0.5h fin61 rev46, shift capacity to ESC/PDF-stamp not reviews

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
