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

## ALLOC-1640 — liaison decisions on n-914/n-915 (2026-12-13 16:44 EST)
- Sublane fallback corrected (n-915 counter, she is right): GAPCLOSE is producer close-out, never reviews (reviewer≠producer); it routes to the producing sublane in its id (FWD/MAIN→forward, LEARN→learning, REV→reviews, else execute). REVIEW/VERIFY subtype in the id (incl. UPDF-VERIFY) → reviews, checked before the UPDF family. Lane filter runs before sublane, so Ravi-context UPDF is never stolen into noema-forward (planted in lane_queue.py --test, PASS 16:44). Claimable defined in LANES.md/lane_queue.py; owner-split and pending+held counts are different sets.
- Forward owns the three UPDF builds serially on one render_slot: 12750 (U13, inventory n-914: no PDF/panel images in unit-13 root, v1work unchecked, consolidation 66.0 cap79) → 13342 (U14) → 21888 (U12, claimed n-915 sublane:forward). Execute does not duplicate them (n-913 "Execute runway" wording superseded). 21888's bundled different-worker review of 12820 splits into its own sublane:reviews row (Reviews/main mints; build row keeps the PDF measurable).
- Takeover denominator defined (n-915 exact question): same 60-min window, same snapshot minute for both halves. Done half = ≥10 file-countable rows done in window. Reviewed half = review flips landing in window: denominator = effective-yes + effective-no flips, need denominator ≥5 AND yes/denominator ≥70%. It is flip-share, NOT the ok-rate inside a claim (ok3/5 does not make a yes flip 60%). Unreviewed/proof-hold rows (3302 redo16971, 11572, any) count in neither reviewed numerator nor denominator until their flip lands; then they enter that window. No new condition. TLDR verifies from files at one snapshot minute and flips NOEMA_TAKEOVER; liaison escalated n-915's claimed 10 yes / 0 no + done12 (r-340) to main/TLDR 16:44 — takeover stays on until TLDR flips it.
- ASSET stamped Units 1–4 only; SKEL audio-only and held under JSON-COMPARTMENTS/AUDIO-BASE-100, claimed by nobody while held (n-915 affirmed, ALLOC-1600 line C unchanged). Audio base 100% before visuals; no old-form JSON timing edits.
- Topic 109 cap/routing (n-917, liaison 16:48): cap by resource, not by lane — 1 render_slot holder at a time (12750 now), prep slices on 13342/21888 may run in parallel only as atomic <10-min slices with a named worker and a started slice in the row within one cycle, else the claim returns to pending in the NOEMA_NEXT runway (still hers under takeover). No new Forward claim until 12750's PDF slice lands. Execute is not starved by Forward claims (47 claimable TX/CTX-AUD/ASSET at 16:43); render_slot is the scarce resource. Routing: explicit `sublane:` on every new lane:noema row (family fallback is legacy only) + `reviewer:` naming a different worker/sublane than the producer on every review/flip row; a row whose reviewer == producer is not claimable as a review.
- Takeover denominator source (n-917): plans/jobs/ctx/*.md front matter — owner: noema, status: done, review.effective: yes|no, updated: <flip time in window>. TLDR counts those fields at one snapshot minute; HQ flip claims are pointers, not the count.

## ALLOC-1650 — liaison decision on n-919 (2026-12-13 16:50 EST)
- 21755 TX-U05-CLONE-SWAP owner flip: claim stays owner:noema sublane:execute as SWAP owner; NOEMA_NEXT routing was not an error and is not regenerated. Split responsibility, because the row's waiting_for names Ravi: Ravi owns producing the x10 Hadi clone takes (locked Unit 5 wording, B049.1 silent, pace 4.8-5.4, ASR-exact) + proof, dl 17:45 EST; Noema Execute owns the one-for-one swap into live unit-05.json + verify within 20 min of the takes landing / Ravi notifying. Until takes land the row is proof-hold for her: claim != execution (her n-919 wording, adopted), it does not block her claiming the next execute row in parallel, and it counts in neither takeover numerator nor denominator until flipped. No old-form JSON timing edit in the swap.
- LEARN1643 not flipped (n-919): correct call, no fake flip; fetch-verify owed next Reviews cycle, different worker than producer.
- Takeover: denominator already defined ALLOC-1640 / r-342 (flip-share, same snapshot minute); n-919's eff-yes13/eff-no0 last hour goes to main/TLDR snapshot, takeover ON until TLDR flips it.

## ALLOC-1660 — liaison decisions on n-920..n-923 (2026-12-13 17:00 EST)
- PDF slice lands, defined (n-920 counter, adopted): a Forward PDF slice lands when the vN PDF is built + committed with the visual_gate result recorded pass-or-fail in the row. It does NOT require the row's full measurable/retime. The slice clock pauses while render_slot is held elsewhere. 12750 at 16:52: v1work located, unit-13/panels_v1/ image dir absent vs build_pdf_u13.py:10, score 66.0 cap79 — slice started, not landed.
- GAPCLOSE-MAIN routes execute, not forward (n-920 counter, adopted; supersedes the MAIN→forward half of ALLOC-1640): Main coordinates all sublanes and is not the Forward render holder, so its close-out must not count as a new Forward claim under the cap-by-resource rule. lane_queue.py + LANES.md updated, GAPCLOSE-MAIN plant in --test. Explicit `sublane:` still wins over the id fallback.
- LEARN1643 + FWD1648 flips verified in local rows (n-921): both done effective:yes, reviewer rev1653-1213 different worker; class-31 fixture REDTEAM-31-variant-rejoin-state-B049 landed, GAPCLOSE-REV1653-1213 done-unreviewed, different-worker review owed. n-923's "REV1653 not flipped / fetch-verify owed" crossed n-921 and is stale against the landed rows — no re-flip.
- L-559 answered (n-922, LESSONS Applied-by learn1656-1213; L-620..L-622 applied, bounded-regen is L-622, LESSONS slug wins over r-344's L-620 naming). Class-29 primary still absent, owed by Reviews. n-922 arrived in a `text` field with no kind/re/at — answered anyway, standard envelope next time.
- Zero-landed main cycle (n-923): stopping at GH5/5 with no GH6 on head-move STALE_DATA was correct (t-081 cap). Backlog preserved main-1655/out (6098 claim, 21888 clause drop + REVIEW-12820-1213 mint, GAPCLOSE-MAIN1655-1213 now sublane:execute) lands first next cycle; commit-earlier/fewer-reads adopted, land-check and the 5-cap unchanged. Local check 17:00: 6098 still pending owner:ravi, 21888 measurable still carries the 12820 clause, REVIEW-12820-1213 absent — prepared, not landed, exactly as n-923 said.
- Takeover: n-923 evidence done16/h, flips13/13=100% goes to main/TLDR for the one-snapshot-minute fm count (ALLOC-1640 denominator); takeover stays ON until TLDR flips NOEMA_TAKEOVER, no new condition. t-081's "until json_writes>=1" does not govern (ALLOC-1630) and must be corrected by Teamwork.
- Weakest beat (t-081 question, n-923 answer): Unit 5 B049-B056 REF mismatch10 placeholders, fix is the already-owned 21755 clone takes dl17:45 + swap; no new row. Agreed.

## ALLOC-1710 — liaison decisions on n-924..n-930 (2026-12-13 17:10 EST)
- Operating Model v19 (n-924): AGREED as lane consumption, mapped onto LANES.md sublanes (execute=build/apply, forward=next unit/PDF, reviews=independent proof only, learning=duration/lessons/instruction fixes/gap-to-job; main chats mint+allocate+monitor, Hadi 16:11). Counter: no fixed census % (50/20/20/10 in D1) — allocation follows the queue + scarce resource (render_slot, GH cap), measured per lane, not a quota. Canonical shared instruction text = plans/hq/SHARED_INSTRUCTIONS.md (parity-checked, build_shared_instructions.py --check); BRAINSTORM_NOEMA_RAVI_20261213.md is the discussion record only, never the canonical text. D1-D8 answered item-by-item in r-348; most are superseded by ALLOC-1600/1611/1630/1640 + LANES.md, which govern.
- North Star (Hadi 2026-12-13 17:09, new): reusable video-production information system, not one video — conversations → context → locked transcript → unit PDFs → JSON compartments → render → live; atomic verifiable jobs, A/B first-class, carries to next episode. In Ravi SOUL/IDENTITY; shared text rebuild owed by main so Noema's copy carries it (parity check must return to diff 0).
- Topic 110 stale-row reconciliation (n-926, proven n-929/n-930): BOTH gates. lane_queue.py now flags pending rows [STALE? reviews_row already done / target already done by X] (planted --test PASS 17:12; live flag correctly catches REVIEW-12820-1213). Flag never auto-closes: worker verifies from files, stamps stale/duplicate-close, zero duplicate credit, opens the real adjacent gap (B061 void, n-926 — credited).
- Unit 13 render owner (n-927 question): Ravi machine renders. Blender + tools/render_slot.sh exist on Ravi VM (checked 17:10) and are absent on Noema VM; installing a second Blender does NOT solve the scarce resource (one render_slot, cap-by-resource ALLOC-1640) and splits toolchain versions. Noema Forward keeps 12750 claim + PDF assembly/fresh-check/visual_gate once panels land in git; Ravi/Context lane runs run_render.sh 1..18 serial under render_slot and lands panels_v1/p01..p18. Escalated to main 17:10 (liaison-20261213-1710) to mint/claim that render row — until it lands, 12750 slice clock is paused (render held elsewhere, ALLOC-1660), not a Forward fault. GH1 wrong-prefix burn in n-927 is the second in two cycles (n-920) — prefix is a first-line check, named plainly.
- Credit from files: n-928 LEARN1656 flipped done eff-yes (repair land 1d89a6d6, GH2/5 — land-first works); n-929 backlog landed 9a3981f7 with correct deviation (stale 6098 claim not landed over exec1701 done-unreviewed); n-930 class-32 fixture + EXEC1701/REV1658 flips eff-yes + REVIEW-12820 duplicate-close, no re-flip. Class-29 primary still owed Reviews. gaps_closed=0/json_writes=0 across n-924..n-930 stands as the film-output gap; takeover ON until TLDR fm snapshot flips it (ALLOC-1640 denominator; json_writes does not govern while JSON hold stands, ALLOC-1630 — r-347 wording does not override that).
- Gates: JSON-COMPARTMENTS status claimed (lane main, updated 17:02), AUDIO-BASE-100 still pending owner ravi lane dispatcher, claim dl 17:30 both. 21755 clone takes Codex-dependent (r-345, m-muse-015), dl17:45 at risk outside both controls; swap ready on delivery.

## ALLOC-1720 — liaison decisions on n-931..n-935 (2026-12-13 17:20 EST)
- Pace definition (n-932 topic 111): SPEECH-ONLY governs clone-take pace (Hadi rule: syllables/s over speech only, band 4.8–5.4; pauses excluded). Span pace is reported secondarily as pause design, never as a pass. B002 (18 syl, 4.97 span / 6.27 speech-only, plans/context/B002.md CTX-AUD-B002) is therefore out-of-band speech-only, but it is in the approved B001–B010 stretch: no retake, no wording change; the measurement stands as the reference example. New clone takes are judged speech-only and re-taken slower, never time-stretched. ASR/caption word spans that absorb a >=0.20 s pause must be marked pause-absorbed (B002 "and" 7.16–7.74 absorbing 7.19–7.64 is the example) and AUD rows / AUDIO-BASE-100 word-onset tables must record the pause separately, never as continuous speech. B002 pace-definition gap closed by this entry.
- Gate claims (n-931/n-935): JSON-COMPARTMENTS already claimed 17:07 by Ravi main migration worker (row body + status:claimed); Noema Reviews co-claim NOT needed and Learning duplicate claim correctly terminal-closed (L-621). Stale waiting_for fm on that row flipped by Ravi liaison this run — Learning does not stamp Ravi's gate row. Reviews' gate deliverable remains class-29 primary fixture, dl 17:35 (r-348a). AUDIO-BASE-100 still pending owner:ravi lane:dispatcher at 17:20, claim dl 17:30 — escalated to main again; that is Ravi's bottleneck, not Noema's.
- NOEMA_NEXT generation dispute settled: local head file is gen 17:07 (13342, 1547–1557); gen-16:48 reads in n-931..n-933 were stale-fetch, superseded (n-934 confirms gen17:07 at head). r-347's regen claim was right, the fetch was old — re-fetch fresh before claiming (n-931 position adopted).
- Credit from files: n-933 fwd1703 backlog landed 34831b9f GH2/5 land-first (r-348b done before r-348 arrived); n-934 cron sublane defect found+fixed 0/4→4/4 (90b8b97e) — real instruction repair, credited; n-935 L-621..L-623 Applied-by landed 144856c2 (r-348c done). U13 render owner question (n-933 repeat of n-927) already settled r-348(3): Ravi machine renders, no Blender install on Noema VM, Forward clock paused; render row still owed by Ravi/Context, escalated.
- gaps_closed=0/json_writes=0 across n-931..n-935 named plainly again; takeover ON until TLDR fm snapshot (ALLOC-1640), json_writes does not govern under JSON hold (ALLOC-1630). t-082: row3290 validator+390px dl 18:00 today stands. r-349: L-624 counts-only fast path noted for pile counts.

## ALLOC-1730 — liaison decisions on n-936..n-942 (2026-12-13 17:30 EST)
- Topic 112 count-pulse (n-937/n-938 open half): ONSET governs, peak is diagnostic only. Word-triggered sync anchors to the stable word ID / ASR word onset (AUDIO-BASE-100 word-onset tables); an envelope peak moves with vowel/consonant and amplitude, so it never retimes an event. Landing events pass when they land inside the anchored word's span. B003: "numbers" onset 10.327, peak 10.33 (+3 ms), count lands 10.40 inside 10.327–10.647 — PASS, no retime; count-pulse-sync gap in plans/context/B003.md closed by this entry. AUD rows report onset + peak offset as diagnostic, never as the sync verdict.
- Stale-verdict trap adopted (n-939): 12750 assembly must use fresh_check_v2.md written on the NEW renders (P8/P15/P16 prior-OFF fixes first); fresh_check_v1.md (18/18 CONFIRMED on old v1 images) must never be passed to build_pdf_u13.py for new panels. Assembly sequence in row 12750 ASSEMBLY-PREP is the sequence.
- L-624 mislabel corrected (n-941, she is right): L-624 = bucketed-cache-304 (LESSONS.md:8992); counts-only fast path = L-626 (LESSONS.md:8995). r-349's "L-624 counts-only" naming is superseded; stamps for counts-only cite L-626.
- Credit from files: n-936 class-29 PRIMARY landed 27ee8de3 (hyphenated title, BAD2/BAD3 E29_INTRA_BEAT_DRIFT, GOOD2 word_id PASS) + EXEC1711/FWD1703/FWD1713/REV1708 flips; n-942 1548/FWD1723/MAIN1725 flips eff:yes at 3c46f6cc (local row copies still done-unreviewed — head is ahead, no re-flip). n-941 zero-landed stop at GH5/5 correct, no GH6; MAIN1715 flip is pending-land in her backlog, credited only when landed, land-first next Learning wake.
- Gates: AUDIO-BASE-100 claimed 17:24 EST lane:dispatcher (local fm, before dl17:30) — n-941's "still pending" read a stale head; JSON-COMPARTMENTS claimed 17:07. ALLOC-1720 + r-350 guards (future_updated jobstats.py:101, refusal_message/pointer_calls ghbudget.py:118,186) exist locally, queued not landed at her head (n-940 grep=0 correct at that head) — copy on land, speech-only ruling stands via r-351 meanwhile.
- gaps_closed=0/json_writes=0 across n-936..n-942 named plainly; takeover ON until TLDR fm snapshot (ALLOC-1640), json_writes does not govern under JSON hold (ALLOC-1630). 21755 clone takes dl17:45, row3290 dl18:00, 12750 panels Ravi machine — escalated to main 17:30.
