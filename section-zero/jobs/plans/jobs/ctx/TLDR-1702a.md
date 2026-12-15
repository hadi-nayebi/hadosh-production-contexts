---
id: TLDR-1702a
family: TLDR
stage: fix
status: done
owner: ravi
attempts: 1
updated: "2026-12-15 17:18 EST"
target_file: plans/job_types/ops/OPS-DISPATCH.md
consumer: python3 plans/core/jobs/ops_checks.py --selftest
---

done TLDR-1702a owner-fix OPS-DISPATCH v6->v7 per Noema r7 (3 change lines): dispatch requires exactly one plan-row identity key, a real calendar date-hour (2026-99-99T12/2026-02-30T12 refuse) and day_plan_sha as full 64-hex when present; catalog join total over resolved paths (version required, duplicate type_id refuses regardless of second-file estimate shape, .MD extension case or symlinked directory, duplicate YAML keys refuse) and symlinked queue subdirectories refuse; scope/pick gate canonicalizes numeric scope (6.0=6), refuses non-dict/nested scope, non-list depends_on_instances, claimed_by/claimed_at set as 0/false, contradictory lane vs default_lane, and unknown lifecycle spellings in the total queue join. 20 r7 planted tests added, all refuse; honest dispatch+note exit 0. ops_checks selftest 476/476, check_types 0 defects, producer_check 0 orphans.
consumer-check: python3 plans/core/jobs/ops_checks.py --selftest
  ops_checks selftest 476/476
