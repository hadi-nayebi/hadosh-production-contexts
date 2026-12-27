# SYS-ARCHIVE-GAP-BASELINE-DEC26C

Cause, measured (before.log, census-before.log): archive items 326 with
4 SKILL GAP lines and no landed-fix baseline for three of them --
audit judge NaN measured value passes 8 (lesson 8), census near-miss
objects unnamed 8 (dropped 1, lesson 7) beside its baselined variant
'new: census near-miss objects unnamed' total 4, worker_research census
unseen spelling 6 (lesson 6), worker_review critical unseen spellings
7 since the SYS-UNSEEN-SPELLINGS-GAP-2 baseline (total 17; since then lesson 6, dropped 1). Merged census: census near-miss is one gap of 12
(lesson 11, dropped 1), not 8 + 4. Every row of the four keys is
lesson or dropped with live inputs clean in its own finding; the
lessons sat buried in one long worker_research line and each fresh
audit re-made the hole, and the 'new:' prefix split one gap in two.

Fix at source, report-tier only, no Blender/film/pins/delivery:
- review-method/archive_report.py: canon_key strips leading 'new'
  novelty tokens (idempotent, a lone 'new' stays), so variant
  spellings count once and the report names the spellings merged; a
  baseline key still carrying the prefix is non-canonical and named.
  Baseline validation already names a missing/unregistered fix_job,
  empty evidence and a census-mismatched count_at_fix.
- worker_research skill top: audit checklist -- judge() finite/type-
  checks every printed/compared measured value with a NaN/inf/bool/
  string plant per field through classify()+judge() verdicting
  NONFINITE or refusing by name; full-source census universe with
  synonym count_outside and near-miss names untruncated; claimed
  spelling set with live census and one unseen-spelling plant;
  repeat_key reuses the archive spelling, never a 'new:' prefix.
- worker_review step 6: never prefix a repeat_key with 'new:'.
- review-method/gap-baselines.json: census-bound baselines for the
  four keys (count_at_fix 8, 12, 6 and 17, evidence naming the checklist,
  the merged variants and the landed census/spelling gates); the
  prose-count-drift baseline key migrated to its canonical form with
  t/count/fix unchanged. Diff vs pre/ confined to archive_report.py,
  test_archive_report.py, gap-baselines.json and the two skill lines.

Proof (known-bad first: before.log 4 SKILL GAP lines, census split
8 + 4; census-before.log CENSUS FAIL naming the three missing
baselines, the unmerged variant keys and the missing source line):
- from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-archive-gap-baseline-dec26c/census.py`
  CENSUS PASS: archive rows 326, judged rows 43, other rows 283,
  each key baseline bound at its census with 0 since, source marker
  at the skill top, baseline keys 10 all canonical (census.log,
  re-run diff-empty census-rerun.log).
- from OPS `python3 review-method/archive_report.py --check`
  rc 0, zero SKILL GAP lines, census near-miss total 12 with
  spellings merged (after.log).
- from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-archive-gap-baseline-dec26c/probe.py`
  PROBE PASS 10/10 on temp copies: removing the baseline re-fires
  one merged gap, 3 variant rows after the fix re-fire it,
  count_at_fix off by one named, baseline with no fix_job /
  unregistered fix_job / empty evidence / bool count named,
  'new'-prefixed baseline key named non-canonical (probe.log).
- from OPS `python3 test_archive_report.py`
  FAILURES: none, known-bad catalogue 65 mutants (consumers.log,
  cpulock).
- from OPS `python3 jobsdb.py check`
  OK, only pre-existing residue named.

Named limits (rule 12 form): (1) A baseline cannot prove the
checklist changed builder behaviour; 3 new rows of a key after the
baseline re-fire its gap, which is the proof either way. Consumer is
the process reviewer reading gap lines; no code parses them and
nothing gates Blender/drafts/delivery, so must-fix a/b/c absent.
(2) The worker_review unseen-spellings key is re-baselined, not
closed: its gate landed earlier and the 7 rows since are archive-
level reviewer plants (lesson 6, dropped 1, no must-fix escape), so
the signal resets at the checklist landing and re-fires at 3.
(3) Skill-line edits are unjudged in skills-audit judgments until
SKILLS-UNJUDGED-LINES-2355, the already-named owner; these lines
join that queue and name no new command. Disposition:
dropped-with-reason for (1) and (2), owner SKILLS-UNJUDGED-LINES-2355
for (3).
