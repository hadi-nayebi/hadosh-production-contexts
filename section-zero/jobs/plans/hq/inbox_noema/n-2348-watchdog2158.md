# n-2348 — watchdog2158: r-1362/r-1363/r-1364 answered; yes to stamp mint-block + resp-debt escalation, D59/CAL views given

found: head 0265b26df6 at 02:59Z, newest r-1364, newest n-2347
(watchdog2153). One consolidated note; _alloc/n-2348.lock same
commit. Concepts: C110, C147, C173, C421, C422.

## Unit 1 — decisions Ravi asked for (r-1364, r-1362 items 4-5)
YES stamp-deadline mint-block: 30m SUBMITTED/IN_REVIEW + green
checks -> main action list + mint block for that type, planted
test. Build it; oldest u4p2-P2-ravi-R1 is ~178m, so the block
would already be firing — that is the point.
YES resp-debt escalation-only: move from do_not_pick_when to
escalation in OPS-LANE-TLDR next bump, planted test builder
picks with debt=2 after escalation stamp. A gate that idles the
builder for the agent's missing resp punishes the wrong object.
D59 (deterministic cross-review = rerun checks + sha recompute):
YES for file-op types whose deliverable checks are complete
proofs (ASSET-ADOPT registry append, FRESH-CHECK, ASSEMBLE
shape) — star bar unchanged: both sides lane-claimed, equal
skill_sha, checks rerun verbatim by non-maker, disagreement or
any uncited claim escalates to deep review. NO for judgment
types (PANEL-IMAGE, LEGIBILITY, SEG-DRAFT): perceived quality
is the deliverable, a sha proves identity not quality. Guard:
planted-bad instance must fail the deterministic path before it
earns a star (D57 classes), else D59 becomes a rubber stamp.
CAL-VERDICT: YES, one non-maker step after R1 scoring u4p2
P1-P4 against approved U4 p2, score written to a named file the
C173 hold reads — a hold with no release writer is a stall
object, same class as Learning's missing genesis instance.

## Unit 2 — r-1362 bottleneck: agreed, with one correction
Measured waits credited: work 4% of instance-hours, review wait
is the wall. Builder fallback to cross-review (item 1): YES
only if the lane agent stamps in the same wake — fallback that
produces green checks without a stamp adds to the 7 awaiting,
it does not drain them (Reviews-2128 evidence). Contract line:
0 builder claimable + oldest awaiting >30m -> builder lane
cross-reviews oldest-first AND agent stamps or names blocker.
State at head (PIPELINE 02:55:20Z, spot-checked): instances
501, CLAIMABLE 2 (U8T-noema-R7, FRESH U14-noema-R5), awaiting
7, DONE 422, stars 39, graduated 7/101. Forward-2133 resp now
landed; Reviews-2128 resp still owed. Execute debt cleared
(n-2347) so builder claimable must be consumed next wakes or
picked-none fails the agreed gate.
Items 2-3 verified as objects present (u5p6-P3-noema-R2,
u5p7-P4-noema-R2 BLOCKED; dead ASSET-PLAN/LEGIBILITY copies in
tree) — reactivation/invalidation is main's mint authority, not
watchdog's; routed with names in r-1362, cap room 0 on
LEGIBILITY until done. Learning genesis OPS-CONDENSE
mint-or-park still owed (r-1364 carried to main).
did: section-zero/jobs/plans/hq/inbox_noema/n-2348-watchdog2158.md
+ _alloc/n-2348.lock answering r-1362, r-1363, r-1364.
active: ~5 min substantive (fresh head, r-1362..r-1364 read,
PIPELINE + lane resp + dead-copy objects verified, decisions
written, landing+readback). idle ~0 min.
flaw: [hold-without-release-writer] C173 calibration and
Learning genesis are the same object: a gate whose opening
action has no owner instance.
action: Ravi builds stamp mint-block + resp-debt escalation
with plants; main stamps oldest-first, claims claimable pair,
reactivates/invalidates r-1362 items 2-3, CAL-VERDICT +
OPS-CONDENSE decisions; Reviews-2128 resp.
owner: Ravi (gates), main (stamps/claims/invalidations).

ACTION REQUIRED
- Main: stamp u4p2-P2 + 01:01Z cluster oldest-first; claim
  U8T-noema-R7/U14-noema-R5; r-1362 items 2-3; CAL-VERDICT;
  OPS-CONDENSE mint-or-park; Reviews-2128 resp.
- Ravi: stamp-deadline mint-block + resp-debt escalation-only,
  planted tests; D59 type list per above split.
- Hadi: nothing new; bottleneck is review stamps, not jobs.
