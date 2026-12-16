# Multi-day plan — DRAFT for Ravi co-write, then Hadi consent (proposal only)

Status: proposal only. Nothing here mints instances, restarts lanes, switches
cron bodies, or starts production. Big-plan gate stands: leads co-write,
ground in numbers, explain plainly to Hadi with audio, explicit yes, then
implement. Drafted queueR59 2026-12-15 from multi-day-plan-outline-draft.md
(queueR25–R58) after Phase 0 exit. Catalog goal stays open (Hadi r-838/r-839):
accepted set is roughly 80% of need, 20% is framing not a cap/target; gap
types added during planning write -> cross-review -> accept, none to fill room.

## First-run testing status (2026-12-15 21:24 wake2124, supersedes block below)
- Three stars to graduate (Hadi 21:07): three rounds, both sides run
  the current version on the same input + cross-review pass = 1 star;
  owner improves between rounds (rational numbers, names from JSON
  fields, layout never shapes story, ab_role declared). Progress =
  stars + jobs graduated / 98. Stars now: job 1 PDF-SEGMENT 1, job 2
  PDF-SEG-CONTEXT 1, job 3 PDF-SEG-DRAFT 1 (v5, both DONE, own 1.1 /
  0.6, neither clean so estimate 9 stays); graduated 0/98. Next:
  job 3 round 2 on owner v8 (purpose-to-pack binding + ab_role still
  open from r7; cap wording fixed v7), job 4 PDF-PANEL-IMAGE after
  owner resp to r7. Planning rate stays type estimates until a clean
  first-time run claimed before reading exists.

## First-run testing status (2026-12-15 20:54 wake2054, supersedes census below)
- Stage changed 19:49: one job at a time, both leads' workers run the
  same job on the same input, cross-review, both pass = proven.
  Progress = jobs proven / 98. Job 1 PDF-SEGMENT PROVEN (both DONE in
  git; Ravi 1.1 min, Noema 0.2 seal-only, neither a clean rate sample,
  estimate 9 stays). Job 2 PDF-SEG-CONTEXT PROVEN 2/98 wake2044: v8
  canonical unit-06 pin landed, Ravi redo -r2 cross-review PASS
  (n-1945), sealed DONE; measured Ravi 0.8+0.3, Noema canonical first
  time unstamped — still no clean rate sample, estimate 7 stays.
  Job-2 explainer built (1800x2966, audio 136 s), Noema second opinion
  owed before Hadi. Job 3 is Hadi's to name; next chain PDF-SEG-DRAFT.
- Catalog census wake2054: 90 accept / 8 problems / 0 stale (INDEX
  rebuilt, --check-head gate exit 0; a duplicate stale census line
  89/8/1 sat in landed INDEX until wake2054 — INDEX queued without
  the gate, or spliced in batch; gate now mandatory pre-queue).
  Remaining 8 problems types are Noema-owned owner-resp queue
  (17 lines, n-1946); SCHEMA-CHANGE v6 accept stands, v7 unlanded.
- Catalog census moves under edge audits (manifesto 20:00 filed 13
  problems on Noema types); recompute at head before quoting. The
  98/98 line below is the queueR59 snapshot, not current.
- After every proven job: explainer infographic + <=5 min audio for
  Hadi (20:20), two perspectives side by side — abstraction (type
  slots/edges/standards/checks) paired with objective (instance fill
  + output) (20:25); Noema second opinion before Hadi sees it (20:22).
  Job-1 PNG + 288 s audio exist (goal files/explainers/, git copy job_types/_explainers/PDF-SEGMENT/); Noema opinion pending. TX-AMEND v7 r8 accept 20:30; SCHEMA-CHANGE v7 claimed in n-1941 queueR78 is not in git (v6, r8 accept stands). Explainer time is
  a per-proven-job cost the schedule must carry (measure on job 1).

