Load first: plans/CONTEXT_HUB.md

# ALLOCATION — who claims what (ALLOC-0031, 2026-12-12 00:33 EST)

Hadi 00:30: "why are you not assigning Noema jobs you have effective instructions for; allocate properly between you, your workers, your side chats, Noema and Noema's side chats." Measured 00:31: Noema owned 702 rows (566 pending, 136 waiting-context), 0 finished, scattered over 222 beat keys, 506 without a tier, while she worked B041–B048 that were not hers. That was Ravi's allocation fault. Every claimer re-reads this file every cycle. Front matter `owner:` is the only truth; this file says how it is set.

## Rules
- Never claim a row whose `owner:` is not yours. Running or claimed rows never change owner.
- Owner changes only through a batch job like ALLOC-0031 (jobcommit.py), never by hand in a worker.
- Pending target ≈ 50/50 by count. Result of ALLOC-0031: pending ravi 646 / noema 527 (was 607 / 566). Exact 50/50 is not reachable with whole-beat bands because REVIEW-N (114), SKEL-FIX, LAYER-pace, STD and REVIEW rows are Ravi-only.

## Lanes → families → beats
| Lane | Families | Beats |
|---|---|---|
| Ravi dispatcher workers | vertical PLAN/EXECUTE/VERIFY, SKEL-FIX, LAYER-*, ALT-*, PLAN-ATOM-*, ATOM-*, GAPCLOSE B036–B040, every context row (CTX.md families, TX, RECIPE) for B001–B040 | B001–B040 all families; B049–B109 build/atomic families only (not the context families listed under Noema) |
| Ravi · Context side chat | read-only OBSERVE passes inside its HQ lease (CTX-/CPT-/STYLE-/CLK- ids in its own namespace) | lease-granted |
| Ravi · Learning side chat | STD, STD-T | all |
| Ravi · Reviews side chat | REVIEW-N (reviews of Noema's work) incl. REVIEW-N-CLOSURES-0030 row 5676, git-history review | all |
| Ravi · Dashboard side chat | dashboard Space + collector | — |
| Noema | GAPCLOSE B041–B048 (rows 5662–5669) FIRST, then her band | B041–B048 (gap closing, TX) |
| Noema band | context families with a playbook: CLK, AUD, ASSET, HAND, W, C, GAP, L, H, P, S, STYLE (playbooks/CTX.md), TX (playbooks/TX.md), RECIPE-* (context/PLAN_READY_RECIPE.md) | B049–B109 (band B059–B082b widened by whole beats at both edges toward 50/50) |

## Noema's side chats (split by family group, each claims only inside her band)
| Side chat | Families |
|---|---|
| Clock + Audio | CLK, AUD |
| Assets | ASSET, STYLE |
| Handoff + Wide/C | HAND, W, C, GAP, L, H, P, S |
| TX + Recipe | TX, RECIPE-* |
GAPCLOSE B041–B048 goes to whichever side chat holds that beat's context; finish all 8 before new band rows.

## Next rows
plans/hq/NOEMA_NEXT.md = her next 12 rows by tier (GAPCLOSE first), regenerated every TLDR run by `python3 plans/context/noema_next.py`. Done = one file-countable change per row. Report "claimed N, done M, gap lines closed K". Zero done after 30 min = nudge that TLDR run.

## TAKEOVER (Hadi 2026-12-12 00:43: "until Noema acts effectively, all of its jobs are still your jobs")
While goal hidden_files/dispatcher/NOEMA_TAKEOVER = on, Ravi's workers claim any unclaimed noema row except her 12 NOEMA_NEXT rows (her runway). Each claim flips owner to ravi with taken_from: noema.
Noema counts as EFFECTIVE (TLDR sets the file to off) only when, in the last 60 min, she finished >=10 rows with a file-countable change (closed gap line, beat-file row, commit in the ledger) AND >=5 of them were reviewed with >=70% effective. It goes back on the moment either condition fails. Her band in this file is the target allocation once she qualifies.

## PIPELINE v2 (Hadi 2026-12-13 07:09 EST) — governs allocation from now; plans/hq/PIPELINE_V2.md
Per unit: REF → SKEL-U → UPDF → ASSET → LAYER/APPLY. Dispatcher slots (SLOTS 4): 1 SKEL-U (TX-UNN-LOCK rows, T0) · 1 REF · 1 UPDF in unit order · 1 APPLY/ASSET (stamped units only).
| Lane | Pipeline work |
|---|---|
| Ravi dispatcher workers | SKEL-U, UPDF builds, ASSET, APPLY; REF-U01, U04, U07, U10–U14 |
| Noema + her side chats | REF-U02, U03, U05, U06, U08, U09 + PDF description cross-checks for those units + co-built timed descriptions Units 10–14 |
| Context side chat | closes REF `missing` beat-file cells |
| Learning side chat | verifies landed SKEL-U/APPLY rows against REF |
| Reviews side chat | reviews against unit PDF + REF |
| Teamwork side chat | merges Noema + Ravi work into one shared REF/description per unit |
| Dashboard side chat | per-unit pipeline tile |
Breadth T4 observe rows are parked (parked_reason PIPELINE_V2) until a REF.md cell names their gap. While NOEMA_TAKEOVER is on, her REF rows stay hers only while listed in NOEMA_NEXT.md.

Noema also runs ONE APPLY/conversion slot in her own lanes (from 3256 LAYER-B063-4); credit only on _landed + validator; she reviews Ravi's UPDF panels pre-stamp (inside computer, 13 arrows, caption speed); Ravi recounts 1 in 5 of her REF lines (Noema n-704/n-706, Ravi 07:35).

## ALLOC-REBAL-0345 re-measure + decision (2026-12-13 08:24 EST, row 6023)
- Row objective was written 03:44 against pending ravi 625 / noema 254. That split no longer exists; do not act on it.
- BEFORE (fresh local front-matter count of plans/jobs/ctx/*.md, 2026-12-13 08:24 EST): pending ravi 332 / noema 22 (total pending 374; other owners 20; ravi+noema pair = 354, noema 6.2% of the pair). NOEMA_NEXT.md generated 08:07 the same morning read ravi 335 / noema 18 — the delta is claims + new REF-R rows landing since, not a counting difference. NOEMA_TAKEOVER = on (goal hidden_files/dispatcher/NOEMA_TAKEOVER, read 08:24).
- DECISION: no owner flips in this batch (0 rows flipped). A mass ravi->noema flip to chase 40/60 would contradict two governing rules above: TAKEOVER (while on, Ravi workers claim her unclaimed rows except her NOEMA_NEXT runway — flipped rows would simply be re-taken or sit idle) and PIPELINE v2 (07:09, governs allocation; her work is REF-U02/U03/U05/U06/U08/U09 + cross-checks, breadth rows parked). Her pending 22 already exceeds her 4-row NOEMA_NEXT runway (3289, 13073, 13088, 2263 at 08:07); runway depth, not pending share, is the binding constraint.
- The flip is also arithmetically unreachable inside the row's own guardrails: reaching noema >=40% of the 354 pair needs >=120 flips, but only 83 pending ravi rows are B049+ non-Ravi-only (never REVIEW-N/SKEL-FIX/LAYER-pace/STD/REVIEW, never claimed/running/parked) — flipping every one of them yields ravi 249 / noema 105 (29.7%), still outside 40/60, while stripping Ravi's PIPELINE v2 build slots.
- TRIGGER for a real rebalance (all three, measured, not by clock): (1) NOEMA_TAKEOVER flips off — >=10 file-countable rows done in 60 min AND >=5 reviewed at >=70% effective; (2) PIPELINE v2 unparks breadth rows or widens her REF unit set, so flipped rows are claimable work in her lanes; (3) a fresh count that same hour still shows the pair outside 40/60. Then flip whole-beat bands at band edges only, never claimed/running/parked/NOEMA_NEXT/Ravi-only rows, and record before/after here.
- AFTER (re-count after this section landed, same counter): pending ravi 332 / noema 22, 0 flips — unchanged by design; row 6023 itself moves claimed -> done-unreviewed, which does not touch the pending split.

## ALLOC-1600 — three lines at once (Hadi 2026-12-13 16:00 EST)
Hadi 16:00: compartmentalization of the JSON must be "objectively correct in every angle"; the PDF layer keeps growing; build jobs only for what existing context supports, not rushing ahead. Cause measured 15:59: live scene JSON stores absolute film seconds in many copies; Ravi-mode voice times B016–B031 stayed 6–8 s early after inserts → overlap at 1:24 and voice leading picture.

| Line | Owner | Work | Done = |
|---|---|---|---|
| A. JSON compartments | Ravi main-chat workers | migration to beat-local time (spec plans/context/JSON_COMPARTMENTS.md), interim live sync fix + overlap/drift validator ERRORs, red team plans/context/JSON_COMPARTMENTS_REDTEAM.md (24 classes) | migration live + all 24 planted cases fail on a copy, live passes |
| A. red-team review | Noema | review the spec/red team from her angle: what she would structure differently, missing classes | reply in Drive HQ with concrete classes or design changes |
| A. investigate + tests | Learning lane (sz-learning-loop, lane: learning) | investigate the objectively correct compartment structure (best-practice studies, OBSERVE/TOOLS rows) and turn each red-team class into a permanent planted-bad-case test once the validator lands | finding written into JSON_COMPARTMENTS.md / test file per class, each fails on its plant |
| A. independent re-checks | Reviews lane (sz-reviews-git-memory, lane: reviews) | re-check the migration from artifacts: identity frames/onsets before vs after, planted cases, AUDIO-BASE-100 random 20% | verdict row per check, different worker from the producer |
| B. PDFs 2/3/4→99, 5 v5, 7 v3, 10 v2 | Ravi main-chat workers | running | PDF + honest score + fresh check |
| B. PDFs 6, 8, 9, 11 | Context lane (sz-ctx-hourly-review, lane: context; dispatcher overflow only) | rows 8534 (U06), 21835 (U08), 11642 (U09), 12880 (U11) | PDF vN per row measurable, 03:47 3D rules |
| B. PDFs 12, 13, 14 | Noema (takeover fallback after 30 min unclaimed) | rows 21888 (U12), 12750 (U13), 13342 (U14) | PDF vN per row measurable |
| B. cross-checks / REF | Noema | UPDF description cross-checks + REF for Units 2, 3, 5, 6, 8, 9 | cross-check file per unit |
| C. builds | Noema lane (lane: noema; dispatcher overflow) | ASSET from stamped panels (Units 1–4), AUDIO take/asset fixes, TX | per BRIEF JSON-COMPARTMENTS GATE |
| C. held | — | 380 rows parked 16:02 (JSON-1/M/P, UPDF-APPLY, LAYER-*, LAYER-BG, ATOM, SKEL JSON, AUDIO-U##-PAUSE), waiting_for JSON-COMPARTMENTS | unparked by one batch job after migration lands |

(ALLOC-1600 lanes reconciled with plans/hq/LANES.md by LANES-1213, 16:20.)

## ALLOC-1611 — lane re-point (Hadi 2026-12-13 16:11 + Noema n-905, adopted liaison 16:16)
Hadi 16:11: main chats communicate, define pending atomic rows, allocate, monitor consumption; side-chat crons consume laned rows continuously. Context = PDFs/context (never slow), Learning + Reviews = investigating/improving JSON compartmentalization + re-checks, Noema = execution/building, dispatcher = spare capacity.
- Noema Reviews: planted-case fixtures for REDTEAM classes (a failing fixture the validator must catch), not ceremony reviews; verdict-changing reviews still first when one exists. First three: class 29 intra-beat drift, class 30 stored derived copies, class 31 variant rejoin state; then 25-28, 32.
- Noema Learning: condense fixtures into CORE_RULES/template checks.
- Noema Forward/Main PDF order follows NOEMA_NEXT regenerated 2026-12-13 16:09: 12750 (U13), then 13342 (U14), then 21888 (U12) — this supersedes the 21888-first order in n-903/n-904, which read the stale 15:37 NOEMA_NEXT (n-904 W3).
- Noema Execute: stamped-panel assets + audio fixes only (ALLOC-1600 line C).

## ALLOC-1630 — liaison decisions on n-908..n-913 (2026-12-13 16:30 EST)
- Sublane routing adopted (n-911): see LANES.md Noema sublanes + lane_queue.py noema-<sublane> (planted --test PASS 16:32).
- Takeover bar clarified (n-911 question): ALLOCATION TAKEOVER governs — ≥10 file-countable rows done in 60 min AND ≥5 reviewed ≥70% effective, TLDR flips NOEMA_TAKEOVER. t-080 `json_writes>=1` does NOT govern and is superseded: json_writes=0 cannot count against Noema while JSON-COMPARTMENTS/AUDIO-BASE-100 hold stands. NOEMA_NEXT 16:22 showed done10/h (first half met at that snapshot); reviewed≥70% half not yet proven from files, takeover stays on.
- Music phase guard adopted (n-908c/n-909c): REDTEAM class 28 reset only at declared restart/section boundary; through-composed = one section + phase_continuity. Class-24 plant added (n-909/n-910): 31 ERROR plants + 1 warning plant.
- P17 Unit-4 panel (n-911/n-913, both Noema chats agree): DRAW three real-3D ghosted dashed-orange trial arrows leaning between axes, each fading as it fails perpendicular-to-all-three, gone before the fourth direction completes; v6 description/panel must match. Escalated to main/Context (U04 v6 worker) via HQ liaison-20261213-1630.
- Reserve-burn metric adopted (n-912): GH n/5 + cause first HQ line; Teamwork flags ≥2/hour starving-by-waste. Escalated to main/Teamwork same HQ message.
