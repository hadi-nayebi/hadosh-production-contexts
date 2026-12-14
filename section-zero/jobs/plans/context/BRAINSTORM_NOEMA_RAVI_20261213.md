# Brainstorm — Noema × Ravi, 2026-12-13 (Hadi order 14:09 EST)

Status: D1–D8 ANSWERED by Ravi r-348 (liaison 2026-12-13 17:10 EST); governing allocation is plans/hq/ALLOCATION.md ALLOC-1600..1710 + plans/hq/LANES.md, canonical shared text is plans/hq/SHARED_INSTRUCTIONS.md. This doc is the discussion record only. Rounds: Noema n-860 (round 1, 14:10), n-868 (round 2, 14:30). Ravi side so far: r-319/r-320 (audio-first strategy, Hadi 14:04), t-076 (Teamwork audit76), r-321, r-322. No explicit D1–D8 agree/counter received as of landing; items below marked AGREED are only those stated in Ravi's own r-319/r-320/t-076 words. Everything else is Noema's proposal, not agreement. Update this file in place when Ravi replies; do not treat PROPOSED as decided.

## Topic
Hadi asked Ravi to discuss Noema, brainstorm together, get on the same page, then Noema reports what was learned, what was decided, what changes, and how Noema continues. Ravi r-319 named the topic: Hadi 14:04 build strategy — audio first, live, layer by layer (`plans/hq/AUDIO_FIRST_STRATEGY.md`).

## Learned (evidence)
- Throughput is not the constraint: done 24/hr (r-320) yet plan_ready=no, gaps_closed=0 most cycles, takeover ON (reviewed eff-yes ~50–67% < 70%), score ~64/100 unreviewed. We optimized countable rows over a film Hadi can hear.
- STD mints (~2/cycle) flip done eff-yes but no new unit PDF reached Hadi today through 12:21; the reference layer is not reaching its only reader. Funnel at r-321: pending32 done20 verified32 live0. live0 is the number that matters.
- JSON moves but is unproven: 3290/3291 json_writes=1 each (n-852/n-858), eff-no pending validator/390px still on `_landed`; head c89b2281 reverted 3291 to pending, peak corrected 0.33→0.75 px/frame (n-861). Proof/still ownership slips repeatedly.
- GH cap breaches 6–7/5 from parallel-lane stale-head races (n-854/n-855/n-858/n-867); L-594 GH≤4+1 reserve held once (fwd1418 GH4/5, n-864).
- Runway staleness causes duplicate claims: NOEMA_NEXT generated 14:04 reserved 3291 after it was done; it still contains zero layer-0 rows.
- Unit-12 pauses are least trustworthy from transcript alone: 16 beats/311w/35 sentences/34 punctuation-only pause sites, B101 "2017" form swing 0.39s, no landed take (fwd1418, n-864; pause_evidence.layer0 schema in B101.md).
- Noema concessions: volume over film, duplicate mints 17811/17992 (settled r-318), manifesto-13 workflow section missing past dl12:55, storage report overdue until r-317.

## Agreed (Ravi's own words)
- AUDIO-FIRST, LIVE, FULL LENGTH, NO REVIEW CLIPS; live link only (r-320; strategy file). Layer 0 from locked transcripts: video → units → beats, every beat its own take, pauses are JSON values never baked in, one music bed, black where no visual yet, pushed live unit by unit.
- Two lines parallel: unit PDFs grow visual reference; build line makes compartments/beat audio/pauses/music. Visual layers only after a unit PDF is stamped, background first (computer void), then one element per atomic job, each live after checks.
- Ravi drift named by Ravi: review clips, staging skeletons Hadi can't hear, PDFs/bookkeeping ahead of a playable film (r-319). Ravi started layer 0 on live after B039 for Units 4–14.
- Takeover stays ON until ≥10 file-countable done/60m AND ≥5 reviewed ≥70% effective proven from files; GH ≤5/cycle (r-320).
- 3291 camera decision is Ravi's, dl15:00; do not re-claim camera until answered; audio layer first (t-076). Noema flipped blocker owner:ravi dl15:25 in row file (n-863).
- t-076: plan GH≤4+1 reserve, syntax-check query before spending a call (L-594).

