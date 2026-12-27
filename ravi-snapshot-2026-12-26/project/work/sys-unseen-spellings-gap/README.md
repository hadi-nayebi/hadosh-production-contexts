# SYS-UNSEEN-SPELLINGS-GAP

Cause, measured (before.log, census-before.log): SKILL GAP
worker_review critical: unseen spellings seen 7 times (dropped 4/job 3),
no baseline. The critical list said only "fails on known-bads, including
unseen spellings" — no procedure, so each review probed the spellings
the builder claimed and the outside ones surfaced as archive rows:
renamed Rim card, method-name allow-list matching any receiver, legacy
regex missing underscore/joined forms, unanchored Corner prefix,
integer+unit and e-notation claim numbers, leading-dot/word/underscore
number forms. Census FAIL before: all 6 procedure elements missing,
no baseline entry.

Fix at source, same job, report-tier only, no Blender/pins/manifests/
draft/delivery:
- worker_review SKILL.md critical list, check/gate/classifier item:
  every claimed spelling/shape enumeration (vocabulary, regex,
  prefix/receiver pattern, extractor, allow/deny list) is probed
  against a live census of the source it claims for spellings outside
  the claimed set — underscore, joined and case variants, longer names
  sharing a prefix, same method name on a wrong receiver, unit-suffix
  and e-notation number forms; reviewer plants at least one unseen
  spelling/shape not in the builder's probes and records the census
  (command + count outside the set) and the plant result in the review
  evidence; no census or no unseen plant = item not covered.
- review-method/gap-baselines.json: baseline for canonical key
  "worker review critical unseen spellings" at
  2026-12-26T08:52:19-05:00, count_at_fix 7, fix_job this job,
  evidence naming the fix. Diff vs pre/: one skill line; baselines
  diff also carries the sibling SYS-RULE1-GAP-REFIRE-2 entry that
  landed during this job (not this job's edit).

Proof (known-bad first: before.log SKILL GAP seen 7; census-before.log
CENSUS FAIL naming the 6 missing procedure elements + no baseline):
- from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-unseen-spellings-gap/census.py`
  CENSUS PASS: 7 archive rows, all 6 procedure elements present,
  baseline bound count_at_fix 7 (census.log; rerun diff-empty).
- from OPS `python3 review-method/archive_report.py --check`
  rc 0, zero SKILL GAP lines, GAP BASELINE unseen spellings total 7,
  0 since source fix (archive-check.log).
- from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-unseen-spellings-gap/probe.py`
  PROBE PASS 6/6 on temp copies: baseline removed re-fires the gap,
  count_at_fix 6 refused by name (BASELINE PROBLEM rc 1), 3 rows
  after the fix re-fire, pre-fix skill census FAILs by name
  (probe.log; rerun diff-empty).
- from OPS `python3 test_archive_report.py`
  FAILURES: none, catalogue mutants 65 (consumers.log, cpulock).
- from OPS `python3 jobsdb.py check` OK, only pre-existing residue named.

Named limits (rule 12 form): (1) A baseline + skill procedure cannot
prove reviewer behaviour changed; 3 new unseen-spellings rows after
08:52 re-fire the gap, which is the proof either way (probe mutant 3).
Consumer is the process reviewer reading gap lines; nothing gates
Blender/drafts/delivery, so must-fix a/b/c absent. Disposition:
dropped-with-reason, owner is the re-fire signal. (2) The edited skill
line is unjudged in skills-audit judgments until
SKILLS-UNJUDGED-LINES-2355 (already the named owner); no new command
span was added. Disposition: that owner job.
