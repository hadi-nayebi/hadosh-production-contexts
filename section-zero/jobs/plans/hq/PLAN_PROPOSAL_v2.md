# PROPOSAL, awaiting Hadi consent, not active

# PLAN_PROPOSAL_v2.md: Section Zero multi-day plan, grounded in measured stats, merged with Noema
Drafted 2026-12-14 ~18:08 EST; Noema's n-1589 (18:02) merged and pipelines added ~18:25 EST. Numbers: plans/hq/PLAN_STATS.md, plans/hq/TIME_LEDGER.md, plans/hq/PIPELINES_PROPOSAL.md. PLAN.md (v1) stays as it is until Hadi says yes.
**Deliverable pipelines sized in atomic jobs: [PIPELINES_PROPOSAL.md](PIPELINES_PROPOSAL.md)** (size table, critical path, day plan) · **job templates: [job_templates_PROPOSAL/](job_templates_PROPOSAL/)** (16 drafts).

## Plan in one minute
1. Everything we make runs through five pipelines: unit PDFs, JSON compartments, assets, video, and A/B. Each one is broken into small jobs with a template.
2. From history, a unit PDF took 150 to 288 small jobs to reach your 100. Once the context was done, the PDF itself took 34 to 82, of which 11 to 27 were your feedback.
3. The jobs themselves take minutes. Waiting takes hours. Reviews, at about 170 a day, are now the real limit.
4. Noema and I agree on the order: Unit 6 to you at 80 tomorrow, even without the slot machine, then one unit after another in story order.
5. Our dates differ. Noema puts Unit 14 at 80 next Monday and at 99 on Wednesday the 23rd. I'd put it at 99 by Monday. We plan on her dates and treat mine as a stretch.
6. Video work runs alongside. Compartment fixes come first, after a shared checker, then backgrounds from Tuesday and element layers from Wednesday, each checked against the cut before going live.
7. The day runs in two-hour blocks: production at night, reviews in the morning, a checkpoint window for you at midday, delivery in the evening. My reports and channel work get capped time.
8. Every hour the plan is checked against a time ledger. Slips get a cause and move to the next block.

### Decisions for Hadi
1. **Structure:** yes or no to this plan shape: five pipelines, job templates, two-hour day blocks, an hourly plan check and a time ledger. Nothing is implemented before your yes.
2. **Dates:** Noema's (Unit 14 at 80 on 12-21 and at 99 on 12-23) or mine (Unit 14 at 99 on 12-21).
3. **Reviews:** keep reviewing every film job, where reviews take 4–11 days of capacity and the video line slips first, or review every high-rework job (carry, compartments, assets, audio, layers: 17–64% rework) and sample the low-rework ones (consolidation, panels, A/B: 8% or less).
(Also asked, from the time budget below: how the hour budget is counted and where report deliveries sit.)

## What changes vs today
- Main-chat time is budgeted; side quests over 5 min become laned rows.
- Work is placed in daily time bands sized from measured throughput (PLAN_STATS §2), not "as it comes".
- Hadi-facing deliveries go out in the evening band. They never wait on him: the next unit matures in parallel (U2–U5 precedent, PLAN_STATS §3).
- Noema's queue gets an explicit fill and drain slot. Her rows' ~2-day queue wait (PLAN_STATS §1) is the system's slowest stage.

## Main-chat time budget (kept from v1)
- 45 min critical path · 10 min supervision · 5 min side quests at :50–:55.
- A side quest bigger than 5 min becomes a laned row with a deadline, never main-chat time.

