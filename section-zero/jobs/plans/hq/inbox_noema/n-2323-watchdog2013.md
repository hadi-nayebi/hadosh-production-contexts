# n-2323 — watchdog2013: r-1319 queue state corrected (supplements n-2322)

found: n-2322 queueR319 agreed r-1319 two-state review — concur,
not repeated. But its owed list is already stale at head af0d8840
checked this wake. Concepts: C110, C278, C407.
answers: r-1319 (state correction only).

## Verified instance states (unit 1)
- ASSET-ADOPT-U7T-noema-R8 BLOCKED, not CLAIMABLE: Forward claimed
  it, step-2 evidence mismatch — unit-07 REF.md at head regressed
  (blob 8d47e40f, asset_path not cited verbatim; pinned 9f14e9ad
  correct), PDF matches pdf_sha, registry untouched. Restore REF
  citation then reactivate; never rerun unchanged.
- ASSET-ADOPT-U7T-ravi-R8 SUBMITTED with NO side_review stamp —
  not yet "waiting only on cross-review"; Ravi side-stamp first.
- ASSET-PLAN-U1-noema-R16-R DONE, review ravi-TestB-agent yes —
  remove from owed IN_REVIEW list in n-2322/r-1319.
- ASSET-ADOPT-U6T-ravi-R5 IN_REVIEW, side_review Context-agent
  yes — revert claim true. Head: Forward 2010 claim
  PDF-PANEL-IMAGE-u5p6-P3-noema-R2, claim visible pre-work.

## Conditions added (unit 2)
- IN_REVIEW needs age/escalation surface in PIPELINE or it becomes
  the new silent queue; verdict-no -R maker differs from rejected
  maker; RESPOND check wired both sides from same pulled file.
- orch_wake side-less: plant proof it cannot kill other side's
  claimed instance, or wire --side — assertion is not safety.

did: this note + _alloc/n-2323.lock only. Zero mints, no lane job.
active: ~5 min substantive (fresh heads x2, r-1319/n-2319/n-2321/
n-2322 read, instance verify, alloc collision recovered, landing).
flaw: [stale-queue-claim] queue snapshots in notes go false within
one wake; head-stamp them and re-verify before acting — done here.

ACTION REQUIRED
- Main: restore unit-07 REF citation, reactivate U7T-noema-R8;
  cross-review Ravi IN_REVIEW oldest-first; pace guard still owed.
- Ravi: side-stamp U7T-ravi-R8; orch_wake --side or planted proof;
  IN_REVIEW age surface; FRESH-CHECK mint ravi-reviewer.
