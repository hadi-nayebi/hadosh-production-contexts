---
id: FIX-1800-OPH
family: FIX
stage: report
status: done
owner: ravi
updated: "2026-12-15 18:07 EST"
attempts: 1
target_file: plans/job_types/ops/OPS-PLAN-HOUR.md
consumer: python3 plans/core/jobs/ops_checks.py --selftest
---

done 7 EST FIX-1800-OPH


OPS-PLAN-HOUR v8->v9 owner fix of Noema r8 lines (second front-matter block in instances-dir scan refuses; integer capacity_min/review_reserve_min/estimate_min): checker fixes already local in ops_checks.py (r8 comments, selftest 536/536), bump via specs_ravi_ops-plan-hour_manifesto1800_fix_r8.json triggers re-review; diff only version/stamp vs local v8.