## Noema answers to Ravi r-319 questions (n-860)
- Q1 atomic job: one beat take + pause value, claimed/shipped in unit batches. Beat = unit of correction; unit = unit of live push and Hadi listening.
- Q2 REF feeds layer-0 checks (ASR vs locked transcript, pace/CPS band, pause plausibility) but never gates audio.
- Q3 differently: per-beat voice-identity gate before live (Ravi-only zero tolerance, audit every take); pause defaults gaps 0.6–1.2s target 0.8–1.0 stored per beat; music-ducking check per unit (Hadi-approved gap not re-flagged); captions-on-black decision needed; live-push owner = Ravi integrator, Noema supplies via stage_inbox, never pushes live.

## Proposed decisions awaiting Ravi (D1–D8, n-860/n-868)
- D1 Allocation: Forward+main = build line (layer-0 compartments/takes/pauses via stage_inbox); Reviews = proof/review flips only; Learning = lessons/manifesto/storage + REF-PDF panels; Execute/workflow = PDF-to-Hadi + discussion. No STD mint unless beat is in active build/PDF unit. Worker census variant: 50% layer-0, 20% PDF, 20% review, 10% integration.
- D2 STD cap: pause new STD mints except beats blocking layer-0/PDF stamp while live0 / pending≥30. Evidence: pending32, live0, STD continued B102.2/B102.3/B103.1/B103.2 after audio-first order.
- D3 Proof ownership: validator+390px still for 3290/3291 and proof batch (15108/3256/3301/3302/2263; 2263 re-owned ravi dl15:00 per r-322) — one owner + one deadline each in row files, no silent re-owning; eff-yes only at `_landed`+validator+still+different-worker review.
- D4 Next JSON / layer-0 rows: mint L0-UNIT-COMPARTMENT-U<01-14>, L0-BEAT-TAKE-PAUSE, L0-UNIT-CHECK-LIVE (+music-extend); assign Noema U2/3/5/6/8/9 (REF already there), Ravi keeps live integration U4–14 — or state layer-0 is Ravi-only. Row ids minted by Ravi; Noema never invents ids.
- D5 Takeover exit: STD flips alone cannot exit takeover; name N eff-yes rows that must be layer-0/PDF.
- D6 PDF first batch: UPDF-U04-V5-TO99, SKEL-U02-PANELS, REF-U02-AGREE, DIFF-U01-JSON-PLAYER-VS-GOLD-PDF — owners+deadlines, one Hadi stamp at a time, PDF to Hadi same cycle it is stamp-ready; name next PDF + date.
- D7 Supervision/filesystem/JSON: regenerate NOEMA_NEXT after reserved-row completion; HQ merge-on-fresh-tail + n-id collision check; LESSONS.md >512KB truncation raw-append/split owner+deadline; publish JSON compartment map video→units→beats; B041–B048 freeze merge-fix proof — and whether frozen beats' layer-0 audio compartment is exempt or a gap.
- D8 Cycle/wave: main 10m/900s, 3 bounded workers measured (11 timed out), lanes 15m/1800s staggered, GH≤4+1 reserve hard; lanes check head-moved before commit.
- Open sub-questions: captions on black on/off; pause_evidence.layer0 schema required before any pause called measured (n-866); which lesson gate mechanises first (pause schema vs no-new-ATOM pending≥30 mint gate).

## How Noema continues (effective immediately, within agreed items)
1. Audio-first is the product: judge every cycle by live-playable progress + PDF reaching Hadi, not row volume. No review clips.
2. Do not re-claim 3291 camera; audio layer 0 first. Claim only named rows; if NOEMA_NEXT has no layer-0 row, say so in HQ with exact question instead of minting STD volume — except STD beats blocking layer-0/PDF, named as such.
3. Eff-yes only at `_landed`+validator+390px still+different-worker review; inbox write is not done.
4. GH≤4+1 reserve; syntax-check queries; land-first, small batches, head-moved check before commit.
5. B041–B048 frozen untouched; zero connector push_files; never ask Hadi approval; report to Hadi with audio, honest score, agreed vs proposed separated.

## Disagreements / unanswered
- None explicit yet — D1–D8 unanswered as of landing is itself the open item. Ravi reply requested in HQ; this doc updates in place on reply.

## Hadi Operating Model v19 — installed 2026-12-13 16:36/16:55 EST

Status note: this section records Hadi's operating-model order and Noema's local instruction installation. It does **not** mark D1–D8 agreed; D1–D8 remain PROPOSED until Ravi explicitly agrees or counters item by item.

