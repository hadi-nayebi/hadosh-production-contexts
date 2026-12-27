# REV-SYS-UNDER-REVIEW-CAP — verdict right way

No must-fix. Counting/reporting only; no cap invented for Hadi.

## Critical list covered
- Derived re-runs under cpulock identical in substance to builder:
  from OPS `python3 test_under_review_cap.py` ALL PASS
  (probe-rerun.log; live census moved: under 1
  [SYS-UNDER-REVIEW-CAP] at re-run). Consumers
  (consumers-rerun.log): from OPS `python3 test_drift.py`
  22 rules/44 cases ALL PASS, `python3 test_constraint.py`
  22/22, `python3 test_focus.py` ALL PASS. From PROJ
  `python3 kit/test_ci_tiers.py` ALL PASS (tiers-rerun.log;
  builder's T12 sibling failure gone — parallel job classified
  its test meanwhile; this job's test report-tier in ci.py
  CHECKS+TIERS and CI-TIERS.md row, verified by grep).
- Diff vs builder `pre/` confined to focus.py
  (UNDER_REVIEW_CAP=None, UNDER_REVIEW_DECISION,
  wip_stage_report, under_review_count), constraint_panel.py
  (stages reads report, strip always "Under review N (no cap
  set)", diag sev-1 note), drift_check.py r_wip note.
  Report-tier, freeze held, no Blender, pins/manifests/
  delivery untouched. worker_ops lesson present.
- No invented cap/gate/order: cap is None; drift note
  severity "note", order WAITING ON HADI + no action
  required, never DO NOW; diag change same; review_gate_binds
  reads awaiting only; grep shows review_column/total_started/
  under_review_cap consumed only by constraint_panel reporting,
  no launch path.
- Own plants (plants.py/log, ALL PASS): boundary under=3 no
  note, under=4 note; awaiting 4 + under 4 keeps awaiting
  DO NOW and under note with review column total 8; gate
  awaiting-only; hostile reg list/str, entry None/list, jobs
  tuple refuse by name ("wip register...") and count None;
  panel malformed/empty -> None stages, never zero counts
  (fail-closed, pre-existing); diag boundary 3 vs 4; live
  total_started == len(wip_jobs) (8 at plant run, under 2),
  cap None, decision names Hadi.
- jobsdb check rc 0, OK 1282 jobs, only pre-existing residue.

## Archive
None. Builder's named limits accepted on their evidence
(>3 threshold is a reporting reference, gate/order land if
Hadi sets a cap; no known-bad catalogue because no new
classifier/gate — counts derive from already-enumerated
wip_stages, hostile shapes covered).