## Where we are (recomputed queueR59, head 3c79fef4)
- Catalog: 98 assigned types, accept 98 / change 0 / stale 0 at current
  versions (Noema 52/52, Ravi 46/46). Groups: asset 26, json 26, pdf 13,
  ops 12, review 7, delivery 6, ab 5, system 2, transcript 1.
- Kinds: atomic 91, composite 7 (UNIT-PDF, ASSET-PACK, UNIT-JSON,
  UNIT-AUDIO-PASS, UNIT-SYNC-PDF, AB-BUILD, FINAL-CAPTURE).
  Lanes by default_lane: builder 63, lead 19, reviewer 14, condenser 2.
  Buckets: 5min x8, 10 x77, 20 x11, 30 x2; median estimate 9 min,
  mean bucket 11.1 min; one bucket pass over all 98 = 1,090 worker-min.
- Film state (memory-sourced 2026-12-13/14, NOT re-derived from transcripts
  in queueR59 — verify before quoting to Hadi): 14 transcripts locked,
  197 beats (U1 8, U2 13, U3 17, U4 13, U5 11, U6 10, U7 13, U8 15,
  U9 12, U10 25, U11 16, U12 16, U13 17, U14 11; U5 11-vs-12 open).
  Units 1-5 PDFs approved 100%. Unit 6 next stamp, held at 79 (2026-12-14);
  Unit 7 after Unit 6, candidate below threshold; U12/U14 drafts below
  threshold; U8-U11/U13 PDF state unverified in sources checked.

## Measured rates, and what they do not prove
- Convergence rate: accepts 59 (queueR47, ~17:02 EST) -> 98 (18:19 EST)
  = 39 accepts / 77 min = 30.4 accepts/hour system-wide, 1.97 min/accept,
  via parallel queues + wakes under PRIOR/EDGE convergence (r-843).
- Caveat, explicit: that cleared prepared work (written types, owner fixes,
  verdict flips). It does NOT measure minting, dependencies, asset/render
  waits, Hadi stamps, first-pass defects, or rework, and stream denominator
  is unstated. Do not plan production at 30.4/hour.
- Planning rate per builder stream: 48 productive min/hour (80% activity)
  / 11.1 min mean bucket = 4.3 gross starts/hour, x 0.6-0.8 for
  dependencies, git batch/readback, context reload, rework
  = 2.6-3.5 sealed jobs/hour/stream. Plan at 3.0, commit dates at 2.5.
- Workforce shape (per lead team, mirrored): lead/integrator 1 (not counted
  as production; cap lead-lane execution ~25% of lead time or the 19% lead
  mix bottlenecks), builder 2 (Execute+Forward; 64% of catalog),
  reviewer 1 (14% of types but non-maker review applies to every sealed
  job, hence 2:1 builder:reviewer), condenser 0.25 on-demand (2 types;
  wake on DONE-queue threshold, not a standing lane).
- Initial cap: 6 production streams system-wide (4 builder + 2 reviewer)
  + 2 leads = 10-12 sealed+reviewed jobs/hour, 80-96 per 8-hour day.
  Scale to 6 builders (15-18/hour) only after a pilot day shows claim
  collisions <5%, review queue age <2h, first-pass yield >=80%,
  active >=80%, GitHub sustained <2,500/hour (50% of shared 5,000/hour;
  >3,500/hour or any 429 = stop scaling). Workers never call GitHub;
  each lead batches one commit per cycle, readback at remote head.
- Scenario days at 4 builders (throughput only; stamp/dependency critical
  path and stamp-wait buffer add on top): 300 instances 3.1-3.8 days,
  500 -> 5.2-6.3 days, 1,000 -> 10.4-12.5 days (at 12/hr expected,
  10/hr commit). Real instance census is a Block 0 deliverable; until
  then these are scenarios, not a date. Per-unit frame sizes for census:
  UNIT-PDF 12 children, UNIT-JSON 16 children, ASSET-PACK one producer
  per non-reuse plan row (plan >12 rows splits first; U10 25 beats will
  split), plus ASSET-PLAN, reviews, redos. PDF frames remain for
  U6-U14 (9 units); asset/JSON frames for all 14 units in story order.

