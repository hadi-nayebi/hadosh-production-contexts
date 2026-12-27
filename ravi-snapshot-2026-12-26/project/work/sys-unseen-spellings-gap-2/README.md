# SYS-UNSEEN-SPELLINGS-GAP-2 — structural redo

Round 1 (`SYS-UNSEEN-SPELLINGS-GAP`, right way 08:56 Dec 26) put the
census + unseen-plant procedure in the worker_review critical list.
The gap re-fired at 3 since the 08:52:19 baseline: archive rows
201/202 (`REV-SYS-RULE1-GAP-REFIRE-2`, 08:56:22) and 205
(`REV-SYS-RULE1-GAP-REFIRE-3`, 09:06:00) are unseen-spelling
findings from reviews that closed with a spelling/shape claim and no
structured census + plant record. Prose alone did not stop it;
skill-line-only was named shortcut in the task.

## Fix (structural, at the register write edge)

`OPS/jobsdb.py`: `review_spelling_problems` gate in `update()`.
Detecting a "spelling/shape claim" in review prose would be a
spelling list (worker_build rule 5), so the grammar is inverted
like the code_done gate: **every** review close (entering done) and
every verdict write (`method_verdict`/`review_verdicts` added or
changed) must carry `spelling_shape_evidence` on the review job:

- `{"claim": "<claimed enumeration>", "census": {"command", "cwd"
  OPS|PROJ, "count_outside" int >= 0 printed as a token in its log,
  "log" existing file}, "unseen_plant": {"spelling", "outcome"
  refused_by_name|flagged|accepted_finding|outside_boundary,
  "result"}}`, or
- `{"claim": "none", "reason": "<why no spelling/shape enumeration
  was claimed>"}` (census/plant recorded beside "none" refuses as
  contradictory).

Absent/malformed refuses by name with the template. Transition
based: already-done reviews are history and pass unrelated edits; a
valid recorded record is monotonic (removal/invalidation refuses);
review-ness read from before OR after job (re-type evasion covered
both ways). Register-status rule only; nothing in front of Blender,
draft or delivery.

Also: worker_review critical list now names the structured field
where reviewers read it; new test
`OPS/test_review_spelling_evidence.py` classified report tier in
`kit/ci.py` CHECKS + TIERS + `kit/CI-TIERS.md` in the same job;
consumer fixtures that write review verdicts
(`test_verdict_per_job.py`, `test_verdict_rereview.py`,
`test_code_done_review_entry.py`) stamp the claim-none declaration
like they already stamp started/kind.

## Known-bad first

From OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-unseen-spellings-gap-2/probe.py`
replays the two live reviews' closes (3 archive rows) on a temp
register through `jobsdb.update`: before the fix all closes without
evidence, census-only and plant-only were accepted (`probe-before.log`,
PROBE FAIL 6 failures); after, refused by name, census+plant and
claim-none controls accept (`probe.log`, PROBE PASS 0 failures;
rerun diff-empty).

## Census and baseline

From OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-unseen-spellings-gap-2/census.py`
(`census.log`): unseen-spellings rows total 10, since baseline 3;
done reviews 481, with spelling_shape_evidence 2 (live reviewers
already closing through the gate during this job);
review_verdicts carriers review 148 / build 4.

Baseline in the same job: `review-method/gap-baselines.json`
"worker review critical unseen spellings" t 2026-12-26T09:36:27-05:00,
count_at_fix 10, fix_job SYS-UNSEEN-SPELLINGS-GAP-2.
From OPS `python3 review-method/archive_report.py --check`
(`archive-check.log`): rc 0, unseen spellings total 10, 0 since
source fix. Other SKILL GAP lines in that output are owned
elsewhere (prose count drift; census near-miss objects unnamed —
Ravi to own).

## Tests

From OPS `python3 test_review_spelling_evidence.py` (`test.log`):
enumeration 25 cells (transition x evidence), non-closing
transitions, weakening, record shapes, live-row replay, known-bad
catalogue 114 mutants, 21 survivors allowed by name (free-text
claim/command/spelling/result mutations are equivalent records;
gate binds structure + census count to log), ALL PASS.

Consumers under cpulock (`consumers.log`): test_review_spelling_
evidence, test_code_done_evidence, test_code_done_review_entry,
test_verdict_per_job, test_verdict_rereview, test_archive_report,
kit/test_ci_tiers — all rc=0. `jobsdb check` OK (pre-existing
residue named, unchanged). Skill render policy live problems none;
skills-audit table PROBLEMS pre-existing (owner
SKILLS-UNJUDGED-LINES-2355; edited worker_review L27 was already
unjudged before this job).

## Named limits (rule 12 form)

- False claim "none": the gate cannot read review prose for a
  hidden spelling claim without a spelling list. Census: the
  declaration is an explicit structured attestation on the review
  job, auditable by the next review/archive row, unlike the silent
  skip round 1 allowed. No must-fix a/b/c today: a false "none"
  feeds no wrong data downstream by itself, and 3 new archive rows
  re-fire the gap against the new baseline. Disposition: accepted,
  re-fire is the detector.
- One census + one plant per record: a review with several claimed
  enumerations records the strongest census/plant pair; the rest
  live in its evidence README. Census: no live review carries the
  field yet beyond the 2 closed during this job, neither needed a
  list shape. Disposition: dropped-with-reason; a list shape can be
  added when a live review needs it, refused by name until then.
- review_verdicts on non-review jobs (census: build 4, all
  target-side historical records) do not trigger the gate; they are
  not a review closing. A job that was a review before the edit
  still triggers (re-type covered). Disposition: dropped-with-
  reason on that census.
- Census count binding is token-presence in the log (same limit as
  code_done derived binding): count_outside printed for another
  reason would bind. Reviewer re-run of the census command is the
  proof. Disposition: accepted, same as rule-1 gate.
- Free-text content (claim, command path, plant spelling/result) is
  reviewer-judged; catalogue survivors named in the test.
  Disposition: accepted on that evidence.
