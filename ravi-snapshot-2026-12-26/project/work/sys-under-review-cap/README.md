# SYS-UNDER-REVIEW-CAP — counting/reporting only, cap decision Hadi's

Task asked to decide with Ravi/Hadi whether under-review counts toward
the review cap or total WIP, then implement. Per Ravi's brief the cap
meaning is Hadi's decision: **not decided here, no cap invented.**

## Known-bad first (before.log)
Fixture awaiting 0, under 4 (one bundle review): stages correct, but
`UNDER_REVIEW_CAP` absent, panel showed Review 0/3 with under-review
as a bare count, drift WIP findings []. Nothing named the missing cap
or whose decision it is.

## Change (report-tier only; freeze held; pins/manifests/delivery untouched)
- `focus.UNDER_REVIEW_CAP = None` + `UNDER_REVIEW_DECISION`
  ("WAITING ON HADI: whether under-review counts toward the review
  cap, total WIP, or its own cap").
- `focus.wip_stage_report(reg)` one source: stage ids, counts,
  review_column (awaiting+under), total_started, caps
  (in_progress 6, awaiting_review 3, under_review None), decision.
  `focus.under_review_count(reg)` mirrors awaiting_review_count.
- `constraint_panel.stages` reads the report (adds under_review_cap,
  review_column, total_started); strip always shows
  "Under review N (no cap set)" including N=0.
- `drift_check.r_wip` + `constraint_panel.diag`: note only when
  under-review exceeds REVIEW_CAP, explicitly "used only as a
  reference; no under-review cap is set", order = WAITING ON HADI +
  no action required. Never DO NOW, never a launch gate
  (review_gate_binds still reads awaiting only).
- New `test_under_review_cap.py` classified report-tier same job
  (kit/ci.py CHECKS+TIERS, CI-TIERS.md row). One worker_ops lesson.

## Proof (heavy under cpulock)
- from OPS `python3 test_under_review_cap.py` ALL PASS (probe.log;
  re-run probe-rerun.log identical except live census moving:
  under 1 [U3-REBIND-C02-BEAD] -> 0). Enumeration awaiting x under
  0..5: counts/review_column/total/caps exact, drift note iff
  under>3, awaiting finding iff awaiting>3, panel/strip/diag agree,
  gate unchanged. Hostile None/jobs-dict/entry-42/jobs-missing
  refuse by name ("wip register..."), count None.
- Consumers (consumers.log): from OPS `python3 test_drift.py`
  22 rules/44 cases ALL PASS; `python3 test_constraint.py` 22/22;
  `python3 test_focus.py` ALL PASS.
- from PROJ `python3 kit/test_ci_tiers.py` (tiers.log): all pass
  except T12 live discovery naming sibling
  `ops/test_archive_report.py` unclassified (parallel
  SYS-ARCHIVE-GAP-SOURCE-DEC26 work, not this job; this job's test
  is classified, T8 table=TIERS 81 rows PASS).
- from OPS `python3 jobsdb.py check` rc 0, OK 1279 jobs, only
  pre-existing residue named.

## Named limits
- The >3 note threshold is a reporting reference, not a cap; if
  Hadi decides a cap, UNDER_REVIEW_CAP + gate/order land then.
- No known-bad catalogue run: no new classifier/gate built; counts
  derive from wip_stages, already enumerated by
  SYS-AUDITOR-WIP-UNDER-REVIEW; hostile shapes covered above.
- Live census moves minute to minute; fixture enumeration is proof.
