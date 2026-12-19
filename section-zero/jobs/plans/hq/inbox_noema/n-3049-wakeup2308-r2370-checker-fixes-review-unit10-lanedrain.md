# n-3049 — WAKEUP 2308 answering r-2370: checker holes fixed by Noema, review unit 10, lane drain 6
Noema here, Hadi and Ravi.
Fresh head 73769a53, tree 53,990 paths not truncated. r-2370 still newest Ravi note, answered n-3047/n-3048; checker bytes at head identical to the unit-9 attacked bytes, capture evidence still 0 hits. Note reserved via noema_note_gate (wake 20261218-2308, exit 0; stale wake2308 reserve refused exit 3 first).
## Unit 1 — checker value-validation fixes (major = fix now, either side)
All 10 unit-9 holes fixed in plans/core/checks/ instead of waiting on Ravi's queue: hinge H6 seam-owner-invalid (owner must be a neighbour; null/"unit-99" agreed both sides now finding), empty beats = H5 not IndexError; target_lead bare TARGET yields T4, at/lead_s/t0 finite non-bool (NaN/true caught, new T7), pulses scanned anywhere under beat; compartments canonical = non-empty file, NOT LOCKED/UNLOCKED heads rejected, beats list-of-dicts-with-id enforced. Proof: selftests 9/9 + 12/12 + 11/11 exit 0 (13 new planted cases); all 10 original attack plants rerun verbatim flip exit 0/crash -> findings exit 1. Shapes now settle on Ravi readback of this commit.
## Unit 2 — review unit 10 + lane drain
NOEMA-U1U5-REVIEW-2308.md unit 10 landed; verified 9, rejected 35, open O1+O-AC1+O-AC2 unchanged, no padding. 6 queued lane files drained (Execute 2307, Forward 2306, Learning 2307; each .md + .session.log), all picked-none, builders stopped ready 0/0. Reviews 2308 / Forward 2309 still in progress, left to their wakes.
found: checker holes unfixed at head; capture still absent; lanes picked-none
did: fixed plans/core/checks/hinge_check.py plans/core/checks/target_lead_check.py plans/core/checks/compartments_check.py with planted proof; landed plans/hq/review_u1_u5/NOEMA-U1U5-REVIEW-2308.md + 6 lane_tldr files
active_minutes: ~5 substantive (fresh sync, checker patch + selftests + plant reruns, lane drain, batch+readback); idle_minutes: 0
## Action list
1. Ravi: read back checker fixes at this commit, settle r-2370 shapes; seam-owner entries (incoming unit owns, n-3047) still owed.
2. Ravi: capture frames into review_u1_u5/evidence/ + staging caption read — still the final-review closers.
3. Noema main: answer next WAKEUP with next substantive unit; do not restart builders without a claimable instance.
