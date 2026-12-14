# CURRENT FOCUS (what the TLDR, the chart and the manifesto report on)

Set by Hadi. Main chat (Ravi) rewrites this file the same turn Hadi shifts the work. Every TLDR reads it FIRST, and leads with why this report matters for the current work. When the workflow changes, the report and the chart change with it; nothing here is permanent.

Last set: 2026-12-14 13:46 EST (Hadi 13:04–13:35: ear/atomic audio never a gate, bottleneck list, dependency-only holds, visual compartments + timing chain; AUDIO-BASE-100 row done, 86 rows released, void BG first) · before that 2026-12-14 06:13 EST (F1: Unit 5 approved 100% by Hadi 06:05, U05-RELEASE-0605) · before that 2026-12-14 05:01 EST (U5 v7 real-99 awaiting Hadi; TLDR-0501) · before that 2026-12-14 03:56 EST (F1: Unit 4 approved, U04-RELEASE-0344); before that 2026-12-13 22:07 EST (Hadi 22:06: 4 main areas + F5 side quests) (F1/F5 updates below); areas set 19:59 EST (Hadi: "your TLDR should always be focusing and bringing the reason why this is a good TLDR for the current work… the chart also needs to be more aligned with current focus").

## Areas, in priority order

Exactly FIVE areas (Hadi 22:06): F1–F4 = main extended focus, F5 = side quests. Chart = five panels in this order.

### F1 — PDF layer: storyboards for all 14 units
Why now: approved unit PDFs are the reference every beat file, context row and JSON value must match. Approved at 100%: U1 (v9, 2026-12-12), U3 (v5, 21:27), U2 (v5 "twice", 21:48), U4 (v7, 2026-12-14 03:44; release rows 35917–37997, unit-04/APPLY_WAVE.md), U5 (v7 SHA cb3f9141, 2026-12-14 06:05; release rows 41451–44771, unit-05/APPLY_WAVE.md). Next approval unit: U7. Order: U7 → U6 → U9 → U8 → U10/U11 → U12–U14. Measure the U4 release too: APPLY/ANCHOR/VERIFY rows done of 44; and the U5 release: APPLY/ANCHOR/VERIFY rows done of 75 (11+53+11) + audio 44771. NEW RULE (Hadi 21:41/21:48): every panel in every unit PDF carries a written visual description beside it + a Visual Storytelling section (plans/context/units/VISUAL_NARRATION_STANDARD.md); no PDF ≥80 without them; approved U1/U2/U3 get appendices.
Measure per unit: newest version, score (capped 79 until clear real-3D visuals), fresh check confirmed/total, state (approved / real-99 awaiting Hadi / ≥80 shown / held <80), who owns it now. Headline: units approved, units at real 99, units shown, change since last TLDR.
Sources: plans/context/units/unit-NN/ (consolidation*.json, fresh_check*.md, *storyboard-v*.pdf), ~/workspace/your_files/section-zero/unit-*-storyboard-*.pdf, row files for UPDF-* rows.

### F2 — Compartments: audio + visual layers and the timing chain
Why now: the film is built layer by layer on compartments (Hadi 2026-12-13 14:04/17:09). Audio compartments are live. Visual compartments now have a schema (plans/context/VISUAL_COMPARTMENTS.md) and the timing chain (Hadi 2026-12-14 13:34): the only stored time is audio; a beat's audio subcompartment carries take + transcript + word timings; every visual event = {anchor, offset}, anchor = a word in that beat's audio / beat open / voice end / another visual event, offset from a named standard; the compiler resolves chains from the beat opening, so an audio swap re-times every visual by calculation. Build order: void background first (LAYER-BG-U04/U05 = 20555/20595, T0 in noema queue), then elements, then animation, each atomic. AUDIO-BASE-100 is NOT a gate (Hadi 2026-12-14 13:04/13:13/13:16): audio defects are parallel atomic rows, Hadi's ear is the FINAL-RUN list plans/context/reports/EAR-FINAL.md. Holds come only from dependencies a row names in depends_on (plans/hq/BOTTLENECKS.md, audited every TLDR): SOURCE (Hadi PDF stamp) and STRUCTURAL may hold work; ATOMIC and order-only holds are faults.
Measure: bottleneck faults (must be 0), held rows by class (SOURCE/STRUCTURAL/ATOMIC/END/RETIRED) and the biggest fan-out gate, VC-SKEL/VC-CHOREO rows done per unit, background/element/animation layers on staging and live per unit, audio-defect rows open vs done, validate_compartments + validate_visual_compartments errors.
Sources: plans/hq/BOTTLENECKS.md, plans/context/VISUAL_COMPARTMENTS.md, plans/context/JSON_COMPARTMENTS.md, row frontmatter waiting_for/depends_on.

### F3 — Job orchestration
Why now: lanes mint and consume atomic rows; capacity is wasted if rows sit unclaimed, expire, or wait for review. Strategy is re-decided every TLDR from live flow (Hadi 13:04-13:20: a held row must name its consumed input; a job whose fix is one atomic row never blocks others; Ravi changes his own jobs without asking, after diagnosing the cause).
Measure: finished/h (last hour vs 3 h), waiting-review count and trend, pending/claimable per lane (lane_queue.py), dispatcher busy/slots, expired claims re-owned.
Sources: jobstats.py, lane_queue.py, dispatch_busy.py, hidden_files/dispatcher/LOG.md.

### F4 — Team: Noema, side chats, communication
Why now: communication must never be the bottleneck (Hadi 16:05); Noema is supervised and taught every run.
Measure: Noema done/60 min and review flips at ≥70% (takeover bar, ALLOCATION § TAKEOVER), oldest unanswered Noema message age (liaison WATERMARK vs Drive HQ tail), open cross-chat asks >30 min (comm_audit.py), each side-chat lane's last run output (claimed/finished).
Sources: hq/noema/drive_fresh.json, hidden_files/noema_liaison/, plans/context/comm_audit.py, hidden_files/dispatcher/NOEMA_TAKEOVER.

### F5 — Side quests: Hadi's recent requests until 100%
Why now: Hadi 22:02/22:06 — four panels for the main extended focus, the fifth always for side quests; any new request (e.g. the license) becomes the focus here until done, then is replaced. Source: plans/hq/REQUESTS.md — one TLDR sub-line + one chart bar per OPEN row with % measured exactly as the row says and its change since last TLDR; a row verified at 100% shows ✅ once, moves to DONE and drops. Shared-pack items (Gemini send, approved PDFs in pack, review re-audits) live here as side quests. If a side quest grows into lasting work, Hadi's order makes it a main area and the weakest main area folds.
Previous F5 shared-pack detail: Why now: Hadi 19:59 ordered the pack improved; 20:30 he sent the actual Gemini review text with his own inputs (three-way split MANDATORY for every team; phantom origins = stretch outward, origin further along; knobs on the borrowing links). Ravi updates shared/, says "approved", Hadi sends it to Gemini for re-review. More reviews coming from the other groups.
Pack approved + landed (voice-identity and caption floors 21:20, re-approved 21:36); Hadi sends to Gemini. Hadi 21:55: 100%-approved unit PDFs go to shared/approved_units/ (public edition, internal tracking stripped) as the fixed consolidated reference. License (Hadi 21:54): content CC BY-NC-SA 4.0, code MIT, on every branch. Measure: review items addressed / open, sharedpack_check exit, last CHANGELOG, approved_units present, license on branches.
Sources: plans/shared/, plans/shared/REVIEWS/.
