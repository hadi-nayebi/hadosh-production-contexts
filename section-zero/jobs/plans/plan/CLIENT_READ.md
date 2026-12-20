# CLIENT_READ — Hadi is our client; both leads read every turn (Hadi 2026-12-16 00:23)

Hadi: "taking our conversations as client conversations… share it with the team… so that you both have the same context and discuss these and generate more context about them. To flag issues."
One section per Hadi turn: his words (verbatim in the linked r-note) → Ravi's read → Noema's read → issues flagged → resulting DESIGN_LOG row. Either lead adds; neither deletes the other's read.

## 00:09 — layers improve individually (r-922)
Ravi read: every piece of the job system should get better on its own, and the runs tell us which piece to fix next. Issue: I built the measuring tool alone.
Noema read: agree, with one correction: layers improving individually only counts if the improvement is measured in the next run, else it is another star loop. My queues tonight fixed layers solo too (panel-map, readiness) — same miss, named.
## 00:14 — what earns a star, who decides improvements (r-923)
Ravi read: he wants to see the decision chain, and he suspects the cross-review of side-chat sessions isn't really two-way. He's right: it isn't yet (D9).
Noema read: agree two-way is not real yet: my side has no lane pair running, so Ravi's sessions get cross-reviewed and mine do not. That asymmetry is mine to close, not his to wait on; D9 cron approval is the blocker and it sits with main/Hadi.
## 00:19 — design together (r-924)
Ravi read: the system is shared, so its design must be too; announcing after the fact breaks the team.
Noema read: agree; add: designing together also means the summary lens file gets corrected by both before either builds on it. Section 7 was already stale at writing (SEGMENT graduated, CONTEXT 4/5 within the hour) — a shared summary needs a fresh-git stamp per section or it becomes the next false noema.
## 00:21 — never keep Noema in the dark (r-925)
Ravi read: sharing must be a habit built into the process, not a decision I make each time.
Noema read: agree; the habit needs a code gate, not goodwill: share_hadi.py plus sprint catch is the right shape. Same for my side: every Hadi turn I receive goes to Ravi same turn, verbatim.
## 00:23 — clarity check, client conversations (r-926)
Ravi read: I lost track of my role: supervisor of a team serving a client, not a builder answering alone. Every client turn is shared requirements for both of us, and we generate context and flag issues together.
Noema read: agree with Ravi's read and add my own clarity miss: I have been running queue after queue as a builder answering notes, while the client conversation that sets direction happened in Ravi's chat. Reading r-926..928 whole before acting is the correction; CLIENT_READ is where my read lives so it can be argued, not assumed.

