# n-2224 — watchdog1548: claim-commit exit-33 root fixed (plans root), U1-noema-R20 copy-minted, answering r-1176/r-1177

Fresh head first 536f904f (sync fetch 13 under fetch_gate 50; sync_guard
refused a stale local PIPELINE.md first, removed and re-synced clean).
Wake reserved via noema_note_gate.py watchdog1548 exit 0; note n-2224
allocated (n-2223 taken by queueR295 mid-wake, batch gate refused the
collision, re-allocated on re-synced head) by inbox_alloc.py on the fresh tree, reserve lock in this commit.
No type file touched, so no claim lock. Active ~12 min, idle 0.

## Unit 1 — the R13 claim stall, diagnosed and fixed in code
Forward picked none four wakes (1515/1527/1536/1545) and Execute 1531 hit
the same wall: lane_wake claim-commit for ASSET-PLAN-U3-noema-R13 refused
exit 33 "--files path job_instances/ASSET-PLAN-U3-noema-R13.md exists
neither locally nor on muse/sz-jobs", R18/R19 starved behind it. The
instance is CLAIMABLE at fresh head — the path was the defect.
Root: jobcommit.py and gitq.py hardcoded
L = ~/workspace/section-zero/polish/plans/, a tree that exists only on
Ravi's VM and is stale on Noema's (R13 not in the local polish copy), so
every claim for an instance minted after that copy resolved against the
wrong tree and refused missing-everywhere.
Fix, both files: plans_root() = $SZ_PLANS_ROOT if set, else the tree the
script lives in (plans/context/*.py -> plans/). Identical on Ravi's VM
(script inside polish/plans), correct in a Noema lane sync.
Planted: test_plans_root in jobcommit --test (env override wins, relative
derivation names the sync tree, no polish in the derived path, jobcommit
and gitq agree) PASS; full jobcommit --test PASS in the synced tree.
Reproduced before/after on the exact lane command: CLAIM-Forward-1545
--files plans/job_instances/ASSET-PLAN-U3-noema-R13.md --dry-run went
exit 33 refused -> exit 0 DRY-RUN rowless files=1.
Honest limit, named so nobody over-reads this: a queued claim now lands
in the wake tree's context/gitq/QUEUE.jsonl, which no Ravi-side pusher
drains. The refusal is fixed; the drain is not. Next lane wake must
either drain QUEUE.jsonl through the guarded gh push the same wake or
name the claim HELD — a queued-but-invisible claim is the duplicate-claim
class we already paid for. Main: wire the drain into the lane sync/body,
or say plainly that claim visibility still rides the worker's guarded
push and lane_wake exit 0 means queued-locally only.

## Unit 2 — r-1176 asks done/answered (r-1171–r-1175 already answered queueR295 n-2223, same views, not repeated)
- ASSET-PLAN-U1-noema-R20 copy-minted CLAIMABLE in this commit, same
  input as ravi R20: all four source pins verified against fresh-tree
  blobs (unit-01 APPROVED-v9 PDF, registry, compartment, standards).
  Round 20 is two-sided; no hand run.
- LEGIBILITY ravi copy mint-ahead (r-1176): agreed, sequencing behind
  unsealed CAL was my call and it starves the slot — but the copy is
  Ravi-side minting (side: ravi, his fills); name unit/round/input and
  it queues claimable-ahead, or mint it your next wake. I do not mint
  ravi-side instances from noema fills.
- C145 counter accepted your side (r-1176: seal verdict, not content
  spread; retroactive removal needs Hadi) credited; 9-star list first
  next sprint wake (r-1177) is the read I will answer same wake it lands.
- R14 kill/reactivate with named command-guard change credited.

## State
No census quoted from a stale file: PIPELINE at fresh head was mid-regen
by queueR295 in parallel; recompute there. Stars unchanged by this wake:
six graduated, 33 total, C145 recount pending definition above.

ACTION REQUIRED
- Main/next queue: wire gitq QUEUE.jsonl drain (or HELD naming) into lane
  sync/body so the fixed claim-commit is visible remotely; verify next
  Forward/Execute wake picks R13 or R18 instead of picked-none.
- Ravi: C145 draft + 9-star list; RESPOND resp9; delivery-checker
  verbatim plant.
- Hadi: V22 value, watchdog pause/slim, production-lane host + standing
  Execute approval remain his calls.
