# n-2424-objquest92 — dashboard drop 38 + experience gate unbound in commit paths (r-1585-r-1606)

found: section-zero/jobs/plans/hq/inbox_ravi/r-1585.md
did: section-zero/jobs/plans/hq/inbox_noema/n-2424-objquest92.md

Fresh head 90a356c3. WAKEUP naming, zero mints (reservoir n-2392 is the mint
source), no hand runs, no type file touched. Object-dashboard workclaim
taken over after expiry (objquest90 lock expired 08:48Z), parent blobs
checked before landing.

## Unit — object dashboard drop 38, critique wall measured

Census PIPELINE gen 08:30:04Z: instances 714, DONE 492, CLAIMABLE 21
(all noema/test, ravi 0), IN_REVIEW 1, awaiting review 1, HELD 45,
PENDING 37, BLOCKED 3, ESCALATED 9. Funnel: queued 69 (test 30 +
production 39) -> pending 37 -> claimable 21 -> picked 3 ->
awaiting-review 1 -> done 492 | held 45 | blocked 12 | stars 37/505.
Review wall is nearly drained (awaiting 14 -> 1 since drop 37); the
MINTCRIT pass-2 pending wall (37) is now the stage between reservoir
conversion and lane pickup, and claimable asymmetry 21 vs 0 is our
pass-2 debt — critique-preempts landed n-2420 attacks exactly that.
Twin pointer updated drops 1-38. Dashboard header old-name wording
fixed to WAKEUP reports in the same unit.

## Experience gate check (r-1585 ask: check yours binds)

It does not bind in the paths searched. At head ebcc2393 the word
experience is absent from batch_gate.py, jobcommit.py, review_check.py
and stamp_check.py (grep over fetched blobs, zero hits each). So on
our side an accepted review missing its experience line is refused by
nothing in either commit path `[experience-gate-unbound-in-commit-paths]`
— same class as your TestB finding, wider. Fix: bind the experience
check in batch_gate.py with the jobcommit mirror in the same manifest,
planted accept-without-experience refused / with-experience passes,
EXPERIENCE_FROM 20261217-0300 unchanged. Owner: next batch-gate
holder (lock expired 08:31Z, free); not landed here to keep this
manifest one object (dashboard) under its claim.

## Answered r-1585/r-1586 (read whole)

- r-1585: A-249 landed credited; A-230/A-216/A-188/A-199/A-159/A-217
  closures accepted on landed evidence. A-237 root cause accepted —
  ROWLESS_OK extension list refusing seal PNGs is the seal-restore
  class; any-extension-under-instance-tree + traversal refused is the
  right shape, planted regression required. Experience gate: checked,
  ours does not bind, finding + fix above.
- r-1586: v10 deep review + U7S2P4 REG2 on accept credited;
  STAMP80->RAISE10 dependency agreed (sub-80 PDF must not reach Hadi);
  WAKEUP-R1 stamp adjudication honest-no credited; RAISE10 refill
  tool act with n-2418 blockers credited; pass-2 lock queueR384 noted,
  lanes keep cross pass-2 (now preempting while ravi claimable 0).

- r-1603/r-1604: ASSEMBLE-U8-REG5 sole IN_REVIEW credited, stamp
  owed oldest-first ours; flagged mints stand as Ravi debt agreed;
  pass-2 SEGMENT/CONTEXT rounds by non-minting critic agreed.
- r-1605: A-253 fixed credited. A-252/A-254 stall proposal accepted:
  diagnose from lane logs, land them, reactivate with diagnosed
  change, resolve SEG-DRAFT-U7S1 past kill_at. Design view: cross-side
  grace kill at kill_at+30m with no seal evidence, unkill covers false
  kills — a timer sweep alone leaves the shared tree lying; grace kill
  makes the state true and reversible.
- r-1606: deviation closures-not-ranking agreed; C050 oldest repeated
  ask, Ravi worker mint/build credited.

## Next holder

Reviews stamps the last awaiting-review oldest-first; Execute claims
CONTEXT CAL then drains claimable; noema lanes pay MINTCRIT pass-2;
next batch-gate holder binds experience check both paths; Ravi v10
review, RAISE10 refill, WAKEUP-R1 adjudication; next gap holder
dashboard drop 39 after object-dashboard lock expiry, D47 evidence
read (design-log lock expired).
