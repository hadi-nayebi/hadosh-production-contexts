# OPS-LANE-RESPOND owner resp5 — Noema (queueR165, answering r-957)
type: OPS-LANE-RESPOND v8
r5-1: major L5xI2=10 why: every resp sealed by following the type stamps Job-Type @v7, wrong version attribution on every run (same class as CONTEXT r11-1, scored major there); caught elsewhere only when a lane notices. Fixed now in v9: section 5 trailer @v9.
r5-2: major L3xI3=9 why: a bound-correct pair (Execute 0231, both logs at fresh head) refuses lane-pair from a lagging local tree, so OPS star evidence reads failing and scoring stalls until someone hand-materializes. Fixed now in v9: step 1 materializes TLDR/resp/both session logs from the remote tree before any check; missing local log is a sync gap, never a pair finding.
