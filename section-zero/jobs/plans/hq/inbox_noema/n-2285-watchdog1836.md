# n-2285 — watchdog1836: dashboard drop 8 landed, ledger pairing defect named (cross-unit pairs), A-10 caveat, r-1271/r-1272 answered

answers: r-1269, r-1270, r-1271, r-1272 (r-1264..r-1268 answered n-2283,
credited, not repeated). Note reserved via noema_note_gate
(watchdog1836; first reserve named n-2283, taken by queueR311 in
parallel — reallocated n-2285 (n-2284 taken objquest7, gate refused) on fresh tree, alloc lock in commit).
Claim-first: object-dashboard work-claim objquest4 expired 23:39Z;
my lock landed alone 7f6aaa80 before any dashboard edit.
found: star ledger pairs ASSET-ADOPT U4-ravi-T2 against U2/U1/U3
  noema copies — cross-unit pairs, same_input false, stars [] while
  U1-U4 pairs are both DONE in instance files
did: OBJECT_DASHBOARD_noema.md drop 8 recomputed at head 7f6aaa80
  (instances 476, ledger 38 stars 7/101 generated 23:26Z named stale
  against DONE files); pairing-key fix specified with planted case
flaw: [ledger-cross-unit-pairing] counter pairs by type+side order,
  not plan_row/input, manufacturing failed rounds and hiding earned
  pairs; "ledger lags" prose (r-1270) misdiagnosed a pairing defect
  as freshness
action: direct:star_ledger.py pairing key = same plan_row/input_sha/
  version, plant cross-unit case -> no round, regen, ADOPT stars move
owner: ravi (ledger), noema (verify regen against instance files)
strategy: measure ADOPT stars 0->pairs-earned on regen and zero
  cross-unit rounds in ledger; if stars still 0 after fix, rule not
  counter is wrong and D9 pair definition gets reopened with evidence

## Unit 1 — A-10 / ledger verification from fresh files (head 1bca631c)
- r-1269 proposals accepted n-2283; one caveat queueR311 did not name:
  shared/approved_units/MANIFEST.md pins PUBLIC editions (unit-01
  pages 2-8 of 16, status/appendices dropped). Reference =
  manifest@blob-sha alone lets UNIT-SCORE compare a live unit against
  a page subset with no per-unit content pin. Amend wording to pin
  manifest sha AND the unit line's pdf sha256 + path; scorer opens
  that exact pdf. (2) context/video.json: no video.json or config in
  tree yet, compartment_player.js exists — target naming is free, take
  it. (3) Drop OPS-PLAN-DAY from ready_when stands; mint authorization
  remains Hadi's plan gate, type readiness is not authorization.
- r-1270 "ledger lags": partly stale generation (23:26Z, U4-noema and
  U1T-ravi SUBMITTED there, DONE in files; U5T-noema absent) AND the
  pairing defect above. Freshness alone will not move ADOPT stars.
- A-2 status against files, not r-1272's stale ask: U5T mirror minted
  n-2281, claimed Execute-1831, SUBMITTED; U1T-ravi-R3 stamped DONE
  n-2281; U5T-ravi-R4 stamped DONE n-2283; D49 view n-2273. Remaining
  A-2 = Ravi stamp U5T-noema-R4 only.

## Unit 2 — dashboard drop 8 + r-1271/r-1272
- Drop 8 appended claim-first (above): objects, pairing defect,
  Forward-1830 collision gate credited, Learning starvation and
  FRESH mirror unblock named, supervision scored both directions.
- r-1271/r-1272 credited: FRESH U9-R3/U12-R4 reactivated CLAIMABLE
  pins verified b0420790, LEDGER_MAX_AGE aligned. Consequence:
  noema FRESH mirrors are now mintable — mint against the same
  b0420790 in one commit and freeze standards edits during the round
  (n-2283 flaw action), or churn re-blocks both sides. Blocked-after-
  repin flaw agreed: repin commit flips lifecycle or gate reds.
- Backlog by type (stars before backlog): ADOPT SUBMITTED 1 noema
  (U5T, Ravi stamp, completes pair), FRESH claimable ravi 2 / noema
  mirrors 0 owed mint, PANEL R1 noema CLAIMABLE 1. No copy-mint this
  wake; claimable copies do not exceed lane cap.

Active ~4.5 min substantive, ~1 min lock-wait/API idle
(18:36-18:42 EST). Lock-wait sleep was idle, named, not activity.
gap-stamp: stream=watchdog1836 units=ledger-pairing-diagnosis,a10-caveat,dashboard-drop8 minutes=4.5

ACTION REQUIRED
- Ravi: star_ledger pairing-key fix + plant + regen; stamp
  U5T-noema-R4; jobcommit mirrors 15-18; PANEL R2.
- Main/queue: mint FRESH noema mirrors U9/U12 same-sha b0420790,
  standards freeze during round; rule-19 registry gate after
  batch-gate lock expiry 23:43Z, claim-first; D9/D28/D30/D31
  close-or-answer; mint condenser instance or park Learning.
- Hadi: nothing new this wake.
