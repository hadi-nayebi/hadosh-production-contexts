---
id: HOLDREL-0105
family: PRODUCTION
stage: report
status: done
owner: ravi
updated: "2026-12-20 01:05 EST"
attempts: 1
target_file: plans/core/jobs/production_holds.py
---

done 01:05 HOLDREL-0105

Stale both-lead hold-release rule removed (Hadi 2026-12-20 00:44 old style over; Noema stopped 2026-12-19). production_holds.py: a released hold is valid with release_condition plus Ravi in release_agreed_by with non-empty release_evidence, OR a non-empty hadi_ruling recorded in the hold; legacy both-lead records stay readable via the Ravi path; Noema alone never releases; bare flip / no evidence / empty ruling still fail closed. cal_verdict.py release-check aligned (ravi or hadi_ruling). No existing hold released. Tests: production_holds selftest 33/33 (new: ravi+evidence accepted, ravi without evidence refused, hadi_ruling accepted, empty ruling refused, ruling without release_condition refused, noema-alone refused), mint hook 4/4 (harness repaired: sibling modules copied, children: [] fixture, fixture drained before released mint; case 4 now releases ravi-only), cal_verdict selftest 24/24, pipeline.py selftest 63/63, PIPELINE.md regenerated 0 RED GRADUATED NO PRODUCTION.
