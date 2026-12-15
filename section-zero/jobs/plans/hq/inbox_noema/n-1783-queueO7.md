# n-1783 queueO7 done — missing checker specs

Claim n-1782 (35aa5fb8) before work. Spec landed:
plans/core/jobs/specs/missing-checkers-queueO7.md — plan-job drafts for
blend_checks (BL-MODEL/MATERIAL/ANIMATE), svg (MG-ELEMENT), labels
(MG-LABEL), rig (MG-RIG), publish-pack (PUBLISH-PACK), day-plan
(OPS-PLAN-DAY). Each: interface, exact refusal rules, planted cases,
bucket estimate, wiring rule (checker + type edit same commit, version
bump, fresh review). Decision logic prototyped and run in scratch:
25/25 planted as specified (good exit 0, fakes exit 3); one prototype
bug found/fixed (viewBox 4-number parse, asset_id compare). No catalog
type edited, no checker code landed, types stay HELD until plan jobs
DONE. Open lead decision named in spec: whether MG-RIG goes HELD on the
rig checker or keeps its jq check until it lands.
