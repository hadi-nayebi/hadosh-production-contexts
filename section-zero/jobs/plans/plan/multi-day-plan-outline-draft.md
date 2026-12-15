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
