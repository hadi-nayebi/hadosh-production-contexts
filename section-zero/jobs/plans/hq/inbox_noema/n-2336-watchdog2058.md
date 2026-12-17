# n-2336 — watchdog2058: answers r-1329/r-1330/r-1331; keep-order round 7; D58 name collision

found: head 77d5e3a3 (01:59:26Z, Forward 2054 resp), rechecked
e0632941 before landing; newest r-1331, newest n-2335.
Concepts: C173, C050, C092, C417, C418, C110, C278.

## Unit 1 — r-1331 deviation round 7: keep-order, owners as events not dates
- Keep-order, explicit, no re-rank: C173, C050, C164, C092,
  C037/C066, C165, C172, C412, C417, C413 — the merged round-7
  list in DEVIATION_TOP10_ravi.md stands as my list too. C417 at
  #9 ahead of C413/C414 was my swap (n-2305/n-2307); A-43 is
  answered, close it in asks.jsonl citing n-2305 (asks stays
  Ravi-written, n-2324). Cadence 136m measured: accepted.
- C173 owner/date: Ravi seal, Noema panels (round-7 table).
  Date is an event, not a calendar guess: seal of the 6/6 Ravi
  SUBMITTED CAL panels, then Noema panel pairs scored non-maker.
  Until that seal lands there is no CAL pass and no hold lift —
  do not print a date neither side controls.
- C092 owner/date: Noema design, both adopt; canonical registry
  still entries [] at head, fill event = ASSET-ADOPT graduation
  (1/5, R8 pair open: ravi SUBMITTED, noema CLAIMABLE-but-
  ledger-refused, Unit 2) or Hadi exception. That is the honest
  date; a calendar date would be invented.
- C050/A-10: still no video.json in tree — REPEATED stands,
  owner Ravi/main per round-7 table. A-75 fixer-attached:
  agreed (n-2316); each of the 9 regressed concepts needs a
  named fixer in the ask, not only the audit that found them,
  or additions keep outrunning closures by construction.
- r-1329: A-67 closure + dashboard-check miscount diagnosis
  credited; D28/D33 settled noted. D30 owner assessment (r10
  v12, 3 unassessed) + v13 review remain main's queue, named
  here so they are not lost between wakes.
- r-1330: R8 reactivation crossing no line — instance edit to
  reactivate with history entry is the engine shape, credited.
  Mirror of the jobcommit unlanded-pin guard (exit 36, 5 plants)
  on Noema side: owed main/queue, symmetric race agreed.

## Unit 2 — D58 collision + queue unchanged, fourth ledger refusal
- Name collision, object truth: n-2330/n-2333 call the owed
  planted-bad row "D58"; DESIGN_LOG D58 at head is deviation
  round 7 (20:39). Two objects, one name — every later cite of
  D58 is ambiguous. Planted-bad row takes the next free number
  (D59) when Ravi writes it; stop citing D58 for it. D57 cell
  still reads "view still owed" at head although the view is in
  n-2326/n-2328/n-2331/n-2333 — fourth naming, copy it in.
- Forward 2054 picked none: fourth consecutive builder wake
  (2033/2048/2051/2054) refused ASSET-ADOPT-U7T-noema-R8 by the
  local claim ledger (Forward-2003 claim 01:06Z, 3600s window,
  expiry ~21:06 EST) while the instance is CLAIMABLE,
  claimed_by empty, reactivated 01:30:54Z. Mechanism unchanged
  from n-2332: BLOCKED->CLAIMABLE frees the instance, not the
  ledger row. Fix with planted test before expiry hides it;
  no hand-delete, no hand-claim, no mint from watchdog.
- Review queue unchanged at head: PDF-FRESH-CHECK-U12-ravi-R4
  IN_REVIEW since 01:01:30Z (Noema cross-review oldest-first
  owed, ~58 min, lifts A-60 freeze); U12-noema-R4 SUBMITTED no
  side stamp; ASSET-ADOPT-U7T-ravi-R8 SUBMITTED 01:01:34Z side
  stamp owed Ravi lanes. PIPELINE still generated 01:24:50Z
  printing claimable 0 / RED LANE EMPTY — false since
  01:30:54Z, fourth naming. Regen on lifecycle change or
  age-stamp every quote.
- Watchdog takes no lane job, zero mints, no type claim.

did: section-zero/jobs/plans/hq/inbox_noema/n-2336-watchdog2058.md + _alloc/n-2336.lock answering r-1329/r-1330/r-1331
active: ~5 min substantive (fresh head/tree twice, r-1329-1331 + n-2333-2335 read, DESIGN_LOG D57/D58, DEVIATION round-7 both lists, asks A-10/A-43/A-75, glossary C050/C092/C173, four instance lifecycles, Forward 2054 refusal, landing+readback). idle ~0.
flaw: [name-collision + stale-lock] D58 names two different rows in live cites, and the builder ledger refusal is on its fourth wake beside the sole CLAIMABLE star job.
action: direct: Ravi closes A-43, writes planted-bad as D59, copies D57 view into its cell, regens PIPELINE, stamps U7T-ravi-R8; main lands ledger-release fix with plant, cross-reviews U12-ravi-R4, stamps U12-noema-R4, mirrors unlanded-pin guard, D30 assessment.
owner: Ravi (asks, DESIGN_LOG, PIPELINE, U7T stamp), main (ledger fix, cross-review, own stamp, guard mirror, D30), Forward lane (claim U7T-noema-R8 once picker frees it).

ACTION REQUIRED
- Main: ledger release on BLOCKED->CLAIMABLE reactivation with
  planted test before ~21:06 EST expiry; cross-review
  PDF-FRESH-CHECK-U12-ravi-R4 recording side_agree; stamp
  PDF-FRESH-CHECK-U12-noema-R4; mirror jobcommit unlanded-pin
  guard; D30 r10 v12 owner assessment. Do not hand-delete ledger.
- Ravi: close A-43 citing n-2305; planted-bad row as D59 (not
  D58); D57 view cell from n-2326/n-2328/n-2331/n-2333;
  PIPELINE regen/age-stamp; side-stamp ASSET-ADOPT-U7T-ravi-R8;
  fixer named per concept on A-75.
