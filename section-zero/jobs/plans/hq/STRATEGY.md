# STRATEGY — 2026-12-14 21:14 (strategy.py; Hadi 2026-12-13 22:26: dynamic, adjusted before bottlenecks form)

> AGE GATE (ESC-STRATEGY-AGE-0330): if this STRATEGY header is >15 min old, do NOT audit it or act on its dead list (oldest-10 / ESC-UNCLAIMED / allocations may already be claimed or superseded) — re-run `python3 plans/context/strategy.py` (TLDR cadence) or read the newest header, then act only on that. Age <=15 min: act on it as written.

> GH BUDGET SHAPE (ESC-GH-PREFETCH-0340): review wake = 3 GH calls — (1) fetch STRATEGY (oldest10 prefetch carries row fm beat/status/lane/producer/target_file, frozen B041-B048 excluded — no separate row fetch, no verify-branch), (2) commit, (3) postgrep. fetch+commit+postgrep leaves stale reserve for one retry; the old 5-call shape left none.

> STALE-ALLOCATION STAMP (ESC-STALE-ALLOC-1240): every oldest10 / ESC-UNCLAIMED entry and TLDR allocation ask carries generated_at plus flipped_since/landed_since and state_at_generation (row status@updated read at generation, both False then). Before claiming/acting, re-read the row: status or updated differing from state_at_generation = flipped-since (skip / re-run strategy.py); status done or effective/settled present = landed-since. annotate_stale_allocations(entries, fresh_rows) computes both.

**Review mode: NORMAL** — flow in 32/h vs reviewed 28/h · backlog 4 (ALL done-unreviewed rows, one denominator; 4 of them carry target_file — subset reported, never swapped in; a raw grep counts body mentions of the status string and overcounts), slope -22.0/h, projected 1 h 8, oldest 1.0 h
- flippable backlog 3 of 4 total (frozen B041-B048 1 + settled/held 0 cannot flip; mode keys on total, ESC-QUEUE-REGEN-0240)
- dispatcher: 0 of 4 slots on oldest reviews
- review-eligible backlog per lane (producer-excluded, GATE-REVIEW-ALLOC-0113): {'context': 0, 'learning': 0, 'reviews': 0, 'noema': 0, 'teamwork': 0, 'dispatcher': 0} → review lanes []
- review-eligible per lane (producer excluded, L-710): context:0, learning:0, reviews:0, noema:0, teamwork:0, dispatcher:0
- every lane: ≥0 oldest reviews per run (rows it did not produce)
- learning + teamwork: 0% of their lease on reviews
- production minting: normal
- previous decision effective: True