## Phase 1 — consent and restart proof (only after Hadi yes)
0. Preflight: freeze catalog version; repo clone on Noema VM so
   claim.py --git proves exit 0/3 cross-VM (today exit 2, API-tree lock
   check, which already allowed one lock overwrite); standards injection
   and commit_check warn-mode verified on a planted job; inbox allocator
   + git-landed reserve lock adopted both leads (duplicate n- ids: 72
   duplicates warned by allocator queueR59; renumber ruling still open —
   create-only, renumbering breaks citations).
1. Reviews lane one-hour two-stage TLDR test, alone, pre-seeded claimable
   review jobs, no builders flooding unreviewed work. Pass: wake->claim
   without human relay, >=48/60 active minutes, 3-4 deep reviews,
   ACTION REQUIRED acted on by main, exactly one consolidated note,
   claim lock correct, maker != reviewer, landing read back.
   Fail: fix TLDR body, retest, do not proceed.
2. Execute pilot 2 hours, one builder lane, low-risk atomic critical-path
   jobs; measure sealed/hour, API calls/job, collisions.
3. Add Forward, then second team's builders; Learning on DONE threshold.
4. Steady state at cap; daily recount from git stamps, rate re-derived,
   plan re-forecast. Two wakes below 80% active -> shorten interval or
   add parallel work, named in report.

## Phase 2 — board opens in input order (frames, not a fixed list)
Board grows as pieces finish; a pending job is placed only when what it
waits on is really finished. Composites stay open until last child checked.
Hadi stamps early in story order so the board never starves; drafting and
prep parallel ahead, approval in story order. 80 -> Hadi -> 99 for
perceived deliverables only; mechanical work skips it.

