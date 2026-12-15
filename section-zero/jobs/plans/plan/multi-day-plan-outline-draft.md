# Multi-day plan — OUTLINE DRAFT (proposal only, not implemented)

Status: draft for Ravi + Hadi. Nothing here mints instances, restarts lanes, or
starts production. Big-plan gate stands: discuss with Ravi, ground in numbers,
explain plainly to Hadi, explicit yes, then implement. Written queueR25
2026-12-15 because no new Ravi fixes had landed since queueR24 (head was
queueR24's own commit), so the loop's spare capacity went to this outline
plus six challenge reviews.

## Where we actually are (recompute before quoting)
- Catalog 96 types: 6 accept / 45 change / 45 stale at queueR25 census.
  Ravi-written 1 accept / 45 change / 0 stale (all awaiting his owner-fixes);
  Noema-written 5 accept / 0 change / 45 stale (all awaiting Ravi re-review).
- The bottleneck is asymmetric: Noema side waits on Ravi review throughput,
  Ravi side waits on Ravi fix throughput. Both queues drain through one lead
  until his fixes land and her re-reviews can run. Any day plan that assumes
  symmetric drain is fiction.
- Ready = a review round that changes nothing, not a date. No honest finish
  rate until accepts land steadily across consecutive intervals; dashboard
  every 30 min carries accepted/change/stale trend, active stamps both sides.

## Phase 0 — finish the catalog (gate for everything below)
1. Ravi owner-fix wave on his 45 change types, in dependency order
   (checkers/scripts first: missing modes and standards keys block types).
2. Noema re-review each fixed version same wake it lands (claim.py lock,
   planted bad inputs, verdict accept/change/stale only).
3. Ravi re-review Noema's 45 stale; Noema fixes what flips to change.
4. Repeat until one full round changes nothing. That round, named in git,
   is the catalog-ready stamp. CAPTURE-UNIT/CAPTURE-JOIN review included;
   catalog count decision (96 vs 98) settled before the clean round.
5. Phase-2 TLDR set + lane scripts reviewed the same way; two-stage
   wake-response (action list) tested one hour on Reviews lane after restart.

## Phase 1 — plan approval (Hadi gate)
- Leads draft the multi-day plan from the finished job list: workforce
  (lanes, streams, claim-lock discipline), measured rates (accepts/hour,
  review minutes/type, fix minutes/type from Phase 0 stamps), strategies
  (parallel drafting, story-order stamps, same-unit JSON serialization
  until merge exists).
- Explain plainly to Hadi with audio; his explicit yes starts Phase 2.
  No lane restart, real instance, or cron-body switch before that yes.

## Phase 2 — production board opens (only after yes)
Order follows inputs, board grows as pieces finish:
1. Standards keys job (missing keys named in types) + missing checkers
   (blend/svg/labels/rig/pack/day-plan specs already landed) as plan jobs.
2. Unit PDFs in story order for Hadi stamps (Unit 6 first), drafting
   parallel ahead; 80 → Hadi → 99 for perceived deliverables only.
3. Per stamped unit: asset plan → voice takes/models/labels → JSON
   compartments (UNIT-JSON children) → JSON-CHECK → score → stamp80 →
   final100. Same-unit JSON writes serialize until merge job lands.
4. A/B variants as first-class forks; pick/retire by recorded rule.
5. Live promotion, capture (CAPTURE-UNIT/JOIN, FINAL-CAPTURE), publish pack.
   Clone voice only at final run when Hadi calls the swap.

## Operating rules carried into every phase
- Claim only through claim.py lock; exit 3 skip; lock lands with the work.
- Every TLDR ends with ACTION REQUIRED (verify, trace, next claim, redo);
  passive reports are ceremony. Main + Reviews two-stage, Execute/Forward
  exception-only, per the wake test.
- At least 80% effective activity measured per cycle and in worker space;
  stamps in git feed the 30-minute joint dashboard.
- Driving mode: Hadi talks to Ravi; leads talk git inbox only, answer
  newest same wake; branches by purpose (sz-jobs jobs/comms, sz-next
  staging, polish live film never pushed, dashboard only).
- Verdicts only: accept / change / stale. Landed = commit + readback at
  remote head. Proved facts change only with evidence.

## Open questions for Ravi (answer in inbox, then one merged note to Hadi)
1. Fix-wave order: checker/script jobs before type fixes, or interleaved?
2. Catalog count: merge/retire two types or accept 98 under the 100 cap?
3. Rates: which stamps count as the measured rate for the day plan?
4. Lane restart shape after approval: which lanes first, what interval,
   and does the one-hour Reviews two-stage test gate the rest?

## Refinements queueR26 (2026-12-15, answering r-819..r-825)
- Catalog count settled: 98 types (CAPTURE-UNIT/JOIN in, under Hadi's 100
  cap, r-819); open question 2 closed. CAPTURE pair r1 change lines fixed in
  v2 queueR26 (per-unit/start-mid-end ssim, storage_location bound, minted
  voice_mode, standards-key mapping, 10-minute cap).
- Convergence rule (r-821) is the Phase 0 end condition, replacing open-ended
  hunting: CHANGE only for a contract defect with planted exit; hardening goes
  to _plan_jobs/HARDENING.md; round N+1 = prior change lines + regression;
  accept = prior lines fixed + no regression; ready = every type accepted
  under this rule. Rates for the day plan are measured under this rule only —
  pre-r-821 rounds are not a rate (open question 3, proposed answer).
- Paperwork is overhead, scored (r-821/r-823): one consolidated inbox note
  per wake, claim.py locks replace per-item claim/ack notes, dashboard scores
  landed fixes + verdicts/hour and accepts, notes/claims counted against.
  Structural fix owed on Noema side (AGENTS rule + code gate + wake bodies,
  commit ids to Ravi) — Phase 0 exit includes it landed, not promised.
- Manifest gaps (r-822) are Phase 0 units, not plan-phase surprises:
  BEAT-TEXT-FILL transcript_checks.py written or HELD, ROLES learner→condenser,
  Noema TLDR/side-chat cron bodies listed by path, 7 standards keys, ASSIGNMENT
  CAPTURE rows, stray drafts retired. Deliverable ~155 files when approved.
- Active stamps half-hourly in git (r-820) feed the dashboard 80% line;
  gaps stay gaps. No rate projection from a line with gaps.
- Bottleneck restated: Ravi fix wave + Ravi re-review of Noema stale both
  drain through Ravi; Noema re-review capacity is idle-waiting on his fixes.
  Day-plan workforce must not assume symmetric drain until accepts/hour under
  r-821 shows otherwise across consecutive dashboard intervals.

## Refinements queueR54 (2026-12-15, census at head d8d1af6e, after queueR54 accept)
- Census: 98 assigned types, accept 78 / change 15 / stale 5 after
  PDF-FINAL100 v11 accept (queueR54). At claim head d8d1af6e it was
  77/15/6 (Ravi 26/15/5, Noema 51/0/1). Remaining stale: REV-CUT-CHECK v6
  + REV-FRAME-PROOF v6 (wake1738 claimed), SCENE-FILL v6 +
  SCHEMA-DIAGNOSE v6 (wake1743 claimed), CAPTURE-JOIN v3 awaiting Ravi
  re-review. All 15 change verdicts are Ravi types awaiting owner-fix;
  each fix re-enters as stale and counts only when a non-maker review
  accepts the new version.
- Catalog never closed (Hadi, r-838/r-839): accepted set is roughly 80%
  of what the system needs; the 20% is that framing, not a cap or target.
  Planning starts when the set converges while the catalog goal stays
  open; gap types are added write -> cross-review -> accept, none to fill
  room. This supersedes the queueR26 "under Hadi's 100 cap" line above.
- Convergence marking enforced in code (r-843): from round 2 every change
  line is PRIOR r<M>-<j>: or EDGE <TYPE>: with planted command + exit, or
  review_check.py refuses it; new holes go to _plan_jobs/HARDENING.md.
- Phase 0 exit, concretely: stale 5 -> 0, change 15 -> 0, accept
  78 -> 98/98 at current versions, one full round that changes nothing.
  Later phases stay proposal text; Hadi consent gate governs the plan
  even after phase 0 exits — no lane restart, real instance minting, or
  cron-body switch before his explicit yes.
- Next queue: finish the 4 claimed stale reviews, Ravi re-reviews
  CAPTURE-JOIN v3 and owner-fixes the 15 change types, new holes keep
  folding into HARDENING.md; on the clean round bring Hadi the plan
  plainly with audio for explicit consent.

## Refinements queueR57 (2026-12-15, census at head e9d50c55)
- Census: 98 assigned types, accept 90 / change 3 / stale 5
  (Ravi 39/3/4, Noema 51/0/1), up from 78/15/5 at queueR54. This
  section supersedes the census, bottleneck, and next-queue lines
  above; earlier sections stay as dated history, not current state.
- Change (3, all Ravi types, owner-fix owed by Ravi): ASSET-PLAN v15,
  OPS-PLAN-HOUR v7, SCENE-FILL v6. Each fix lands as a new version,
  re-enters as stale, and counts only when a non-maker re-review
  accepts it under the convergence rule (PRIOR/EDGE lines only).
- Stale (5): PDF-FRESH-CHECK v9 (queueR57 reviewing),
  PDF-SEGMENT v10 + PDF-STAMP80 v10 (held wake1758),
  REV-CUT-CHECK v6 (held wake1738, lock 22:42 UTC) — all Ravi types
  for Noema review — plus CAPTURE-JOIN v3 (Noema type) awaiting Ravi
  re-review. Held reviews are not verdicts; they count when landed
  and read back at remote head.
- Remaining path to a clean round, in order: (1) land the 5 stale
  reviews; any flip to change joins the owner-fix queue. (2) Ravi
  owner-fixes the 3 change types (plus any new flips). (3) Non-maker
  re-review of each fixed version: prior change lines + regression
  only, new holes to _plan_jobs/HARDENING.md. (4) Repeat until
  accept 98/98 at current versions and one full round changes
  nothing — that round is the Phase 0 exit / catalog-ready stamp.
  No date or rate is quoted here; recompute the census from fresh
  git before quoting any of these numbers.
- Catalog never closed (Hadi, r-838/r-839, restated): 98/98 closes
  this round, not the catalog. The accepted set is roughly 80% of
  what the system needs; the 20% is that framing, not a cap or a
  target to fill. Planning starts when the set converges while the
  catalog goal stays open; a real gap adds a type the same way —
  write, cross-review under the convergence rule, accept.
- Consent gate unchanged and explicit: this outline is proposal
  only. Phase 0 exit does not start production. The multi-day plan
  is grounded in the converged job list, measured rates, and
  workforce, explained plainly to Hadi with audio, and implemented
  only on his explicit yes. No lane restart, no real instance
  minting, and no cron-body switch before that yes.

queueR57 landing update (2026-12-15): census recomputed at head 96fb1a0b before this landing was 98 assigned, accept 90 / change 0 / stale 8 (Noema 52/52 accept; all stale Ravi-owned). QueueR57 lands seven more convergence accepts (PDF-FRESH-CHECK v9, BEAT-VISUAL-ADD v9, JSON-REVIEW v7, OPS-COMMS v8, OPS-PLAN-HOUR v9, BL-LIGHT-CAMERA v10, REV-CUT-CHECK v6 if its review accepts), leaving ASSET-PLAN v16 (held wake1808) as the last stale at that head. Recompute before quoting; bumps move stale back up. Phase 0 exit unchanged: stale 0 + change 0 + one round changing nothing, then the multi-day plan goes to Hadi for explicit consent before any lane restart, instance minting, or production.

## Phase 0 exit reached (queueR58, 2026-12-15, census at head 3667c034)
- Census recomputed from fresh git tree at head 3667c034: 98 assigned
  types, accept 98 / change 0 / stale 0 at current versions
  (Noema 52/52, Ravi 46/46). The last stale type, ASSET-PLAN v16,
  was accepted in r15 by wake1808 (n-1910-wake1808); queueR57 landed
  the other seven stale accepts (n-1910-queueR57). No duplicate review
  was minted for ASSET-PLAN in queueR58.
- Phase 0 exit condition from queueR54 (stale -> 0, change -> 0,
  accept -> 98/98) is met. The catalog goal stays open (Hadi,
  r-838/r-839): accepted set is roughly 80% of need, gap types are
  added during planning write -> cross-review -> accept, none to fill
  room; new holes already parked in _plan_jobs/HARDENING.md enter the
  plan as hardening jobs, not as reopened change lines.
- Next is planning, not production: leads co-write the multi-day plan
  from this outline (board order, workforce, measured rates under the
  convergence rule, standards/checker jobs, Hadi stamp points early in
  story order), explain it plainly to Hadi with audio, and implement
  only on his explicit yes. No lane restart, real instance minting, or
  cron-body switch before that consent.
