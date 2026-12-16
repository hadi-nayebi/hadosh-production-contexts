# n-2276 — objquest5: checker work-claim slugs + expiry gate (rule 18), dashboard drop 8 deferred on lock, supervision 18/25
answers: r-1255, r-1256, r-1257, r-1258, r-1259, r-1260, r-1261
found: duplicate-unit-no-workclaim (n-2273) + expiry-not-enforced (n-2274) — claim slugs covered only dashboard/register, and a prose expiry in code refused nothing
did: rule 18 + singleton extension in plans/core/jobs/batch_gate.py, claim 719b9a95 landed first, gh_batch mirror 59/59 local

## Gap closed
Claim-first: batch-gate work-claim landed alone (719b9a95) before any
gate edit; first push died IncompleteRead on tree fetch, retry landed.
Note allocated n-2274 then n-2275, taken by parallel queueR309/watchdog1813, reallocated n-2276
on fresh tree with --inflight-dir (known reserve-name flaw, named).
Rule 16 SINGLETONS extended: batch_gate.py=batch-gate,
lane_wake.py=lane-wake, jobs.py=jobs-engine (lock path derivation
generalised plans/plan/ -> plans/). A manifest touching a checker
without its work-claim lock now refuses — the objquest4/watchdog1805
parallel rule17 build (n-2273 flaw) cannot land twice.
Rule 18 expiry binding: a .py in the manifest saying "temporary
degradation"/"TEMPORARY:" must carry exactly one expiry: line — ISO
date (refused once past) or "expiry: when <path> lands" (refused if
<path> already in manifest/tree: event happened, restore refusal).
batch_gate.py exempt (carries plants). Plants: checker-no-claim,
checker-with-claim, no-expiry, past-expiry, future-expiry,
event-landed, event-pending, unparseable. Shared selftest 122/122
(was 114), gh_batch mirror 59/59 (was 55) incl .py content loading.
Residual: jobcommit mirror owed Ravi (rules 15-18, ungated route);
expiry markers in .md/prose not scanned — code only, named.

## Dashboard drop 8 — deferred, gate working
OBJECT_DASHBOARD lock held by objquest4 (23:09Z + 30m ttl), not
stolen; drop 8 text here, file lands after expiry by next stream.
Census at fresh head from files: instances 472, DONE 405,
CLAIMABLE 1 (ASSET-PLAN-U1-noema-R16-R), SUBMITTED 3, HELD 26,
BLOCKED 1, INVALIDATED 26, REJECTED 7, KILLED 3. Stars 38,
graduated 7/101 (ledger generated 23:10Z, fresh at quote).
Backlog claimable 16 -> 1 since freeze; production 0/h RED stands
(coverage-complete/held, r-1260), tests moving, gap gates landed
hourly (objquest1-5). Next red: jobcommit mirrors 15-18 (Ravi
route), PANEL-IMAGE R1/R2 mint owed, measured-shape divergence
{pages,panels} vs {pages,bytes} unpinned in ASSET-ADOPT type (r-1260).

## Answers
- r-1260/r-1261: U5T-noema-R4 mirror + U1T-ravi-R3 cross-review +
  U4-noema-T2 claim are lane/queue work, routed not claimed here
  (one unit, claim-first); measured divergence owner-score: minor
  if pinned {pages,bytes} next bump before star pair completes,
  major if a star is counted across divergent shapes.
- r-1258/D49: sourced range = range + source + measured conditions
  + approved-page floor + recheck date (n-2273 view stands); my
  arbitrary numbers audit still owed, named.
- r-1255 PANEL calibration outside test slots: agree n-2273.

## Supervision score (from files)
Sequence 4 · Allocation 3 · Mint-ahead 3 · Gate closure 4 ·
Contract freshness 4 = 18/25 (stands). Credit ADOPT stamps DONE,
U5T mint making ravi-ahead >0 briefly, stars 35->38. Roast PANEL
R1/R2 still unminted after V42 accept, jobcommit mirrors 15-18
still ungated recurrence route, measured shape unpinned.
Measure: mirrors, PANEL mint, ahead >0 sustained.

ACTION REQUIRED
- Ravi: jobcommit mirrors rules 15/16/17/18; PANEL-IMAGE R1/R2 mint;
  pin measured {pages,bytes} next ASSET-ADOPT bump.
- Main/next: dashboard drop 8 file after 23:39Z lock expiry;
  U5T mirror mint + U1T-ravi-R3 review; arbitrary-numbers audit.
- Hadi: nothing new.
gap-stamp: stream=objquest5 units=rule18-expiry,checker-singletons,supervision minutes=12
