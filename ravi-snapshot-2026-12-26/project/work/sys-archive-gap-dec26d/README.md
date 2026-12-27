# SYS-ARCHIVE-GAP-DEC26D — judged-dimensions gate + baselines

Archive residue outran its source fixes: the archive held 431 items
at census time and 10 gap keys were firing, the 9 named in the job
plus `skills table: new line unjudged after sweep` (named limit
below). Baselining while audits keep running only resets the
counter, so the fix is structural first, baselines second.

## Structural fix

`judged_dimensions_problems` in OPS `jobsdb.py`, wired into
`jobsdb.update` after the census gate. A video research AUDIT job
(one scope predicate, shared with the audit-admission gate)
entering code-done, or done skipping code-done, refuses by name
unless a `judged_dimensions` record — on the job or inside
`code_done` — lists every dimension its judge prints, each judged
or named unjudged with a reason and a consumer. Refused by name:
a printed dimension in neither list, empty printed, empty judged,
judged/unjudged outside printed, a dimension in both lists,
padded/duplicate/case-variant/unhashable names, unknown fields,
short reason, padded or missing consumer. A record validates when
first recorded whatever the status; a valid recorded record never
weakens (printed/judged sets only grow, judged to unjudged is
demotion). Scheduled registration stays open; history passes
unrelated edits; never a Blender/draft gate.

Known-bad first: `probe.py` through the real write edge on a temp
register — before, the no-record, neither-list and empty-judged
plants were all accepted (`probe-before.log`); after, all three
refuse by name and both reference shapes pass (`probe.log`,
rerun diff-empty). Permanent test OPS `test_judged_dimensions.py`:
PASS lines, catalogue mutants 109, survivors allowed by name 7,
classified report tier in `kit/ci.py` + `kit/CI-TIERS.md`
(ci-tiers ALL PASS).

Builder-facing rule: worker_research audit checklist item (5)
states the record, identity dimensions, missing-key-never-clean
and unrecorded-fields-by-name; the edited line was judged in the
same act (`skills-audit/round2/judgments/sys-archive-gap-dec26d.jsonl`,
table.py exit 0, no PROBLEMS).

## Baselines

`apply_baselines.py` computed each count from the live archive at
the baseline instant (never typed) and recorded 9 baselines in
`review-method/gap-baselines.json`, archive items 431:
printed dimension never judged 25, unrecorded struct fields 7,
unrecorded fields 6, unseen spelling outside claimed set 11,
identity dimensions unjudged 4, identity dimensions printed never
judged 3, missing key defaults clean 3, census near-miss 15,
judge states unjudged dimensions 3. After: every one of the 9
reads 0 since the source fix and `archive_report.py --check`
reports 0 baseline problems (`archive-check.log`).

Commands (from PROJ):
- `python3 work/sys-archive-gap-dec26d/probe.py` (probe.log)
- `python3 work/sys-archive-gap-dec26d/census.py` (census.log)
- `python3 work/sys-archive-gap-dec26d/apply_baselines.py` (baselines.log)
- `python3 ../../goals/section-zero-blender-film/hidden_files/ops/test_judged_dimensions.py` (test.log)
- from OPS `python3 review-method/archive_report.py --check` (archive-check.log)

## Named limits

- The printed list is an attestation: the gate proves coverage of
  the declared printed set, not that the set equals what judge()
  actually prints. Consumer: the review, which re-derives printed
  dimensions from the judge output; a false printed list is
  explicit and catchable there. Must-fix a/b/c absent for the
  gate itself: no film frame changes, no Hadi rule is decided by
  it, and downstream data gains a declared record instead of
  silence.
- `skills table: new line unjudged after sweep` still fires
  (seen 3): a different job class (skill-line sweeps), no source
  fix in this job, so no baseline recorded for it here.
- `archive_report.py --check` still fails on 1 dead target
  (line 427, SKILLS-UNJUDGED-LINES-1339 done without a resolution
  record), pre-existing and owned by that job's close, not this
  one; baseline problems 0.
- `test_census_evidence.py` live-replay failures on recent
  system jobs' census records are pre-existing and in census code
  this job did not touch; named, not fixed here.
- Renaming an audit job id to a non-AUDIT id in the entering edit
  creates a new register identity no transition gate can see;
  same limit as the sibling gates, review catches it.
