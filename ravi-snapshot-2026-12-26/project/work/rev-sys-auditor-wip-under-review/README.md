# REV-SYS-AUDITOR-WIP-UNDER-REVIEW — verdict: right way

No must-fix. Written through jobsdb 2026-12-26 05:34:31 EST (review done,
method_verdict right way copied onto SYS-AUDITOR-WIP-UNDER-REVIEW, still
code-done for Ravi to close).

Critical list covered:
- Real product: diff pre/ vs live confined to OPS focus.py, drift_check.py,
  constraint_panel.py, test_drift.py + one worker_ops lesson. Report-tier
  only; pins/manifests/delivery untouched; nothing in front of Blender.
- Derived re-runs under cpulock identical to builder: probe ALL PASS
  (live shape awaiting [B4], under B0..B3, no finding; enumeration
  awaiting x under 0..5), test_drift ALL PASS 21 rules 42 cases,
  test_constraint 22/22.
- Live register at review: awaiting [], under_review 4
  (KIT-EVAL-FCURVE-EXACT, SYS-AUDITOR-WIP-UNDER-REVIEW,
  KIT-PREFLIGHT-CHUNK-ALLOW, U3-CHECK-SKELETON-LIVE — each with its review
  running), in_progress 5. Census: reviews list 319 / comma-string 47 /
  review_of string 2, zero padded entries — every live shape covered.
- Consumers move together via focus.wip_stages/awaiting_review_count:
  drift r_wip + r_mix gate, dashboard/critpath launch gate, constraint
  strip/diag. Malformed register refuses by name in wip_stages, becomes
  RULE-ERROR in drift run, None (unknown, never 0) in awaiting count.
- Own plants (plants.py/log) 10/10 PASS: boundary exactly 3 awaiting +
  5 under (counts exact, gate binds at 3), reviews=[] REV- fallback,
  reviews=" , " no fallback, self-review excluded, lowercase rev- covers,
  stages({}/None) is None, malformed count is None.

Archive (2 rows appended, archive_report --check rc 0):
- under_review uncapped (live 4, strip Review 0/3): cap-meaning decision
  for Ravi/Hadi, owner SYS-UNDER-REVIEW-CAP registered scheduled.
- Padded list entry does not cover; composite build+review does: no live
  shape either way, padded fails toward awaiting. Dropped with reason.

Named limits stand: throughput awaiting_review is a different metric,
unchanged; roles/test_roles_fix.py LIVE-5 failure pre-existing, owner
SYS-ROLES-FIX-LIVE5-TEMPLATES scheduled.