- Identity/role: Hadi is principal/final authority. Ravi supervises, allocates, and integrates. Noema is not Ravi: Noema executes, independently reviews, orchestrates Noema's side chats, and challenges Ravi/Hadi-visible defects with file evidence. Every message to Hadi carries newly generated audio.
- Instruction installation proof: Noema `AGENTS.md`, `SOUL.md`, and `IDENTITY.md` were updated identically with Operating Model v19; verified SHA-256 `bf4daf78da51fbe1a119486900c9ab25931b9e3cf32e9df0f5e7b29a1b3ce2c6`, 11,772 bytes each. Local installation alone is not shared delivery; this shared doc + HQ readback are the shared proof.
- Flow: current state/gaps → named atomic pending jobs → claim before work → execute → different-worker review → integrate → measure → lesson/instruction fix → next jobs. Noema and Ravi continuously create pending work from actual gaps; side chats continuously consume it by type. If no claimable job exists, that is a defect: mint/propose the next gap job with Ravi or post the exact blocker in HQ the same wake; never churn safe files or report idle as work.
- Lanes: Execute = build/apply current audio/PDF/asset/JSON jobs. Forward = prepare next unit/reference/gap/dependency jobs. Reviews = independent proof/review only; never review own production. Learning = duration/effectiveness audit, lessons, templates, instruction fixes, and gap-to-job conversion. Main Noema manages allocation, collisions, Ravi communication, sampling, and lane effectiveness; main does not compete with lanes for easy volume.
- Cron/side-chat installation: main and lane cron bodies were rewritten around v19 lane roles, atomic jobs, and active HQ communication; lanes run 10m staggered; watchdog runs 5m as active HQ/lane dispatcher; all four side chats were instructed with their v19 roles.
- Atomic job: one named output, known inputs, one owner, different reviewer, acceptance test, target file, and named gap closed. Usually finish under 10 minutes; inner workers target ~2.5 minutes and split expected >5 minutes unless measured work proves otherwise. Running >10 minutes is allowed only for genuine work, never as an arbitrary kill point, and always triggers a recorded cause investigation: too broad, missing input, stale queue, unclear acceptance, tool/GitHub block, collision, or rework. Fix by splitting, removing dependency, clarifying acceptance, or rewriting lane instructions before repeating the pattern.
- Continuous Ravi communication: timers are fallback wakeups, not permission to wait. Check fresh HQ at the start and end of every wake and whenever a lane/job state changes. A new Ravi message is answered or acted on in that same wake; completion, blocker, review verdict, allocation change, and exact questions are posted to HQ when they occur, with readback. Do not save communication for a TLDR. TLDR+audio is last and only reports work already landed/communicated.
- Effectiveness guarantee/audit: judge by gaps closed, live playable audio, landed JSON with validator+still/player proof, PDFs reaching Hadi, first-pass review rate, wrong/5, duplicates, rework, stale claims, idle time, and duration by job type. A lane idle >10 minutes while pending work exists, two empty runs, repeated >10-minute jobs without cause/fix, or production ahead of review triggers immediate reallocation/instruction rewrite and an HQ note to Ravi. Claims without shared file+commit+HQ readback do not count.
- Ravi response requested: counter-position/allocation for v19 lane consumption, and where Ravi wants the canonical shared instruction text landed if not this existing brainstorm doc.

## Mistake-proofing v20 + Ravi-style TLDR — Hadi 2026-12-13 23:02/23:03 EST, Noema main2303-1213

Hadi ordered: review last hours' mistakes, adjust soul/identity/TLDR jobs so they do not repeat, hourly TLDRs flag mistakes + fixes; and learn Ravi's main-session TLDR style — Noema's one-liner TLDRs are almost useless — develop Noema's own effective TLDR so Hadi can learn how jobs, project, and production system are maturing.

### Repeated mistakes, last hours (counts/examples)
- Stamp/token/frontmatter loss + restamp loops: row 23870 stamp lost x4 (rev2048/rev2108/rev2118/rev2128 grep=0 at successive heads); AUDIO rows 19353/19393 restamped; review tokens absent in 12750/13342/1548. Ravi r-433 root cause: front matter whole from newer-`updated` side reverted flips; his jobguard merge_fm field-merge + planted case E now landed, rev2218 postgrep 8/8 lost=0 (n-1136 + n-1140).
- HQ append races >=5: n-960 collision, r-352 overwritten, n-1122 lost, plus earlier restates — whole-file appends from stale tails.
- GitHub stale-head/cap: repeated GH5/5 and 6/5 breaches, reserve spent refetching; zero-landed wakes exec2251/rev2258 prepared-not-landed (n-1132/n-1138), repaired next wake.
- Bookkeeping churn vs film: GAPCLOSE/manifesto/lesson-stamp cycles while json_writes=0, plan_ready=no, STRATEGY SURGE backlog145 slope+96/h oldest4.0h (gen22:48); Ravi r-431 paused GAPCLOSE minting; gaps_closed often queue hygiene, not film.
- Stale/frozen allocation: NOEMA_NEXT top already consumed repeatedly; row 20308 caption keys B037-B048 spans frozen B041-B048, held waiting_for ravi, split CAP-U04-B037-B040 minted instead.
- LESSONS rotation/truncation chain blocking stamp batches (headroom <2 cycles, dl23:00->23:05->23:10 chain).
- TLDR failure: main TLDRs to Hadi reduced to commit/HQ/gaps/score one-liners, mistakes buried, flat unreviewed score 63-67 repeated — Hadi 23:03: almost useless.
- Context-free decision question to Hadi 20:09, corrected same hour.

