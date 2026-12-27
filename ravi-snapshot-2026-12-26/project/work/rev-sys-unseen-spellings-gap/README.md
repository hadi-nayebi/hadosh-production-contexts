# REV-SYS-UNSEEN-SPELLINGS-GAP — verdict: right way

Critical list covered:
- Real product read live: worker_review SKILL.md check/gate/classifier item
  now requires every claimed spelling/shape enumeration (vocabulary, regex,
  prefix/receiver pattern, extractor, allow/deny list) probed against a live
  census of its source for spellings outside the claimed set (underscore,
  joined, case variants; longer names sharing a prefix; same method name on
  a wrong receiver; unit-suffix/e-notation number forms); reviewer plants at
  least one unseen spelling/shape not in builder probes and records census
  (command + count outside set) and plant result; no census or no plant =
  item not covered. Diff vs builder pre/: exactly that one skill line (27c27).
- Baseline: gap-baselines.json added key 'worker review critical unseen
  spellings' t 2026-12-26T08:52:19-05:00 count_at_fix 7 fix_job this job;
  only other baselines change vs pre/ is sibling worker build rule 1 entry.
- Known-bad first stands: before.log SKILL GAP seen 7 (dropped 4/job 3);
  census-before.log CENSUS FAIL, 6 procedure elements missing + no baseline;
  my re-run of census.py against pre/ skill: same 6 MISSING, rc 1.
- Derived re-runs diff-empty vs builder logs: census.py CENSUS PASS (7 rows,
  6/6 elements, baseline bound), archive_report.py --check rc 0 zero SKILL
  GAP lines, GAP BASELINE unseen total 7 0 since; probe.py PROBE PASS
  (baseline removed re-fires, count_at_fix 6 refused BASELINE PROBLEM,
  3 rows after fix re-fire, pre-fix skill FAILs); test_archive_report.py
  under cpulock FAILURES none mutants 65, diff-empty ex cpulock line;
  jobsdb check OK 1339 jobs, only pre-existing residue.
- Own census + unseen plants (plants.py/plants.log, per the new procedure):
  census canon(repeat_key) over review-archive.jsonl forms containing
  'unseen': 7 x claimed key, count outside claimed set 0. Plant A singular
  'unseen spelling' x3 after baseline: SKILL GAP fires under its own key.
  Plant B underscore-joined key x3: merges into baselined key, re-fires
  (3 since fix, total 10). Baseline is not a silencer for unseen spellings
  of the key itself.
- Named limits accepted on rule-12 evidence (behaviour proof is the re-fire
  signal, mutant-proven; edited line unjudged owner SKILLS-UNJUDGED-LINES-2355).

Archive (2 rows, dropped):
- probe claim 'PROBE PASS 6 of 6 mutants' vs 7 PASS lines (4 mutants + 3 live
  checks; printed (6/6) hardcoded): prose count, all checks pass, no consumer.
- builder census.py is substring-only: negated procedure line carrying every
  required substring PASSes (plant C): one-off evidence script, no consumer
  runs it after review; live skill text verified by direct read.
