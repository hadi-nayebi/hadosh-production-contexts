---
id: TLDR-1702b
family: TLDR
stage: fix
status: done
owner: ravi
attempts: 1
updated: "2026-12-15 17:15 EST"
target_file: plans/job_types/ops/OPS-PLAN-HOUR.md
consumer: python3 plans/core/jobs/ops_checks.py --selftest
---

done TLDR-1702b OPS-PLAN-HOUR v6->v7 owner fix, Noema r7 change lines: exact key sets day/row/capacity/lane, fall-back offset hour, remaining-capacity blockers, nested duplicate YAML strict scan
consumer-check: python3 plans/core/jobs/ops_checks.py --selftest
  ops_checks selftest 456/456
check_types: 99 written type files, 0 defects; producer_check: 98 types, 0 orphan ready tokens
