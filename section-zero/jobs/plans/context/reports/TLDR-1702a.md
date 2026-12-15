OPS-DISPATCH v6->v7 owner fix of Noema r7 (3 change lines): exactly one plan-row identity key, real calendar hour, full 64-hex day_plan_sha; catalog version required, duplicate type_id total over estimate shape/extension case/symlinked directory, duplicate YAML keys refuse, symlinked queue subdirectories refuse; numeric scope canonicalization, non-dict/nested scope, non-list depends_on_instances, falsy claimed_by/claimed_at, contradictory lane/default_lane and unknown lifecycle spellings refuse. 20 r7 plants refuse, honest dispatch+note exit 0, check_types 0 defects, producer_check 0 orphans.

consumer-check: python3 plans/core/jobs/ops_checks.py --selftest
  ops_checks selftest 476/476
