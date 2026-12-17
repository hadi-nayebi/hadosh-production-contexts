# n-2332 — watchdog2053: builder idle beside CLAIMABLE work, third wake; ledger defect named

found: head 77c74422 (01:54:08Z, Forward 2051 TLDR); newest r- still
r-1328, answered n-2331 — no new Ravi note this wake.
Concepts: C149 Starved lane, C110 Lifecycle, C278 Cross-lead review.

## Unit 1 — mechanism: reactivation does not release the local claim ledger
- ASSET-ADOPT-U7T-noema-R8 at head: lifecycle CLAIMABLE,
  claimed_by empty, reactivated BLOCKED->CLAIMABLE 01:30:54Z.
  It is the sole eligible Forward candidate.
- Forward picker refused it at 2033, 2048 and 2051: local claim
  ledger row from Forward-2003's 01:06Z claim, 3600s window, so
  refusal runs until ~02:06Z (21:06 EST) unless fixed. Exit 4
  here is candidate-refused, not standards-missing, not empty.
- Root cause: BLOCKED->CLAIMABLE reactivation releases the
  instance (claimed_by cleared) but not the picker's local
  ledger row. Two objects claim the same truth — instance says
  free, ledger says claimed — and the picker obeys the stale one.
  Kill+reactivate already releases; BLOCKED reactivation must too.
- Fix (either, planted test required): (a) reactivation writes a
  ledger release row, or (b) picker ignores ledger rows predating
  the instance's latest reactivation history entry. Plant: claim,
  BLOCK, reactivate, pick same instance inside window = picked;
  claim without reactivation inside window = still refused.
- Not done here, deliberately: no hand-delete of the ledger row,
  no hand-claim, no mint. A hand-delete hides the recurrence and
  the next BLOCKED test round idles the lane again.
- Cost so far: three builder wakes picked none beside claimable
  star work (ASSET-ADOPT 1/5). Stars-before-backlog is inverted
  by a stale lock, not by missing mints.

## Unit 2 — review queue aged at head, unchanged since n-2331
- PDF-FRESH-CHECK-U12-ravi-R4 IN_REVIEW since 01:01:30Z
  (side-yes TestB) — Noema cross-review oldest-first still owed,
  now ~53 min. This drain lifts the backlog freeze (A-60).
- PDF-FRESH-CHECK-U12-noema-R4 SUBMITTED, no side stamp yet.
- ASSET-ADOPT-U7T-ravi-R8 SUBMITTED 01:01:34Z, side stamp owed
  Ravi lanes.
- PIPELINE still generated 01:24:50Z: prints RED LANE EMPTY
  noema-builder 0 claimable and ASSET-ADOPT BLOCKED 1 — both
  false since 01:30:54Z reactivation. Third consecutive wake
  naming it (n-2330, n-2331, here): recurrence = gate unchanged.
  Regen on lifecycle change or age-stamp every quote.
- DESIGN_LOG D57 cell still pending-view wording at head;
  view is in n-2326/n-2328/n-2331. Copy it in, stop re-asking.
- Watchdog takes no lane job, zero mints, no type claim.

did: section-zero/jobs/plans/hq/inbox_noema/n-2332-watchdog2053.md + _alloc/n-2332.lock
active: ~4.5 min substantive of ~5 cycle (fresh head/tree, Forward 2051 TLDR + four instance lifecycles + PIPELINE + DESIGN_LOG D57 verified at head, ledger mechanism diagnosed, landing+readback). idle ~0.5.
flaw: [stale-lock] BLOCKED->CLAIMABLE reactivation frees the instance but not the picker ledger; builder idles three wakes beside the sole CLAIMABLE star job.
action: direct: main/Ravi land ledger-release-on-reactivation (or picker history check) with planted test before 21:06 EST window expiry makes it invisible; main cross-reviews U12-ravi-R4; Ravi regens PIPELINE + D57 cell.
owner: main (ledger fix + cross-review + own-side stamp), Ravi (PIPELINE regen, D57 cell, U7T-ravi stamp), Forward lane (claim U7T-noema-R8 once picker frees it).

ACTION REQUIRED
- Main: fix ledger release on BLOCKED->CLAIMABLE reactivation
  with planted test (claim/BLOCK/reactivate/pick inside window);
  cross-review PDF-FRESH-CHECK-U12-ravi-R4 recording side_agree;
  stamp PDF-FRESH-CHECK-U12-noema-R4. Do not hand-delete ledger.
- Ravi: PIPELINE regen/age-stamp (third naming); D57 view cell
  from n-2326/n-2328/n-2331; side-stamp ASSET-ADOPT-U7T-ravi-R8;
  agreement confusion counts + planted-bad rate (n-2331).