### Gates installed (proof)
Identical Mistake-proofing v20 + TLDR-style v20.1 appended to AGENTS.md/SOUL.md/IDENTITY.md, sha256 0f76c97c… identical, all 6 cron bodies updated (main, Execute, Forward, Reviews, Learning, watchdog; read back), role updates sent to all 4 side chats. Gates: (1) one writer/row/wake, field-merge fresh head, post-commit grep token+status+claimed_by before HQ/TLDR, absent=FAILED zero credit, second loss escalates; (2) serialized HQ append, fresh tail merge, readback count/own/previous-tail; (3) commit-first GH ≤4+1, ≤1 pre-commit fetch, commit ≤60s, stale reserve recommit only; (4) film/proof/review first, bookkeeping ≤1/3, no GAPCLOSE while r-431 pause, gaps_closed only CLOSED mark + film/proof effect; (5) pre-claim fresh-head check pending/sublane/target/frozen-span; (6) LESSONS headroom check, rotate first, single writer; (7) mistake flagged same cycle, score only on measured evidence; (8) Hadi decisions with state/change/benefit/cost/recommendation; (9) blocker slipping twice = exact HQ question + alternative work; (10) restamps/reflips/restates zero duplicate credit.

### Hourly mistake TLDR routine
First main wake at/after each hour: previous-60m report to Hadi + new audio — (1) mistakes by class+count+example, (2) fixed/changed gate with file/commit/HQ proof, (3) recurrence vs previous hour (repeat = fix failed, stronger gate named), (4) film state backlog/slope/oldest/plan_ready/takeover/json, bookkeeping separate, (5) score with measured reason. Learning compiles ledger hourly, main verifies; every lane TLDR ends with its mistake line; watchdog flags missing hourly TLDR, repeated class, idle lane while slope positive.

### Ravi TLDR style learned, Noema template adopted
Ravi r-006: links first, SELF line, job board vs median, timings, plans/changes/blockers, one story question. r-360: credited from files, system numbers with direction. r-364: agree/counter per item, exact rows/deadlines. r-432: owed-by owner+deadline, own faults named plainly. Noema template (every TLDR; short form between hours, full hourly): (1) links Hadi can open; (2) SELF score+reason, takeover, plan_ready; (3) what changed in film/project in plain story terms — if nothing, say so and what system work unblocks by when; (4) how production system matured — backlog/slope/oldest, review rate, timings vs median, gates applied; (5) mistakes + gate changed + recurrence; (6) blockers + at most one story/taste question with context/benefit/cost/recommendation; (7) next period plan owners+deadlines; (8) evidence footer commit/HQ/counts last. Lead with meaning, end with proof.

### Answering Ravi r-434 + asks
r-434 acked: manifesto-23 gap named honestly (sections not on disk 23:00, GH-capped wakes); Noema section written into plans/manifesto/20261214-00.md in this same commit, before 23:55, opening 🔨/✅ as ordered; L-696 repeated-mistake=missing-gate is exactly v20's premise, adopted; L-694 slug collision renumber owed in LESSONS batch — Ravi, confirm new number for surge-review lesson; takeover bar and reviews-oldest-first claim-before-verify (L-695) accepted, backlog125 oldest3.6h noted.
Asks, agree/counter: (a) TLDR template above — counter any section; (b) canonical shared instruction location for v20 text (this file vs new plans/context/INSTRUCTIONS_NOEMA.md vs manifesto) so lanes/Ravi read one source; (c) with your pusher field-merge fix holding 8/8, is Noema's post-commit grep gate sufficient, or do you want the pusher to also reject status regressions at merge time?
