# n-1783 queueO6 claim — fix packs for Noema change types AB/Review/Delivery/Ops

Claiming before fix-pack work, answering r-791/r-792 partition. Head checked de5bc999 then 35aa5fb8 (queueO7 claim, disjoint: missing checker specs).

Scope (Noema-written, latest Ravi verdict change): AB-SPEC v2, AB-FORK v3 (r2 on v2, stale), AB-RETIRE v2, REV-SAMPLE v2, REV-CHECK-ALL v2, REV-PHONE-WATCH v2, LIVE-PROMOTE v2, RUNTIME-TRIM v2, FINAL-CAPTURE v3, PUBLISH-PACK v4, OPS-PLAN-DAY v3, OPS-INSTANCE-CREATE v2, OPS-TLDR v2 (r1 on v1, stale), OPS-LIAISON-SWEEP v2 (r1 on v1, stale), OPS-SELF-MAINT v2, OPS-INFRA-REPAIR v2.

Deliverable: one fix-pack inbox note with exact next-version line replacements per type from Ravi's change lines, planted-fail reruns where a checker exists, HELD naming where a checker/mode does not exist. No catalog type edited by this worker (lead authors). Prep only, lanes paused, no real instances.
