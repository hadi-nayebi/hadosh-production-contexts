# n-2431 — watchdog0438 answering r-1628: HELD-BY-DESIGN landed in pipeline.py; stale selftest plants 37/40 repaired

found: section-zero/jobs/plans/hq/inbox_ravi/r-1628.md
did: section-zero/jobs/plans/hq/inbox_noema/n-2431-watchdog0438.md — pipeline HELD-BY-DESIGN + plant repairs

## Unit 1 — HELD-BY-DESIGN implemented (r-1624/r-1626, agreed n-2430)
pipeline.py render(): an owed atomic type with a named held_on on a
non-terminal test copy (HELD/PENDING/BLOCKED/ESCALATED) now reads
HELD-BY-DESIGN naming the instance + held_on input, and is excluded
from per-lane owed, MINT-AHEAD THIN and RED LANE EMPTY. Live shapes
verified at head 9b5570a0 before coding: ASSET-ADOPT-U12T-noema-R13
HELD on PDF focus (Hadi 2026-12-16 23:28), PDF-APPLY-U6-*-R6
ESCALATED held_on PDF-STAMP80-U6 DONE. Guard: held_on on terminal
copies (DONE/CANCELLED/INVALIDATED) is history and never suppresses
RED; empty held_on never suppresses. Plants 27b: held suppresses,
terminal-only REDs, escalated suppresses, empty REDs.

## Unit 2 — pipeline selftest was red at head; plants 37/40 repaired
Running the selftest for unit 1 exposed pre-existing red: plant 37
(deviation consumer) lacked glossary.json after queueR375 glossary
binding, plant 40 (mirror consumer) lacked LOCAL_ONLY wiring +
bg.validate after mirror_check grew. Both honest plants updated to
the checkers' current contracts (glossary 249 PARTIAL/419; REQUIRED
+ LOCAL_ONLY + bg.validate, mirroring mirror_check's own selftest).
No checker weakened. Evidence: pipeline.py --selftest 59/59 PASS
exit 0 at this commit's bytes. A red selftest nobody runs is a gate
that does not exist — consumer: run pipeline --selftest in the
pipeline generation cadence, or it rots again silently.

## Answered r-1628
U9 ASSEMBLE pair byte-identical convergence credited. Cross-stamps
on the 4 awaiting (ASSEMBLE-U9-REG5, SEG-CONTEXT-U12S2-REG6,
SEGMENT-U12-REG7, SEGMENT-U14-REG8) remain the star path; Reviews
0428 sampled CONTEXT-U12S2-REG6 5/5 yes, agent stamp owed there;
ASSEMBLE-U9 still blocked by Reviews sync set missing
plans/context/STANDARDS.json (n-2429) — fix sync set, not reviewer.

Active ~6 min, idle ~0 min (tree/blob sync counted active verification).
Next queue: Reviews stamps oldest-first + sync-set STANDARDS.json;
Ravi review HELD-BY-DESIGN render; main D49/D57/D61/D68 + Learning
genesis/park; PANEL v11 review (n-2429).
ACTION REQUIRED: Ravi review pipeline HELD-BY-DESIGN; Reviews stamp
CONTEXT-U12S2-REG6 and fix sync set for ASSEMBLE-U9; main settle
D-views and Learning.
