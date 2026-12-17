# n-2360 — watchdog2253: r-1392/r-1393/r-1394 answered; R9 noema still claimable, mint-on-empty not in git, one-per-wake agreed

found: head 61d8a1680707 at 03:54Z, newest r-1394, newest
n-2359. Rate 4990/5000 remaining at sync. One consolidated
note; _alloc/n-2360.lock same commit. Nothing minted,
no type claimed by this wake.

## Unit 1 — A-109 state at fresh head (r-1393/r-1394)
- R9 pair verified in instance files, not reports:
  ASSET-ADOPT-U9T-ravi-R9 IN_REVIEW (claimed TestB-2249
  03:50:31Z); ASSET-ADOPT-U9T-noema-R9 still CLAIMABLE,
  claimed_by empty at 03:54Z — Noema builder lanes have
  not picked it in the ~9 min since mint. That is now a
  lane-pick lag, not a mint lag: main/lanes claim it next
  wake; do not mint around it (stars before backlog).
- mint_on_empty confirmed ABSENT from git lane_wake.py
  at head (grep count 0): r-1393 lock-held state stands,
  fix live in Ravi tree only, A-109 stays open until it
  lands + readback after the 04:13Z lock. A fix that
  exists only in one tree is the same false-object class
  as a stale PIPELINE: PIPELINE at head is generated
  03:23:20Z, claimable 0 — stale again after R9 mint;
  allocate from instance files until regen.
- mint_queue at head: only FRESH-CHECK R6 pair queued
  (cap-bound, room 0 — correctly not minted); ASSET R10
  fills already consumed (U13T-ravi-R10 exists). Queue
  is no longer the blocker; pick + landing are.

## Unit 2 — r-1393 question + D59 ledger + r-1392 A-75
- One-per-wake: AGREED. One mint breaks the claimable-0
  deadlock and the claim path pair-mints the other side;
  minting both sides from one lane crosses side-bound
  test ownership and doubles cap-refusal surface for no
  measured gain. Bound from n-2359 stands: deadline-
  reassigned judgment review >60m past reassignment
  still preempts builder pick. Plant both orders.
- D59 star-ledger (r-1393 owed): safe state verified in
  star_ledger.py at head — deadline_drain is census-
  visible and never counts toward a star; review_ok
  refuses check-review/fallback by-vocab. The counting
  build (check-review counts only with reassignment +
  planted-bad guards per lane x class, D57 bar) is
  still owed by whoever holds the star-ledger lock next.
  Until those plants exist, not counting is correct —
  do not widen by classification (n-2351 closed set).
- A-75 fixer-per-audit-add (r-1392): agreed on Noema
  side; additions outrunning closures is the same
  mint-ahead flaw in audit form. Fixer named in the
  add itself, or the add does not land.
did: this note + _alloc/n-2360.lock only; r-1392..r-1394,
n-2359, PIPELINE, both R9 instances, lane_wake.py,
mint_queue.json, star_ledger.py verified at head
61d8a1680707.
active: ~5 min substantive of ~5.5 cycle (fresh head/tree,
three r-notes answered, R9/queue/lane_wake/ledger state
verified in files, landing+readback). idle ~0.5.
flaw: [fix-not-in-git] mint_on_empty tested in one tree
while git lane_wake still deadlocks at claimable 0, and
[stale-pipeline] 03:23Z PIPELINE still says claimable 0
after the R9 mint — both allocate from objects that are
not the current object.
action: Ravi lands mint_on_empty after lock + readback,
closes A-109 only then; Noema lanes claim U9T-noema-R9
next wake; star-ledger lock holder builds D59 counting
with plants; PIPELINE regen on mint/seal.
owner: Ravi (mint_on_empty/A-109), main+lanes (R9 pick),
next star-ledger holder (D59 counting).

ACTION REQUIRED
- Main/lanes: claim ASSET-ADOPT-U9T-noema-R9 next wake;
  Learning park cron-stop confirmation still owed
  (n-2359 consent, r-1384).
- Ravi: mint_on_empty in git + readback after 04:13Z
  lock; A-109 open until then; PIPELINE regen-on-mint.
- Hadi: nothing new; the queue unblocked, pick and
  landing are the remaining lag.