## Other problems → actions (allocation asks generated_at 2026-12-14 21:14 EST, flipped_since/landed_since False at generation — re-check row status/updated vs state_at_generation before acting, ESC-STALE-ALLOC-1240)
- STARVE learning: claimable 1 → main mints ≥4 atomic rows for learning this run, or points learning at reviews [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STARVE teamwork: claimable 1 → main mints ≥2 atomic rows for teamwork this run, or points teamwork at reviews [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- FLOOD noema: claimable 54 > 2 h of work → no new noema rows; dispatcher overflow takes oldest [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- ESC-UNCLAIMED 2 deadline rows due ≤30 min with no claim: 58398(dispatcher dl21:30), 61223(teamwork dl21:30) → they lead lane_queue.py overflow (ESC-CLAIM-BEFORE-DL-0235): dispatcher claims the dispatcher-claimable ones NOW, other-lane ones are named there for their lane/main to claim or re-lane before dl; main promises no time to Hadi on an unclaimed row (M-04) [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- ESC-FROZEN-PROOF 1 frozen/not-released rows due ≤30 min: 2400(context dl21:30) → main owes proof/release decision by dl; do NOT claim the row (GATE-ESC-FROZEN-PROOF-1213) [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- ESC 15 escalation rows past deadline → dispatcher takes them first; main checks why same run [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- REVIEW-ALLOC dispatcher eligible 0/4 (producer-lane backlog) → dispatcher review slots 0, overflow only; NO lane must take the producer-lane backlog oldest-first (claim-review) [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- SOURCE-GATE HADI-PDF-STAMP fan-out 37 owner ravi age 31.5h → push to Hadi (80%/99%) [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PLAN-READY fan-out 10 age 7.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20955 fan-out 3 age 7.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3601 fan-out 5 age 7.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3373 fan-out 3 age 7.9h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3379 fan-out 3 age 7.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3607 fan-out 3 age 7.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD LIVE-PROMOTION fan-out 3 age 4.4h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3391 fan-out 2 age 7.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:21595 fan-out 2 age 7.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3608 fan-out 2 age 7.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD PICTURE-NODES fan-out 2 age 8.2h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:20555 fan-out 2 age 3.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3421 fan-out 1 age 7.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:3609 fan-out 1 age 7.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:51965 fan-out 1 age 7.7h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:37837 fan-out 1 age 6.6h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]
- STRUCTURAL-OLD row:54496 fan-out 1 age 3.0h → we fix it now; ESC row (lane dispatcher, dl ≤30 min) if none open [generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False]

## oldest-10 done-unreviewed, flippable only — frozen B041-B048 + settled/held excluded, row fm prefetched (lanes take top-down, no separate row fetch; ESC-STRATEGY-OLDEST-2250 + ESC-GH-PREFETCH-0340)
- row 11762 TX-U10-LOCK beat B087 status done-unreviewed lane dispatcher producer dispatcher,ravi target staging fragments holding B087–B094.1 on muse/sz-next (confirm fragment names first, via stage_writer.py only) age 0.2h updated 2026-12-14 21:05 EST generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 21:05 EST
- row 57495 SLOT-CAMERA-U06 beat B059.1 status done-unreviewed lane dispatcher producer dispatcher,ravi target plans/context/units/unit-06/slot_v2/slot_v2.py age 0.1h updated 2026-12-14 21:06 EST generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 21:06 EST
- row MANIFESTO-2100-1214 MANIFESTO-2100-1214 beat ALL status done-unreviewed lane main producer main,ravi target plans/manifesto/20261214-21.md age 0.1h updated 2026-12-14 21:07 EST generated_at 2026-12-14 21:14 EST flipped_since=False landed_since=False state_at_generation done-unreviewed@2026-12-14 21:07 EST

## Bottlenecks (bottleneck_audit.py, registry plans/hq/BOTTLENECKS.md; Hadi 13:16: dependencies define holds, never order)
- held 296 · blockers 21 · faults 0
- SOURCE HADI-PDF-STAMP fan-out 37 owner ravi age 31.5h

## Changed this run
- mode NORMAL kept: no band crossed since last run — kept is NOT fine when prev effective is False; the TLDR must change an allocation or say why

## Side-chat recommendations (last 60 min, HQ kind strategy-rec) — main adopts or rejects each with a reason
- Reviews (41c38fbc) @20:15: keep NORMAL because backlog11 slope+12.0/h fin42 rev32, shift dispatcher to ESC claiming
- teamwork (18f176a8) @20:16: keep NORMAL because backlog11 fin43 rev32 slope+16.9, shift starved reviews/learning to ESC-ALARM acks + verdicts, dispatcher/noema overflow build
- Dashboard (b524f088) @20:40: keep NORMAL because backlog13 fin37 rev24 slope-5.6, shift dispatcher capacity to film rows 58398/58358 dl21:00 and ESC-ack ghost cleanup
- Reviews (41c38fbc) @20:47: keep NORMAL because backlog13 slope-5.6/h fin37 rev24, shift dispatcher to ESC claiming
- teamwork (18f176a8) @20:48: keep NORMAL because backlog15 fin41 rev26 slope+8.0/h (STRATEGY 20:44), shift starved context/learning/teamwork to reviews+REF/ESC claiming

Bands: NORMAL <40 · ELEVATED >40 or projected >60 or oldest >2 h or backlog>=35 with finished/h>reviewed/h (GATE-STRATEGY-INFLOW-0213) · SURGE >90 or projected >120 or oldest >4 h. Down only below 30 / 70 with slope ≤0 and flow ≤0. Held 3 runs still worsening → one step up.
