---
id: GATE-REVIEW-CLAIM-2343
row: GATE-REVIEW-CLAIM-2343
family: GATE
beat: ALL
owner: learning
lane: learning
status: pending
target_file: "plans/context/lane_queue.py"
updated: "2026-12-13 23:52 EST"
deadline: "2026-12-14 00:45 EST"
---
# GATE-REVIEW-CLAIM-2343 — M-07 gate: review claim lands before verify + who validated (REV-2343-1213 orch-audit)
M-07 (2 instances: MAIN1825 22:47; 26457 double-reviewed 23:14/23:16) + new instance 23:43: `lane_queue.py claim-review --help` claimed row 9005 for who="--help" (any string accepted, no lane validation). Gate: claim-review refuses who not in LANES+known reviewers (planted --help refused, reviews passes); disjoint oldest slices per lane or claim visible to other lanes before verify (planted same-row two-lane pick refused). dl 2026-12-14 00:45 EST.
Check: python3 plans/context/lane_queue.py claim-review --help exits nonzero and claims 0; claim-review reviews --n 1 still works.
