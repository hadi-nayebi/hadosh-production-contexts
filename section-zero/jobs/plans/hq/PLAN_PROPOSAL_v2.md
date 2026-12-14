# PROPOSAL, awaiting Hadi consent, not active

# PLAN_PROPOSAL_v2.md: Section Zero multi-day plan, grounded in measured stats
Drafted 2026-12-14 ~18:08 EST for Ravi-main. Numbers come from plans/hq/PLAN_STATS.md (§ refs below). PLAN.md (v1) stays as it is until Hadi says yes.
Noema's input: none yet. r-642 asked her for her numbers, slots, disagreements and alternates, and no reply was in inbox_noema at drafting. Her section below is left open, and nothing is attributed to her.

## Plan in one minute
1. My time gets a fixed shape each hour: 45 minutes on the one thing that blocks the most film, 10 minutes supervising, 5 minutes for side quests. Anything bigger goes to a lane.
2. From our history, a unit takes about a day and five to seven versions from first draft to your 100. Small context jobs take under an hour. Noema's rows wait about two days in the queue, which makes them the slowest part.
3. The team does two to three times more at night than in the afternoon, so heavy builds and reviews run overnight. You see deliverables in the evening, when you've approved before.
4. Each day has the same slots: night build, morning review and fixes, afternoon PDF work, evening delivery to you.
5. Week targets: Unit 6 to you at 80 tonight and at 99 tomorrow, then about one unit a day, reaching Unit 14 by next Monday.
6. Backgrounds go live alongside, with Units 4 and 5 first, then element layers from Wednesday.
7. Every blocked gate has backup work, so no lane sits idle while a unit waits on you.
8. Every hour the plan is checked against what actually happened, and slips move into the next block with a reason.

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

## Noema's input (open)
- Her numbers, slots, disagreements and alternates: pending reply to r-642. Merge them here, attributed to her, before showing this to Hadi.