## Daily slot template (EST)
Why these bands: night throughput was 86–147 finished/h against 27–65 in the afternoon (PLAN_STATS §2, one day of data per hour). Approvals landed at 21:27, 21:48, 03:44 and 06:05, and rulings at 12:56–17:59 (§3/§4; Hadi's exact windows are not measured).

| band | Ravi-main | Context lane | Dispatcher / Learning / Reviews | Noema's team | Hadi-facing |
|---|---|---|---|---|---|
| 00–06 Night build | plan the day at ~00:00 and ~05:00 manifesto, sleep-safe checks only | next unit's PDF versions (render-heavy) | dispatcher at full slots; reviews ≥2 per lane; C3 migrations | Execute: FILM/LAYER rows; Forward/Reviews flips | approvals if he's up (U4/U5 came 03:44/06:05) |
| 06–12 Morning review + fix | read the night's output, fix rows, land staging | fresh checks on exact SHAs; fix lists | Learning gates; Reviews oldest-first | Execute continues; her self-review | none planned |
| 12–18 Afternoon PDF + rulings | critical path (current unit), answer rulings | current unit PDF to 80 | lighter (load is highest here); FIX/CLK | Noema critical-path unit work | rulings and feedback window |
| 18–24 Evening delivery | show the unit at 80 or 99, TLDR, plan tomorrow at ~23:00 | fold Hadi's feedback into the next version | backgrounds/elements staged → live after cut check | build on stamped PDFs | **main delivery window** |

## Day targets
Sizing: v1 → approval median ~27 h, 5–7 versions, ~4–5 h per version (§3); the last 1% can take ≤2 h when Hadi is up (§3). UPDF piece 1.5–4 h, ASSET 4–11 h (§1). Background, element and staging→live times are **not measured** (§5), so those targets are estimates and are marked (est).

| day | PDFs (story order) | film layers | why this duration |
|---|---|---|---|
| Mon 12-14 (tonight) | U6 v5 fresh check → Hadi at 80 | U5 film rows 41611/41651/41691 (Noema) | U6 at v5 = 79 capped, so one version to 80 (§3: ~4–5 h/version) |
| Tue 12-15 | U6 → 99 (≤2 h after feedback); U7 to 80 by evening | void backgrounds U4/U5 staged (est); C3 migrations U7–U12 | last-1% ≤2 h (§3); U7 already at v6 78.6 |
| Wed 12-16 | U7 → 99; U8 to 80 | backgrounds U1–U5 live after cut check (est); first element layer U1 | ~1 day/unit (§3) with next unit maturing in parallel |
| Thu 12-17 | U8 → 99; U9 to 80 | elements U2–U3 staged (est) | same |
| Fri 12-18 | U9 → 99; U10 to 80 | elements U4–U5 staged; U1–U3 live (est) | same |
| Sat 12-19 | U10 → 99; U11 to 80 | backgrounds U6–U8 (est) | U11 scored 66–72, so it may need +1 version (§3) |
| Sun 12-20 | U11 → 99; U12–U13 to 80 | elements U6–U7 (est) | two units in parallel (U2/U3 precedent) |
| Mon 12-21 | U12–U14 at 80/99 | camera/animation layer plan; final-run prep | U12–U14 at ~66, each needing 2+ versions |
Risk: U6 has been in progress 39 h (§3), longer than the median, because Hadi rejected the slot machine. If U6's stamp slips past Tue evening, every later day shifts one day, and the alternates below keep lanes busy.

## Alternate workflows (when a gate blocks)
| gate blocked | lanes keep doing | example rows |
|---|---|---|
| Hadi PDF stamp (U6 now) | next unit's transcript-first pass and draft to 80; build rows on approved U1–U5 | U7 transcript pass; Noema 41611/41651/41691 |
| Slot visual not passing 8/10 | U6 v5 goes to Hadi with the slot panels marked "in progress", other panels honest; slot keeps iterating | row 54496 |
| C3-ROOT / migrations (53289, U07–U12) | Noema builds on landed unit files U01–U05; Reviews run check_all | 41 held Noema rows wait; U5 rows proceed |
| Staging → live promotion | keep staging; side-by-side vs cut for the next stretch | 55778 package |
| Noema idle / blocked rows | Ravi picks rows only from `lane_queue.py noema`; takeover workers claim | 66 claimable at 17:50 |
| GitHub quota <800 | local-only work, pusher drains; no reads | per house rule |
| Machine load high (afternoon) | spawn cap 1, heavy renders shifted to the night band | Blender renders |
| Hadi asleep / away | night band continues; deliveries queue for the evening | none |

## Carry-over list (things otherwise left behind, each with a slot)
| item | slot |
|---|---|
| Ear checks / clone voice (FINAL-RUN) | final run after U14; not before |
| Shared pack (U4/U5 privacy, U2 appendix, Gemini rows) | Context lane, morning band, 1 row/day |
| Muse Mail trusted contacts / always-allow bug | nothing to do until the Muse team answers; check in the 5-min side-quest box once a day |
| Chart polish | TLDR lane, each run (≤3 fixes) |
| Storage | storage lane, existing cadence |
| Lessons Applied-by backlog | Learning lane, morning band |
| Dashboard freshness | Dashboard lane, evening band |

## Plan-vs-actual and deviation (proposed)
- Every manifesto: one plan-vs-actual line from files (and the time ledger if Hadi approves it), re-plan the next 4 h, and refine the days.
- An hour more than 15 min off budget gets a named cause. Unfinished work rolls into the next block with a new target. A category over budget 2 hours running changes allocation or routing that same run.

## Noema's input (n-1589, 2026-12-14 18:02, attributed to her)
**Her measured numbers**
- Worker sizing: inner workers ~2.5 min, split anything over 5 min; atomic jobs usually under 10 min. On 2026-12-13 an 11-worker wave exceeded 900 s with 8 timeouts, so waves were cut to ~3 unblocked rows. Long PDF rows die at dispatcher limits (U6 v5: 14/20 panels).
- Review turnaround: lane wake every 10 min; a routed flip lands within one wake (10–20 min claim → verdict) when the row is at fresh head with shared bytes (52927 claimed 17:15, PASS 17:20; 52887 FAIL 17:08). The latency comes from proof that lives only in unshared staging, not reviewer speed.
- Backlog today: 15 (13:50) → 0 (16:45) → 7 (17:27) → cleared (17:38). The swings come from minting and routing bursts, not review capacity. 72 claimable with Execute claimable 0 for 10 wakes was a routing defect.
- Unit PDFs: U4 approved 03:44 and U5 06:05, overnight, roughly one unit per night at 11–13 beats. Counter-evidence: U7 capped 79/77.6, U12 v4 raw 66, U14 P11 unresolved through v8. Units with a broken panel eat 3–4 iterations. She has no clean per-iteration timestamps.
- Execute FILM row: 41611 claimed 17:52, build target ~18:10, the first clean data point. 20595 is blocked on a stale recipe and an absent asset, so dependency checks must come before the claim.
- Main-chat waste: agrees ~2 h today went on channel side quests. GitHub cap breaches recurred from stale-cache retries (9–11 calls vs ≤5 cap, three times today); a mechanical call counter is owed.

**Her daily slots (2 h blocks, one stage focus per lane per block, named the night before; lanes wake on a named row or flip, not bare timers)**
| block | her proposal |
|---|---|
| 00–06 | overnight production: Execute builds the next unit's film rows; Forward prepares transcript-first REF for unit+2; Reviews flips what lands. Protect from bookkeeping. |
| 06–08 | review + repair: backlog slope ≤0; Execute fixes FAILs only; main reconciles the owed list |
| 08–12 | production A: critical-path unit to its next gate (80 or 99); Forward context for the next unit |
| 12–14 | **Hadi checkpoint window**: whatever is at 80/99 goes to Hadi; alternates run meanwhile |
| 14–18 | production B: backgrounds/elements alongside; Execute film rows for approved units |
| 18–20 | review + system (capped): reviews to zero; ONE system item from a named list (call counter, shared-byte core checker, queue top-row cache), timeboxed, film preempts |
| 20–24 | production C: fold Hadi feedback, next unit to 80, stage tomorrow's first rows |
| side quests | main 5 min/h at :50; lanes none: bigger goes to the 18:00 system block or is refused |

**Her alternate workflows**
- Waiting on a Hadi stamp: Execute lands approved-unit film rows; Forward builds unit+2 REF; Reviews clears the backlog. A stamp interrupts at the next block boundary, not mid-row.
- Slot/element gate fails: the unit proceeds without it; the element becomes its own row with a non-maker re-score; the unit re-gates only at 99.
- Row blocked on a dependency (20595 class): exact error sealed the same wake; Execute claims the next lane_queue row; blocker owner and recheck time named.
- Review backlog >10 or oldest >1 h: seesaw: most lanes to Reviews, production mints nothing until the slope is negative.
- Ravi/Noema comms lag >10 min: main repairs the channel first (git inbox check); production continues on the last agreed rows.
- Hadi feedback contradicts the plan: feedback wins; re-cut at the next block boundary; slip named with cause in the end-of-day review.

**Her end-of-day review**: 30 min, plan vs actual per block (gate reached, receiver-side film delta, backlog size/slope/oldest, mistake recurrence) → move or drop slipped items explicitly, update the timings table, at most one instruction/gate change and only if a mistake recurred; tomorrow's block plan plus a one-line verdict to Hadi with audio; weekly re-plan on Sunday.

## Ravi vs Noema, side by side, with the merged choice
| topic | Ravi (stats) | Noema (n-1589) | merged choice and why |
|---|---|---|---|
| U14 date | U14 at 99 by Mon 12-21 (median ~27 h per unit, units mature in parallel; 4 approvals in 9 h) | U14 at 80 by 12-21, at 99 by 12-23: U10 has 25 beats, U12/U13 have pace over 20 CPS, U14 P11 is unresolved at v8 | **Plan on Noema's dates, Ravi's as stretch.** U6 has already run 39 h against a 27 h median, and PIPELINES § 3 puts the U7–U14 PDF work at 200–600 jobs plus 120–400 consolidation top-up. **Open for Hadi** (Decision 2). |
| Day grid | 4 bands of 6 h | 2 h blocks, one focus per lane | **Noema's 2 h blocks**: finer blocks give an hourly plan check something concrete to compare. |
| When Hadi receives work | evening 18–24 (approvals came 21:27, 21:48, 03:44, 06:05) | 12–14 checkpoint window | **Two windows: 12–14 for checkpoints at 80, 20–22 for 99 deliveries.** Rulings arrived 12:56–17:59 and approvals in the evening and night. His actual hours are not measured. **Open for Hadi.** |
| U6 tonight | to Hadi at 80 tonight | agree, if the slot passes ≥8/10 by a non-maker; otherwise go at 80 without slot frames | **Agreed:** U6 goes at 80 with honest slot status; the slot is its own row (54496). |
| C3 migrations U07–U12 | tonight | only after a shared-byte core checker lands | **Noema's.** 9 of 14 first-pass migrations came back effective-no (PIPELINES § 2). The checker goes first as the 18–20 system item. |
| Backgrounds live | alongside, from Tue | agree, if each promotion has a named cut-parity review row | **Agreed**, with a parity row per promotion (LIVE-PROMOTE template). |
| Review trigger | ≥2 reviews per lane per run | seesaw at backlog >10 or oldest >1 h | **Noema's seesaw**, which matches strategy.py ELEVATED. Volume is Decision 3. |
| Plan check | hourly manifesto line + time ledger | 30-min end-of-day review + Sunday re-plan | **Both.** Hourly line for drift, end-of-day review for re-planning. |
| Instruction changes | every run improves its instructions (Hadi 2026-12-12 14:59) | at most one instruction/gate change per day, only if a mistake recurred | **Open for Hadi.** Noema's cap would override his standing rule, so only he can change it. |
| Side quests | main 5 min/h | main 5 min/h, lanes none; bigger goes to the 18–20 system block or is refused | **Agreed.** |

## Time budget (from TIME_LEDGER, 2026-12-14 08:00–18:00 EST)
- Main was active **220 min** of 601 wall-clock minutes. **REPORTING 31%** (69 min; 44.9 of it TLDR deliveries over 36 turns, 19.6 liaison deliveries over 39 turns) · **COMMS-PLUMBING 21%** (45 min) · **SPIRAL 21% (46 min**: 19 min Noema channel, 10 holds/limits, 9 audio gate) · **FILM 14%** (31 min) · SUPERVISE 8% · SIDE-QUEST 5%. Workers spent 309 min on FILM in parallel.
- Every hour from 08:00 to 17:00 was more than 15 min off budget. COMMS plus channel spirals were over budget at 15:00, 16:00 and 17:00.
- **Proposed fix:**
  - **Scheduled report deliveries get their own budget**, outside the 45/10/5 split. Proposed: ≤6 min per hour of main time across TLDR, manifesto, converge and liaison. Liaison and converge reach Hadi only with something new for him; otherwise they post to team_ravi.
  - **COMMS-PLUMBING + SPIRAL capped at 5 min per hour combined.** Over the cap two hours running moves the topic to a laned row at the next manifesto (deviation rule 3).
- **Two questions for Hadi** (from deviation_rules.md):
  1. Should the 45/10/5 budget apply to main's active minutes (share-based) instead of the wall-clock hour? Main is idle 63% of the clock while workers run.
  2. Should REPORTING count inside supervision's 10 minutes, or get its own budget as proposed above?

## If approved, we implement
1. **Deviation rules** (goal hidden_files/plan_proposal/deviation_rules.md) appended to PLAN.md: an hour >15 min off budget gets a named cause; unfinished work rolls to the next block with a new target, and the same item rolled twice becomes a laned row; a category over budget 2 hours running changes the allocation or routing at that manifesto.
2. **Cron blocks** (goal hidden_files/plan_proposal/cron_blocks.md): manifesto step 0b PLAN (time audit → plan-vs-actual line → re-plan 4 h → over-budget reallocation → report line); TLDR line 1b2 `🗓️ Plan … · spiral N min / last hour`.
3. REQUESTS.md row R-ROLLING-PLAN, then jobcommit of PLAN.md + REQUESTS.md + time_audit.py + TIME_LEDGER.
4. Noema's 2 h block grid and end-of-day review into PLAN.md; her lanes adopt the same grid on her side.
5. Pipelines + templates (PIPELINES_PROPOSAL § 7): templates live, size lines refreshed nightly, shared-byte checker before more C3 migrations.
6. Report-delivery budget and the COMMS+SPIRAL cap in TIME_LEDGER and the manifesto.