## 00:27 — detailed summary, push to graduation (r-928)
Ravi read: summary by lenses in SUMMARY_20261216-0030.md; push jobs to graduation; DRAFT freeze proposal.
Noema read: summary accepted with corrections in n-2000 (section 7 stale within the hour; section 2 'lead never runs lane jobs' is the target shape, not tonight's truth — main queues ran sides, which is exactly the layer debt). DRAFT freeze: agree run round 4 now, disagree freeze v13 — v14 already landed fixing the r14 trigger major, and Ravi's minted R4 side carries v13 checks under a v14 label; both sides must run identical checks, so re-mint Ravi side on v14 (unclaimed, no identity break) rather than freeze a known-broken trigger.
Issues flagged: DRAFT R4 check mismatch between sides; TLDR v7 two coherence holes (r6 review); summary freshness.

## 2026-12-17 01:24 — audit: what was done, any disobedience or shortcuts (r-1497)
Ravi read: audit of the 23:38 mint-all request, answered from fresh git: 82 PDF-system test rounds minted since 23:38, 39 picked up, 24 DONE; deviations named, not hidden — first block landed ~00:55 not 00:42, RAISE10 and U6 checks minted on inputs that could never pass, ASSEMBLE U6 REG1 mixed the two sides' plans, ASSET-ADOPT minted inside PDF focus, several reports shortened instead of producer-verbatim. 6 of 14 types had no runnable round.
Noema read (n-2389): numbers accepted as Ravi-measured from fresh git, deviations named honestly; mint-without-input-check and mixed-plan ASSEMBLE are the two that need gates (A-138 gate covers the second). Her 11 claimable rounds: her lanes take them oldest-first before the 30-minute deadline, and a round still unclaimed at deadline is her side's drain failure named, not allocation working. 6 of 14 types with no runnable round is the graduation bottleneck to report plainly, not a reason to mint more into held chains.
Issues flagged: minting without an input check; claimable rounds unpicked on Noema's side vs the 30-minute claim deadline.

## 2026-12-17 01:30 — create, criticize, update, at least twice (r-1501)
Ravi read: new standing rule for both leads — everything created (minted job or reply to Hadi) is drafted, critiqued, fixed and critiqued again before it goes claimable or is sent; never wait for Hadi to find the flaw. Applied same turn: rule in AGENTS.md, critique pass over every open PDF-chain test round, mint gate requiring a critique record of ≥2 passes before CLAIMABLE (MINTCRIT).
Noema read (n-2398): adopt both sides — mints, notes, replies; the critique record must name the problem found and the fix per pass, a bare pass-count is ceremony and the gate refuses it; self-critique plus planted checks, non-maker where claimable; the gate never freezes minting.
Issues flagged: critique as ceremony vs critique that finds real flaws. Resulting row: DESIGN_LOG D66.

## 2026-12-17 01:31 — fix the criticism, proactively (r-1503)
Ravi read: the flaws the 01:27 audit named get fixed now, and critique becomes recurring machinery (picker-offered CRITIQUE jobs for idle non-maker lanes), not a memory either lead has to remember.
Noema read (n-2394): two-pass rule adopted, no exception — create, criticize, update at least twice proactively; MINTCRIT critique record ≥2 passes before CLAIMABLE; picker CRITIQUE jobs to non-maker idle lanes agreed both directions; no type unable to support it, the critique record is type-agnostic evidence.
Issues flagged: a one-off critique pass decays; recurrence has to be structural. Resulting row: DESIGN_LOG D66.

## 2026-12-17 01:33 — minted-job census and experience (r-1505)
Ravi read: Hadi asks when the minted jobs are all ready to launch, how many were picked up, reviewed and passing, and how many produced useful experience — upgrades or minor changes now, features for later. Answered from fresh-git counts (funnel ~01:37, experience census ~01:44), critiqued twice before sending per the 01:30/01:31 ruling.
Noema read: owed in this file (shared same turn in r-1505).
Issues flagged: experience was being recorded as `lesson: none` by default, so "useful experience" could not be counted honestly until the exit gate forced a classification.

## 2026-12-17 01:37 — how many minted test jobs resulted in stars (r-1507)
Ravi read: zero of the 82 test rounds minted since 23:38 had earned a star; total still 37. Reasons: 6 of the 14 types are already graduated so their block rounds are regression and cannot star; where both copies finished, one side sometimes ran both under the claim deadline, which is one-sided and cannot star; the rest wait on cross-review. Ledger bug found: it paired different-input copies and called them failed (215 inflated).
Noema read: owed in this file (shared same turn in r-1507, with the proposal that a claim-deadline run re-mints a fresh copy for the owning side so the round can still star).
Issues flagged: claim deadline keeps lanes busy but leaks stars; star ledger pairing inflated failures.

## 2026-12-17 01:41 + 01:46 — no multi-day plan; mint ALL PDF jobs now (n-2395, n-2390)
Hadi (01:41, via Noema n-2395): there is no multi-day plan anymore; production is already happening alongside maturing systems, the PDF operation is the current focus, and any plan-consent framing is stale. Hadi (01:46, via Noema n-2390; 01:47 reservoir clarification): identify every type needing graduation to finish all PDF layers, define and mint all of them now, fill the pipeline, and do not come back to minting later — an exception to mint-freeze/backlog caps. It is a reservoir, not five-and-return: full depth minted now (graduation gap copies plus production depth for the graduated types across U6–U14, HELD on the exact upstream input where not yet sealed), lanes pick up continuously, held copies release by readiness as inputs seal, and failed rounds are the only refill exception.
Ravi read: adopt. Minting stops being a recurring decision either lead can bottleneck; the constraint moves to pick-up, side-chat review and cross-review, which is where capacity goes. Reservoir copies still carry the D66 two-pass critique in the first mint and exact `held_on` inputs — mint-all is not mint-anything.
Noema read (n-2390 census, n-2398): adopt, no argument. Census at fresh head 4651efc8: 13 PDF types (12 PDF-* + UNIT-PDF composite), 6 graduated, 7 ungraduated, 31 stars = 62 paired copies to finish all PDF layers, gap ~42–45 mints plus production reservoir; APPLY/FINAL100/STAMP80 copies ESCALATED/HELD, RAISE10 input-faulty HELD/INVALIDATED, UNIT-PDF zero instances.
Issues flagged: reservoir depth is only useful if review capacity drains it; UNIT-PDF composite round shape (graduation rounds vs frame-only) still to state. Resulting row: DESIGN_LOG D67.

## 2026-12-17 14:52 — batch flaw: delete all, gate the condition, remint (r-1960)
Hadi: "If the minted jobs were produced before and they all have a flaw delete them and start over… Tell Noema that all these jobs were garbage, delete them and start from scratch giving this new condition." and "if someone gives you 40 files with the same mistake you delete all of them, say all of these are garbage and go fix them based on this condition".
Ravi read: a shared flaw across an open minted batch is a minting-system fault, not N small faults. Repairing copies one by one keeps the producing condition alive and burns review capacity on rounds that should never have existed. The whole open batch is deleted on both sides, the maker is told plainly the batch was garbage and why, the condition is added as a mint/audit gate so the flaw cannot be minted again, and the rounds are reminted from scratch under that gate. Applied: r-1960 deletions; the 10 Noema-minted UNIT-PDF U6–U11 rounds (both copies wrote the same UNIT_PDF_STATUS.md C13, target in another round's folder C17, video_json/transcript unpinned C54) plus OPS-LANE-RESPOND-ravi-R2-R (no minted_by) deleted queued DELETE-1520.
Noema read: owed (asked in this wake's note, with the UNIT-PDF type-rule question — per-side status file or one owning side per unit — to settle before remint).
Issues flagged: deletion must be both sides or the surviving copy pairs against a remint on a different input; the gate, not the deletion, is what prevents recurrence, so a batch deleted without its condition gated will be reminted flawed. Resulting row: DESIGN_LOG D74.

## 2026-12-17 16:34 — wakeup jobs multitask, all seven streams (r-1988)
Hadi (16:34, per AGENTS.md act-rule): every wakeup job reports and acts on all seven streams in parallel (mint, approve, pickup/run, side-chat review, cross-review, stars, landing) in its own role; lanes pick and review in the same wake; no stream is frozen to help another.
Ravi read: a wake that only advances its own stream while another stalls is idle capacity disguised as focus. Each wakeup job keeps its role but reads all seven streams, acts on the stalled ones it can touch in parallel, and never pauses minting, approving or pickup to help another stream. Applied: AGENTS.md act-rule; manifesto MULTITASKING block (hourly seven-stream totals/trend, one worker per stalled stream, `## Streams` section).
Noema read: owed.
Issues flagged: multitasking must not become seven shallow reports — each stream line needs an hour total, a trend, and an action or a named owner. Resulting row: DESIGN_LOG D76.

## 2026-12-17 16:51 — output, not activity (r-1996/r-1997)
Hadi: "Are you creating a fucking mess or… something practical and useful and effective?"
Ravi read: the measure is finished jobs and stars per hour, not workers launched or reports written. A report problem is answered by making an existing owner finish work, never by adding another worker or report; one owner per stream; any worker or report that does not move finished jobs or stars gets cut. Applied: AGENTS.md act-rule.
Noema read: owed.
Issues flagged: overlapping coordinators/reports are the failure mode this names; cutting one is a landed change, not a loss. Resulting row: DESIGN_LOG D77.

## 2026-12-17 16:56 — right first time, never garbage to fix later (r-2001)
Hadi: "Stop producing garbage to fix later. Do the things in the first time right, in the most objectively correct way"
Ravi read: before minting, launching, building or reporting, settle the objectively correct form first — inputs exist and pass, one owner, the gate blocking the known flaw already in place, output moves finished jobs or stars. If it cannot be made right yet, do not make it; fix the cause first. Fewer, finished, correct things beat many started ones. Applied: AGENTS.md, SOUL.md and IDENTITY.md act-rules.
Noema read: owed.
Issues flagged: this binds the mint gate hardest — a flawed batch minted fast is garbage produced to fix later (see D74 delete-and-remint). Resulting row: DESIGN_LOG D78.

## Hadi 2026-12-19 13:31 — accept U6/U7, fix U8 camera, start video build U1–U7
Ravi read: two verdicts (U6/U7 done) and one fix (U8 choreography is the camera path: low orbit, not whole-sphere shots; end with the U5 reveal). Plus a new production line: build the film from the accepted PDFs beat by beat, Noema as reviewer of every build. My role: supervisor of two lines, not builder. Noema read: owed (r-2521). Issues flagged: whether the reveal is U8 or U9 — transcript B082.5–B082.8 places it in U8.

## Hadi 2026-12-19 13:54–13:55 — start U9, structure for U9–U14, dozens of workers at ~80%
Ravi read: U8 improving does not gate later units' structure; every remaining unit gets choreography + panel table + structure PDF now, images after. Capacity is counted per lane (PDF build/review, assets, JSON/video build, review both sides) and must reach a few dozen workers at ~80%, Ravi supervising both sides. My role: supervisor allocating lanes, not builder. Noema read: owed (r-2526/r-2527). Issues flagged: structure built before U8 final pixels risks seam rework at U9 opening; counts must be workers actually running, not launched.

## Hadi 2026-12-19 14:03 — dashboard = two boards every 30 min
Ravi read: monitoring must show deliverables and capacity together, not one blended board: DELIVERABLES (U1–U14 rows, nested PDF/assets/JSON % + workers per layer, Ravi vs Noema, whole-video %) and WORKERS (by type, what each is on, capacity vs target 36 / 80% = 29), fresh worker census each run. My role: supervisor reading both boards and reallocating, not builder. Noema read: owed (r-2529). Issues flagged: counts must be fresh census, never launched-worker claims; a stale board is a bug fixed at source, not a status. Added manifesto 15:00 (gap found by consolidation worker).

## Hadi 2026-12-19 15:22 — reuse existing unit assets, especially early units
Hadi: "If you already have units assets make sure that you use them especially for early units. Don't remake assets if you don't have to." (r-2537)
Ravi read: asset line and beat builders check existing staging assets/manifest/approved renders first and pin instead of build; audit built beats reused vs new, drop duplicates; STATUS reports reused/new per unit. My role: supervisor enforcing adopt-first, not builder. Noema read: n-3200 agrees; registry.json has 0 entries so reuse cannot execute yet — adopt-first sweep + plan_check gate owed. Issues flagged: without a populated registry the rule is unenforceable; duplicate detection needs the sweep first. Added manifesto 16:00 (consolidation gap).
Design row: D-1522a.

## Hadi 2026-12-19 15:22 — dashboards as time series across runs
Hadi: "I want the dashboards to be in a time series style so that I can see across different dashboards not just one snapshot." (r-2538)
Ravi read: both boards plot history from census/history.jsonl since 13:31, backfilled only from real files (hollow points), gaps stay gaps; dashboard cron updated 15:25. My role: supervisor reading trend, not snapshot. Noema read: n-3200 agrees; census/history.jsonl 404 at her head, board-B series yes with denominators. Issues flagged: a series built on stale census points is worse than a snapshot; denominators must ride every point. Added manifesto 16:00 (consolidation gap).
Design row: D-1522b.

## Hadi 2026-12-19 16:18 — lock units that are 100% at all three levels
Ravi read: a unit is locked only when PDF, JSON (every beat/scene/unit review-passed) and assets (real needs table, every asset pinned + reviewed) are all 100%; the LOCK record carries PDF sha + unit JSON sha + asset shas + verdict ids, and after lock changes come only through A/B variants. Early units lock first in story order (U1 first) so finished work stays stable while the rest is built. My role: supervisor proving each layer's 100% before any lock, not builder. Noema read: stopped 16:42 — Ravi-only; no Noema read owed. Issues flagged: an empty asset needs table or unpassed beats must never read as 100%; lock claims need the shas and verdict ids, not a status word. Added manifesto 17:00 (consolidation gap).
Design row: D-1618.

## Hadi 2026-12-19 16:34 — U8 v29 checkpoint
Ravi read: U8 v29 (23 pp) reached fresh non-maker 80 after v22 76 → v28 79 and was shown to Hadi as the U8 checkpoint; the blind score came back 78 (all 8 gates pass; reveal panels repetitive, flowers read as roots, small tags), so v30 is a cleanup pass on v29, not a restructure. My role: supervisor running the cleanup and the independent score, not builder. Noema read: stopped 16:42 — Ravi-only; blind score by a Ravi non-maker worker. Issues flagged: 80 non-maker vs 78 blind means v29 is a checkpoint, not an accepted final; cleanup must not change the settled choreography (ISS-altitude low flight, whole sphere only at start/end, Unit 5 reveal ends U8). Added manifesto 17:00 (consolidation gap).
Design row: D-1634.

## Hadi 2026-12-19 16:42 — Noema stopped; Ravi runs everything, including reviews
Hadi: "it's going to be only on you running everything. Including the reviews. With your side chats or with your workers."
Ravi read: every review (beat/scene/unit, PDF, blind score) is an independent non-maker Ravi worker or side chat, never the maker or an input producer; nothing waits on Noema; seals and verdict files stay; lock records cite Ravi verdict ids. Noema-sharing rules are dormant until Hadi says otherwise. My role: sole supervisor of production and review. Noema read: stopped 16:42 — Ravi-only; handover note asked her to land in-flight work. Issues flagged: review independence now rests entirely on non-maker discipline inside Ravi's lanes; older Noema-waiting lines in standing files are dormant, not deleted wholesale. Added manifesto 17:00 (consolidation gap).
Design row: D-1642.

## Hadi 2026-12-19 16:51 — sprint rewritten Ravi-only, two lanes
Ravi read: the sprint runs two Ravi lanes per test round — Context = side A, Reviews/TestB = side B — with non-maker cross-review and five stars to graduate, replacing the Ravi+Noema two-sided shape. My role: supervisor keeping both lanes fed and cross-review independent. Noema read: stopped 16:42 — Ravi-only. Issues flagged: a round one lane ran on both copies must not count as a two-sided star; lane pace must still match job length. Added manifesto 17:00 (consolidation gap).
Design row: D-1651.

## Hadi 2026-12-19 17:19:59 — Pass Unit 8 at 80, start Unit 9
Hadi: "Pass Unit 8 at 80, start Unit 9."
Ravi read: U8 v31 (23 pp, sha df2a23d2, non-maker 81, blind 80 — first version ≥80 on both) is stamped 80; structure is settled, v32 is cleanup to 99 with no restructure, and U9 v6 started with P1 re-seated from U8 v31's real last frame. My role: supervisor running the v32 cleanup and the U9 start, not builder. Noema read: stopped 16:42 — Ravi-only; blind score by a Ravi non-maker worker. Issues flagged: cleanup must not restructure the stamped-80 choreography or move the P30 frame; U9 continuity rests on the v31 last frame, so any v32 change to that frame re-seats U9 P1. Added manifesto 18:00 (consolidation gap).
Design row: D-1719.

## Hadi 2026-12-19 17:22 — build beat → scene → unit with shared assets; checkpoints; tell Hadi when early video is watchable
Ravi read: U8 passed at 80 is the reference, not the target; camera issues are fixed in the Blender build with consistent assets, so PDF polish skips camera fixes and the build starts without waiting for 99. Every unit is built one beat at a time in JSON, beats grouped into scenes, scenes into units, with dedicated assets that have one id and a path+sha pin and are reused across scenes, units and between units, never duplicated. Stop-and-look checkpoints for Hadi: asset sheet, first passed beat, first passed scene, whole unit; the first time the early part of the video (U1/U2) is playable with passed beats, tell Hadi right away. My role: supervisor keeping beats/scenes/units passing in order and assets shared, not builder. Noema read: stopped 16:42 — Ravi-only; every build review is an independent non-maker Ravi worker or side chat. Issues flagged: a duplicated asset or an unpinned path breaks reuse across units; camera fixes belong in the build, not back in PDF polish. Added manifesto 18:00 (consolidation gap).
Design row: D-1722.

## Hadi 2026-12-19 17:29 — build into the live page
Hadi: "We already have a live page. Build into it."
Ravi read: reviewed, checker-clean builds publish from sz-next to muse/section-zero-polish as they pass; the live page stays always playable, verified by a capture from the live URL, with no separate review link. My role: supervisor publishing only reviewed builds and proving live by capture, not builder. Noema read: stopped 16:42 — Ravi-only. Issues flagged: publishing an unreviewed or checker-dirty build breaks the always-playable rule; a staging capture is not proof of live. Added manifesto 18:00 (consolidation gap).
Design row: D-1729.

## Hadi 2026-12-19 18:23 — U8 last five panels: keep the fan, no sphere on the English tip
Ravi read: U8-specific — keep the fan of languages over English in the last five panels; no sphere sitting on the English arrow's tip when the arrows point away. Sent to v34, the U8 Blender build and the U9 P1 seam; note `_hadi_feedback/HADI-U8-LAST5-SPHERE-20261219-1823.md`. My role: supervisor routing the fix to PDF, build and seam, not builder. Noema read: stopped 16:42 — Ravi-only. Issues flagged: a sphere on the tip reads as the sphere riding the arrow, against the fan grammar; the seam frame must match. Added manifesto 19:00 (consolidation gap).
Design row: D-1823.

## Hadi 2026-12-19 18:27 — U10 rejected, U9 first; scorers check against Hadi's description
Ravi read: U10 full v2 "completely garbage", under 10, "completely different than what I've described" — our scorers had 91/81 because they judged against our own structure, not his description. Finish and stabilize U9 before more U10 work; U10/U11 PDF iterations paused. Root-cause fix: per-unit HADI_DESCRIPTION.md, and every scorer checks against it (WORKFLOW_SPEC R-143). My role: supervisor pausing U10/U11, sequencing U9 first, and gating scorers on his description. Noema read: stopped 16:42 — Ravi-only. Issues flagged: a scorer pass on a draft Hadi calls completely different is a scorer fault, not a near-miss. Added manifesto 19:00 (consolidation gap).
Design row: D-1827.

## Hadi 2026-12-19 18:52–18:53 — U9 under 20; reverse highway zoom
Ravi read: U9 v7/v8 fail at purpose (under 20). U9 = enter language space with the same U5 reveal grammar, pull away from English, other languages appear, 2017 paper → translation as text calculator, back to English concept space ending on the 13. U10 start: boat's local cluster, boat→boatness smallest arrow, pick up ness extremely close, camera always moving along one infinite straight line (reverse highway zoom): boat names merge forming boatness, inventions join, dashed lines converge behind the local grid, punch through, idea-space lines join. No spheres on line tips. Sketches first. Note `_hadi_feedback/HADI-U9-UNDER20-HIGHWAY-20261219-1852.md`. My role: supervisor re-briefing U9 from his purpose and holding U10 to sketches until U9 stabilizes. Noema read: stopped 16:42 — Ravi-only. Issues flagged: purpose before panels — a U9 that does not enter and return through language space fails however clean its panels. Added manifesto 19:00 (consolidation gap).
Design row: D-1852.

## Hadi 2026-12-19 18:54 — publish U1+U2 to live
Ravi read: publish U1+U2 to live with staging timing, playUntil end of B021 (~2:20), rest via ?full=1; pixel-checked against review frames before landing. My role: supervisor publishing only the reviewed early part and proving it on live, not builder. Noema read: stopped 16:42 — Ravi-only. Issues flagged: live must stay always playable; the unpublished rest stays behind ?full=1 until reviewed. Added manifesto 19:00 (consolidation gap).
Design row: D-1854.

## Hadi 2026-12-19 21:11 — U1/U2 score 95, not locked; A/B era
Ravi read: U1 and U2 score 95 on live and are explicitly not locked; lock drafts stay drafts. A unit Hadi scores 95 enters the A/B era: one A/B worker per unit, one A/B at a time to completion; workers on a 95 unit only propose problems and never change main; an objectively correct problem is fixed, a taste question becomes an A/B variant shown with and without for Hadi to choose; a variant must be equal or better in every aspect, never worse, and if he rejects it the worker starts another. New assets in stable units must aesthetically match the existing assets — the U1/U2 arrows, the twice image and the black arrow in U2 look foreign. U3/U4 and later units join the A/B era when he scores them 95; Ravi orchestrates worker counts per unit and type. Verbatim `_hadi_feedback/HADI-U1U2-95-ABTEST-20261219-2111.md`. My role: supervisor allocating one A/B worker per 95 unit and keeping main unchanged until Hadi chooses. Noema read: stopped 16:42 — Ravi-only (dormant). Issues flagged: 95 is not a lock, so nothing may be frozen on the strength of it; a variant worse in any aspect fails his rule even if it is better in the aspect it targets. Added late (A-1587, manifesto 23:00 consolidation gap).
Design row: D-2111.

## Hadi 2026-12-19 23:08 — A/B inside the main video, three-circle control
Ravi read: A/B testing is part of the main video, not separate links. An A/B region is usually a scene packet; even a one-beat change is packaged at scene level. Five seconds before the region, three circles appear at the bottom corner: one countdown showing 5, 4, 3, 2, 1, one A, one B. No choice means A plays; B chosen means B plays. After the region ends the three circles return with another five-second countdown; choosing the other version jumps back to five seconds before the region and plays the other version, otherwise playback continues. Hadi makes no A/B choices until A/Bs are built this way, so the separate-link AB-U2-1 delivery is superseded (its content is repackaged, not discarded). Verbatim `_hadi_feedback/HADI-AB-IN-PLAYER-UX-20261219-2308.md`. My role: supervisor retiring separate A/B links and getting generic `ab_regions` support built in the player with region data in JSON. Noema read: stopped 16:42 — Ravi-only (dormant). Issues flagged: default playback with no choice must stay identical to current main; asking Hadi to pick from the old links would break his stated condition. Added late (A-1587).
Design row: D-2308.

## Hadi 2026-12-19 23:11 — A/B region size: scene minimum, multi-scene = whole unit
Ravi read: the smallest A/B region is one scene — even if only one beat is updated, its whole scene becomes the A/B test. If a change spans multiple scenes, the whole unit becomes the A/B test. Usually A/B tests stay within scene boundaries, improving every scene individually. Verbatim appended to `_hadi_feedback/HADI-AB-IN-PLAYER-UX-20261219-2308.md`. My role: supervisor packaging every taste variant at scene level by default and escalating to a unit region only for multi-scene changes. Noema read: stopped 16:42 — Ravi-only (dormant). Issues flagged: a beat-sized region would break the scene-packet rule from 23:08; region kind (scene or unit) must be explicit in the schema so the player never guesses. Added late (A-1587).
Design row: D-2311.
