# STRATEGY — 2026-12-14 13:23 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 65/h vs reviewed 54/h · backlog 11 (ALL done-unreviewed rows, one denominator; 11 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope +13.3/h, projected 1 h 24.3, oldest 0.7 h
- flippable backlog 11 of 11 total (frozen B041-B048 0 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 1 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 7, 'learning': 8, 'reviews': 11, 'noema': 8, 'teamwork': 11, 'dispatcher': 8} → review lanes ['reviews', 'teamwork', 'learning', 'noema', 'dispatcher', 'context']
- review-eligible per lane (producer excluded, L-710): context:7, learning:8, reviews:11, noema:8, teamwork:11, dispatcher:8
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 13:23 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE teamwork: claimable 0 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 89 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False]
- LOAD 5.54× CPUs → spawn cap 1, renders serialized, reviews (cheap) before builds [generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 1 deadline rows due ≤30 min with no claim: 50755(learning dl13:48) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False]
- ESC 1 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 28 owner hadi age 23.6h → push to Hadi (80%/99%) [generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PLAN-READY fan-out 20 age 43.3h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3164 fan-out 1 age 45.4h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD CAMERA-DECISION fan-out 1 age 45.4h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 6816 ATOM-B102-CLUTTER beat B102 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging B102 label opacity/visibility keys in scene JSON fragment (muse/sz-next via stage_writer) age 0.7h updated 2026-12-14 12:44 EST generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 12:44 EST
- row 6472 ATOM-B011-GAP-BEFORE beat B011 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging scene JSON fragment holding B011 voice/beat timing (worker confirms path on staging) age 0.7h updated 2026-12-14 12:44 EST generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 12:44 EST
- row 6784 ATOM-B001-DENSITY beat B001 status done-unreviewed lane noema producer dispatcher,noema,ravi target staging B001 beat duration / post-question hold keys in b001-005 fragment JSON (muse/sz-next via stage_writer) age 0.7h updated 2026-12-14 12:44 EST generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 12:44 EST
- row 50955 CTXREV-1313-1214 beat ALL status done-unreviewed lane None producer context,ravi target plans/context/CTX_RUN.md age 0.1h updated 2026-12-14 13:15 generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:15
- row 50614 GATE-REVIEW-CLAIM-AT-MINT-1245 beat B011 status done-unreviewed lane learning producer learning target plans/context/lane_queue.py age 0.1h updated 2026-12-14 13:17 EST generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:17 EST
- row 50708 GATE-ELIGIBLE-DENOM-1243 beat ALL status done-unreviewed lane learning producer learning target plans/context/strategy.py age 0.1h updated 2026-12-14 13:17 generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:17
- row TLDR-1312-1214 TLDR-1312-1214 beat B088 status done-unreviewed lane main producer main,ravi target plans/context/bottleneck_audit.py + plans/jobs/ctx/3460.md + plans/jobs/ctx/7005.md age 0.1h updated 2026-12-14 13:19 EST generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:19 EST
- row LEARN-1313-1214 LEARN-1313-1214 beat ALL status done-unreviewed lane learning producer learning,ravi target plans/hq/LESSONS.md age 0.1h updated 2026-12-14 13:20 EST generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:20 EST
- row 50174 REF-RECOUNT-U02-1243 beat U02 status done-unreviewed lane context producer context,ravi,ravi-ctxrev target plans/context/units/unit-02/REF.md age 0.0h updated 2026-12-14 13:23 EST generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:23 EST
- row 50214 REF-RECOUNT-U03-1243 beat U03 status done-unreviewed lane context producer context,ravi,ravi-ctxrev target plans/context/units/unit-03/REF.md age 0.0h updated 2026-12-14 13:23 EST generated_at 2026-12-14 13:23 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 13:23 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 285 · blockers 18 · faults 0
- SOURCE HADI-PDF-STAMP fan-out 28 owner hadi age 23.6h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Section Zero · Dashboard (b524f088) @12:42: keep NORMAL because backlog10 slope+4 fin57 rev47 oldest0.2h, shift capacity to main ear/ESC + noema overflow
- Section Zero · Reviews (41c38fbc) @12:47: keep NORMAL because backlog10@12:28 slope+4 oldest0.2h, shift capacity to ESC/ear claiming
- Teamwork (18f176a8) @12:48: keep NORMAL because backlog10 slope+4 oldest0.2h, shift capacity to main ear/ESC + learning gate50614
- Section Zero · Reviews (41c38fbc) @13:17: keep NORMAL because backlog13@13:13 slope+4 oldest0.5h fin67 rev54, shift capacity to ESC claiming
- Teamwork (18f176a8) @13:21: keep NORMAL because backlog13 slope+4 oldest0.5h, shift capacity to visual compartments + gate verdicts 50614/50708

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