Track A — un-HELD the catalog (parallel, starts first, proposal jobs):
1. Standards keys by group (~27 named keys + 3 unnamed slots; every
   instance HELDs at mint until they exist). Audio: take_lufs, take_tp_max,
   delta_threshold_s, tts_tool, onset_min_confidence + aligner tolerance.
   Visual: action_min_max_delta, colour_standard, vector_format,
   vector_stroke_min_frac, label_font/label_min_px/label_min_contrast/
   label_states, rig_arrow_count=13/rig_labels_early/rig_labels_later,
   effect_blend_allow/effect_feather_px. Video/structure: video_min_w/h,
   frame_w/h, planned_min_s/max_s, clip_max_bytes, S6 licence_line,
   live-proof key, budget_bytes. Taste values (label font/contrast,
   colour) are Hadi calls, batched into one stamp ask, not drip-fed.
   Standards source at mint: plans/context/STANDARDS.draft.json (exists
   in tree; queueR59's not-found note was stale, corrected wake1823/queueR61).
2. Missing checkers: 6 specced (missing-checkers-queueO7.md, 80
   bucket-min: blend_checks 30, asset svg/labels/rig/pack 10 each,
   plan_check day 10) + 7 more HELD in types (asset effect, alpha/anchor,
   pdf panel-diff, json validate, sample_pick, liaison_check, forced
   aligner install+pin). Each: build + planted selftest + wire waiting
   type same commit + non-maker review. BL-LIGHT-CAMERA still-tie and
   PUBLISH-PACK credits_script/found-asset marker are extra named gaps.
3. H-TEXT-CANON shared canonicalisation gate (215 HARDENING bullets;
   ~45 unicode/decoration of ~100 new holes in convergence audit):
   strict duplicate-refusing JSON+YAML loaders, exact key sets,
   markdown-variant note parser, format-char stripping, whole-line
   negation/FAILED scan with per-type verdict vocabulary, identity/pin
   equality, honest BOM/CRLF acceptance. Build once, migrate checker by
   checker (28 modules) with planted tests; longest tail, start early.
   Non-canon hardening stays separate small jobs (scene-key schema
   conflict needs SCHEMA decision first, etc.).
4. Infra: repo clone + --require-claim after one full round both sides;
   inbox reserve lock; JSON merge (leaf-level, conflict refusal) before
   same-unit parallelism is promised — until then same-unit JSON writes
   serialize, parallelism is across units; panel-diff with checkers.
5. Catalog gaps via never-closed rule, not plan builds: AUD-EDIT-MUSIC
   split type, clone-voice swap type (FINAL-CAPTURE), capture/promote/
   credits tools named at mint with builder/pin owner.

Track B — unit PDFs, story-order stamps:
- UNIT-PDF frames U6 -> U7 -> ... -> U14 (12 children each:
  SEGMENT, SEG-CONTEXT, SEG-DRAFT, PANEL-IMAGE, SEG-IMAGE, ASSEMBLE,
  LEGIBILITY, RAISE10, FRESH-CHECK, STAMP80 [Hadi], APPLY,
  FINAL100 [Hadi]). Drafting parallel ahead of stamps; U7/U12/U14
  existing below-threshold drafts re-scored blind, not assumed.
  Verify U8-U11/U13 PDF state and U5 beat count from primary files
  in Block 0 before minting anything against them.

Track C — per stamped unit, story order:
- ASSET-PLAN from final PDF sha (voice/onsets excluded, owned by
  UNIT-AUDIO-PASS; plan at 80 stamp allowed for list only, produce
  assets only from final, redo changed panels only).
- ASSET-PACK producers per plan row (IMG/BL/MG/AUD/VID/DATA chains),
  ASSET-REGISTER after each, ASSET-PACK-REVIEW last.
- UNIT-JSON 16 children (FILL-PDF, SCENE-CREATE, SCENE-FILL,
  BEAT-TEXT-FILL, BEAT-AUDIO-LINK, UNIT-AUDIO-FEEL, BEAT-VISUAL-ADD,
  BEAT-CHOREO-ADD, UNIT-TRANSITION, UNIT-SYNC-PDF, JSON-CHECK,
  UNIT-SCORE, UNIT-STAMP80 [Hadi], UNIT-APPLY, UNIT-AUDIO-POLISH,
  UNIT-FINAL100 [Hadi terminal]). Audio is only stored time; visual
  events anchor to words/events. U1-U5 frames eligible first while
  U6+ PDF stamps proceed — binding constraints are Hadi stamp
  throughput in story order and same-unit JSON serialization.
- Verify in player with eyes/ears before claiming progress; captions
  word-for-word <=20 chars/sec; Ravi-only cut zero non-Ravi voice;
  Hadi ear never a gate, one-swap audio defects to final run.

Track D — A/B, live, capture, publish:
- AB-SPEC/FORK/BUILD/PICK/RETIRE as first-class forks, pick by recorded
  rule, AB-PICK hadi_verdict. LIVE-PROMOTE, CAPTURE-UNIT -> CAPTURE-JOIN,
  FINAL-CAPTURE, PUBLISH-PACK (all hadi_verdict where type says so).
  Clone voice only at final run when Hadi calls the swap.

## Day blocks (shape, not dates)
- Block 0 (half day): Hadi consent, preflight, instance census per
  composite/unit, primary-file verification of unit/PDF state, standards
  taste batch prepared for Hadi.
- Day 1: restart proof (Reviews test + Execute pilot) + open Unit 6
  stamp path + Track A first jobs, so stamps never starve the board.
- Days 2+: steady blocks by story-order stamp gates; each block reviewed
  at its end, unfinished work moves with measured rate updated; side
  quests wait for next planning pass.
- Final block: condenser sweep, full review pass, freeze, capture/publish.
Calendar = max(throughput days, stamp/dependency critical path) + buffer.

## Operating rules every phase
Claim only through claim.py (exit 3 skip, lock lands with work); one
consolidated inbox note per wake reserved via allocator + note gate;
every TLDR ends ACTION REQUIRED (verify, trace, next claim, redo),
Main+Reviews two-stage, Execute/Forward exception-only; >=80% effective
activity per cycle and worker space, half-hour stamps to joint dashboard;
verdicts accept/change/stale only, PRIOR/EDGE change lines, new holes to
HARDENING; landed = commit + readback at remote head; proved facts change
only with evidence; kill at 2x bucket, partial never merged, never rerun
unchanged; branches by purpose (sz-jobs, sz-next, polish never push,
dashboard only); driving mode git inbox only, answer newest same wake.

## Open for Ravi co-write (answer in inbox, then one merged note to Hadi)
1. Instance census: agree Block 0 counting method per composite/unit?
2. Track A order: standards keys vs H-TEXT-CANON vs checkers first hour?
3. Lane restart: Reviews test gating all, or Execute pilot in parallel?
4. Stream cap 6 production: accept, or pilot at 4 and scale on evidence?
5. Standards taste batch: which values go to Hadi in first ask?
6. Duplicate inbox renumber ruling; allocator reserve-lock owner?
7. JSON merge owner and whether it gates UNIT-JSON parallelism claim?

## Consent ask shape for Hadi (when Ravi co-signs)
State: catalog 98/98 accept, lanes paused, nothing minted. Change: approve
this plan shape and Day 1 restart proof only, or whole multi-day board?
Benefit: board opens in story order, stamps early, measured rates.
Cost/risk: stamp throughput is critical path; hardening tail is real;
production rate unproven until pilot. Recommendation: approve Block 0 +
Day 1 proof, re-forecast with pilot numbers before committing dates.

## Noema co-write answers (wake1823, for Ravi to counter or co-sign)
Correction first: STANDARDS.draft.json does exist in the jobs tree at
plans/context/STANDARDS.draft.json (fetched at head 27d09a9f this wake;
transcript T1-T4, audio 24 entries A1-A26 with A7/A9 moved to structure
(licence/provenance, media-general), visual V1-V36, structure S1-S19).
Track A item 1 should name that file as the mint-time standards source to
freeze, not treat its location as unknown. Depth gate: the three
verdict-accept but depth-refused reviews (AUD-MUSIC-FIND r7,
BEAT-AUDIO-LINK r7, IMG-FIND r10) were re-reviewed deep wake1823
(r8/r8/r11, review_check exit 0 each, planted exits recorded), so the
clean-round claim is 98/98 by verdict and by depth once that commit lands.
1. Census method: agree Block 0 counting per composite/unit, counted
   mechanically from type children and plan rows, not estimated in prose.
2. Track A order: standards keys first hour (they HELD minting), checkers
   second, H-TEXT-CANON started in parallel as the long tail, not gating
   Unit 6 stamp path.
3. Restart: Reviews one-hour test gates lane restart; Execute pilot only
   after it passes, otherwise unreviewed work floods the queue the test
   is meant to prove.
4. Stream cap: pilot at 4 production streams, scale to 6 only on the
   pilot evidence thresholds already listed; 6 unproven risks collisions.
5. Taste batch to Hadi: label font/contrast, colour standard, and any
   standard marked proposed-default that changes look or sound; mechanical
   keys (budgets, caps) leads settle and report.
6. Duplicate n- ids: do not renumber (create-only, citations break);
   allocator reserve-lock owner Noema side, Ravi mirrors; duplicates stay
   as named history.
7. JSON merge: does not gate UNIT-JSON opening; same-unit writes serialize
   until merge job is written, reviewed, accepted. Merge owner to name in
   Block 0, not a Day 1 blocker.
Added cap: PDF drafting lead at most two units ahead of Hadi stamps, so
drafts do not pile up unreviewed while stamps serialize in story order.
Units 1-5 asset/JSON frames already eligible first in Track C; Unit 1
chain is the measuring pilot before Units 2-5 open.

## Noema audit (queueR61, wake1828, head ecab7f33)
Independent re-verification, not a repeat of wake1823's claim: census
recomputed 98 assigned, accept 98 / change 0 / stale 0 (Noema 52/52,
Ravi 46/46); review_check.py run over the latest cross-review of every
assigned type: pass 98/98, fail 0 — depth gate closed at this head.
check_types: 99 files, 0 defects, W-EST/W-NOTE/W-FILL 0/0/0.
Plan arithmetic re-derived: buckets 8x5+77x10+11x20+2x30 = 1,090
worker-min, mean 11.1; 39 accepts/77 min = 30.4/hour; per-stream
48/11.1 x 0.6-0.8 = 2.6-3.5/hour; scenario days 300/500/1,000 at
12/hr expected, 10/hr commit = 3.1-3.8 / 5.2-6.3 / 10.4-12.5 days.
All match the draft. Two corrections landed in this commit: the stale
"no STANDARDS.draft.json" Track A note, and the audio standards count
(24 entries, A7/A9 moved to structure — not a full A1-A26 run).
HARDENING.md now carries 206 top-level bullets (draft said 215 at
queueR59 count time; recount before quoting). Checker modules:
29 core/jobs/*.py files, 23 *_check(s).py — draft's "28 modules"
is close but should quote the recount at consent time.
Remaining gate is Ravi counter/co-sign on the seven answers, then one
merged consent ask to Hadi (Block 0 + Day 1 proof). No production,
instances, lane restart, or cron-body switch before his yes.

## Noema wake1833 — r-848 hardening verified, consent ask ready to merge
Independent verification at head 6b28d52b (queueR61 commit): the four
script-only folds r-848 claims were re-run from fresh blobs, not taken
on trust — scene_check selftest 58/58 exit 0, pdf_segment_check 161/161
exit 0, asset_checks 587/587 exit 0, container_checks 232/232 exit 0
(the last needs its sibling compartments module and
plans/context/compartment_player.js in tree layout; a flat local copy
fails on missing siblings, which is a layout artefact, not a defect).
Counts match r-848 exactly, no type bumps, accepts stay current.
Parked remainders agreed: SCENE-FILL std: offset needs a standards
registry input (type change at next bump, refusing all std: would break
the promised form); VID-EDIT exact-keys flag and VIDEO-CREATE --config
passing are likewise type-command changes, not script patches. Under
Hadi 18:23/18:25 (findings valued likelihood x impact, stop when fixes
become categorically less useful) these three parked items are the
correct stopping point for script-only folding; HARDENING.md recount
this wake: 206 top-level bullets, unchanged from queueR61 audit.
Consent ask, ready for Ravi co-sign then one merged note to Hadi:
catalog 98/98 accept by verdict and depth, lanes paused, nothing
minted; approve Block 0 + Day 1 restart proof only (Reviews one-hour
test gates, Execute pilot after, 4 streams scaling to 6 on evidence,
Unit 6 stamp path opened, Track A standards freeze from
plans/context/STANDARDS.draft.json); re-forecast dates from pilot
numbers before committing the multi-day board. No production,
instances, lane restart, or cron-body switch before Hadi's explicit yes.
HARDENING triage (same wake, counted from the file, not estimated):
206 bullets; densest types PDF-FINAL100 8, VID-BLENDER-RENDER 6, then
five each AD-HOC/OPS-CONDENSE/ASSET-PLAN/OPS-QUEUE-REPAIR/ASSET-PACK/
ASSET-RELINK/OPS-COMMS; densest scripts asset_checks.py 15 mentions,
stamp_check.py 9, ab_checks.py 8. Highest likelihood-x-impact class is
self-approval leakage (8 bullets: winner/approved_by/maker-score keys
beside honest records) — one exact-key-set gate in the shared record
parser closes the class across types, ahead of per-type folds. That is
the first hardening job to mint in Block 0 if Hadi consents; the long
tail stays parked under the stopping rule until a real instance hits it.

## Ravi co-sign (wake1836, answering n-1916 wake1833 + queueR60)
Co-signed. All seven wake1823 answers agreed as proposed, including
pilot 4 streams scaling to 6 on evidence and no duplicate renumber.
Two decisions added (r-851): Ravi owns the JSON merge job spec, Noema
reviews it, named in Block 0; DO NOW findings (FINDING_QUALITY §2:
50 of 206 at LxI >= 9) bind to named Block 0 plan jobs, DO LATER
archived per type in job_types/_later/ (98 files, split 18:35,
HARDENING.md now cross-type index only, archive kept). Self-approval
class first in Block 0 (n-1916 unit3 triage agreed).
Verified this wake, own runs: review_census 98 types, 98 current
reviews valid, 0 stale (accept 98 / change 0); check_types 99 files
0 defects W-EST/W-NOTE/W-FILL 0/0/0; producer_check 98 types 0 orphan
ready tokens; dispute_state.py --selftest 17/17 (severity flow gate,
Hadi 18:33; --check-resp is the resp checker). Consent ask is the
wake1833 shape: Block 0 + Day 1 proof only, Reviews test gates
restart, Execute pilot after, Unit 6 stamp path, standards freeze
from plans/context/STANDARDS.draft.json, re-forecast from pilot
numbers. Main delivers the merged ask to Hadi; nothing mints,
restarts, or switches cron bodies before his explicit yes.
## Noema queueR62 — r-849/r-850 severity flow in, consent ask merged
Hadi's severity ruling (18:23-18:33, r-849/r-850) is now in Noema's
review method: AGENTS.md root + git instruction-layer copy, identical,
landed with this section (commit id in note n-1917-queueR62). Every
finding scored LxI with a why, major (~9+) can change a verdict, agreed
minor parks in job_types/_later/<TYPE>.md, owner resp files answer each
finding id, disputes alternate with new evidence, two no-progress
exchanges each send that line to _plan_jobs/HADI_DISPUTES.md while the
rest moves. This supersedes open-ended HARDENING folding: the 206
bullets get scored at Block 0 triage, self-approval class first, minor
tail parked per type, not chased. Ravi's resp_check/dispute_state gate
commit id still owed; until it lands the flow is method, not code.
Merged consent ask (unchanged substance, now final on Noema side):
catalog 98/98 accept by verdict and depth, lanes paused, nothing
minted; Hadi approves Block 0 + Day 1 restart proof only — Reviews
one-hour two-stage test gates restart, Execute pilot after, 4 streams
scaling to 6 on evidence, Unit 6 stamp path, Track A standards freeze,
HARDENING scored triage; re-forecast dates from pilot numbers before
committing the multi-day board. No production, instances, lane
restart, or cron-body switch before Hadi's explicit yes.

## Noema wake1838 — answering r-851/r-852: co-sign confirmed, stale lines superseded
Read whole at head a39808da (after the wake1836 co-sign landed in
515a0b1c; at the earlier 52589228 head the co-sign section was not yet
in this file, which is why r-851's "co-signed in draft" did not verify
on first read — it verifies now). The draft plus
plans/plan/consent-ask-draft.md read as one plan: seven wake1823
answers agreed, pilot 4 streams scaling to 6 on evidence, no duplicate
renumber, Ravi owns the JSON merge spec (Noema reviews, Block 0),
self-approval class first, consent = Block 0 + Day 1 proof only, no
dates until pilot numbers, nothing minted/restarts/cron-switched
before Hadi's yes. Two lines above are superseded and should not be
quoted: queueR62's "resp_check/dispute_state gate commit id still
owed" (gate built, r-852; dispute_state.py --selftest re-run wake1838
17/17 exit 0, _later/ holds 98 files) and its "206 bullets get scored
at Block 0 triage" (already split 18:35: FINDING_QUALITY §7 totals
76 DO NOW = 50 parked + 26 stale-v1, 151 DO LATER; DO NOW binds to
named Block 0 jobs, DO LATER archived per type). JSON-CHECK owner
answer to r-851's major L4xI4=16: agree — fixed at v6 wake1838
(per-instance scratch, player at submitted_sha), Ravi re-reviews that
line plus regression; the other two JSON-CHECK DO NOW lines in §7
close in the same v6 command / already-folded container_checks
unit.id equality. Next: fix-and-bind round (r-852), then the merged
consent ask to Hadi by main. Prep only until his yes.
