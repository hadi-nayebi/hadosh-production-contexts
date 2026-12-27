# SYS-ARCHIVE-GAP-BASELINE-DEC26B

Cause, measured (before.log): three repeat_keys firing SKILL GAP with no
source-fix baseline at 175 archive items -- worker_build rule 1 x8
(dropped 5/job 2/lesson 1), checked copy vs live source x3 (dropped 2/job 1),
worker_review critical: boundary value x3 (dropped 3). The all-time count
only rises, so each window re-ordered the same fix; SYS-ARCHIVE-GAP-SOURCE-DEC26
baselined only fail-closed-by-name and named-limit. Census of the rows:
rule 1 rows are derived-number/command-form defects, latest 07:55 Dec 26
(README placeholder path + derived command narrower than its log);
checked-copy rows are two hook-prompt copies read instead of the live hook
definition plus one chunk-copy hunk; boundary rows all fail closed or still
report (float boundary strictness, future-dated dailies, card edge class C),
none loosens or hides.

Fix at source, same job, report-tier only, no Blender/pins/manifests/delivery:
- worker_build rule 1: evidence README commands obey code_done form, one
  derived entry per command, log is that command's output alone; combined
  log gets an entry per command or a named stored script. Rule 11 dry-run
  template placeholder replaced with a real command form. (The jobsdb
  code_done gate already refuses placeholder/elision commands at code-done.)
- worker_build rule 8: a check reading a copy proves nothing about the live
  source; read live where a script can reach it, else the copy carries a
  must-match note naming the live source and review diffs live vs copy
  verbatim; reconciling copies preserves single-copy hunks or fails loudly.
- worker_build rule 4: every limit/threshold/class boundary probed at the
  boundary value, one step inside and outside (float neighbours), plus the
  no-previous case; direction stated -- only-strictens/reports is archive
  with a live census, loosens/hides/passes is must-fix.
- review-method/gap-baselines.json: census-bound baselines for the three
  keys at 2026-12-26T08:06:28-05:00, count_at_fix 8/3/3, fix_job this job,
  evidence naming each fix above. Diff vs pre/ confined to the four skill
  lines and the three baseline entries.

Proof (known-bad first: before.log three SKILL GAP lines; census.py run
after the skill fixes but before baselines printed CENSUS FAIL rc 1,
fix-without-baseline does not close the gap):
- from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-archive-gap-baseline-dec26b/census.py`
  CENSUS PASS: 3 keys x {source fix in worker_build, baseline bound at
  census} (census.log).
- from OPS `python3 review-method/archive_report.py --check`
  rc 0, zero SKILL GAP lines, three new GAP BASELINE lines total 8/3/3,
  0 since source fix (after.log).
- from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-archive-gap-baseline-dec26b/probe.py`
  PROBE PASS 8/8 on temp copies: removing each baseline re-fires its gap,
  count_at_fix off by one refused by name (BASELINE PROBLEM, rc 1),
  non-object baseline entry refused by name, 3 rows after the fix re-fire
  the gap (probe.log).
- from OPS `python3 test_archive_report.py`
  FAILURES: none, known-bad catalogue 65 mutants (consumers.log, cpulock).
- from OPS `python3 jobsdb.py check` OK (pre-existing residue named only).

Named limits (rule 12 form): (1) A baseline cannot prove the skill lines
changed behaviour; 3 new rows of a key after 08:06 re-fire its gap, which
is the proof either way. Consumer is the process reviewer reading gap
lines; no code parses them, nothing gates Blender/drafts/delivery, so
must-fix a/b/c absent. (2) Skill-line edits are unjudged in
skills-audit judgments until SKILLS-UNJUDGED-LINES-2355 (already the named
owner of the table.py failure); these four lines join that queue, no new
command span except rule 11's dry-run form already present in rule 1.
Disposition: dropped-with-reason for both; owner is the baseline re-fire
signal and SKILLS-UNJUDGED-LINES-2355 respectively.
