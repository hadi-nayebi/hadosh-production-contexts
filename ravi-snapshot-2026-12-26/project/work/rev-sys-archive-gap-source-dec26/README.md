# REV-SYS-ARCHIVE-GAP-SOURCE-DEC26 — verdict: right way

Critical list covered:
- Derived re-runs under cpulock identical to builder (rerun.log): from OPS
  `python3 test_archive_report.py` ALL PASS, 65 catalogue mutants, FAILURES none;
  from OPS `python3 review-method/archive_report.py --check` rc 0 live, 155 items,
  dead 0, baselines named-limit total 27/0 since, fail-closed total 21/1 since,
  other gaps unchanged (rule 1 x7, checked-copy x3, boundary-value x3, now with
  disposition split); from PROJ `python3 kit/test_ci_tiers.py` ALL PASS,
  archive-report classified report-tier in kit/ci.py CHECKS+TIERS and CI-TIERS.md.
- Independent live census: 155 rows, named-limit 27 all dropped, fail-closed 21
  (14 dropped/6 job/1 lesson; the 21st is the 06:30:44 row after baseline, counted
  since without re-ordering — the mechanism working live). Row 121 dead target
  verified resolved 05:47 with evidence. Consumer grep: no code parses SKILL GAP
  lines in ops/kit (only an old scratch plant), so format change breaks no consumer.
- Diff vs pre/ confined to archive_report.py, gap-baselines.json, worker_build
  rule 12 + self-probe shapes + checklist item 8, worker_review step 6,
  review-method README, new test + CI classification. Report-tier only, nothing
  in front of Blender/drafts/delivery, pins/manifests/delivery untouched.
- Own plants (plants.py/plants.log, temp cwds, 13 cases, 0 failures): future
  baseline suppresses then a new row breaks census by name rc1; row 1s after
  baseline counts since; float/negative/string count_at_fix refused by name;
  padded fix_job named not-in-register; 3 extra t-less rows break census rc1
  (stronger than builder's named limit stated); Z/fractional t + extra field
  accepted with census holding; punctuation-only repeat_key baselines correctly.
- Builder named limits in rule-12 form accepted on that evidence, not re-archived.

Archive (4 rows appended, dropped with reasons): absent-key baseline prints no
line; duplicate JSON baseline keys last-wins; fix_job status not judged
(scheduled accepted, by same-job design); named-limit census "8 rows" is the two
baselined keys' t-less count (archive-wide 18, rows 52-99, all early) — scope
unstated in prose, mechanism verified.
