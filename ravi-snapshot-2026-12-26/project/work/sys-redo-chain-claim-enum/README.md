# SYS-REDO-CHAIN-CLAIM-ENUM

Report-tier only. Ops test file only; no production code, pins,
manifests, delivery or Blender touched. Pipeline freeze held.

## The named defect and the decision

Registered Dec 26 04:0x: `test_redo_chain.py` claim enumeration
failed on build+review REV- cells (registration/launch refused,
drift not capped, want allowed), 153 PASS / 1 FAIL at registration.

Decision, at the source: **build+review must not register/launch,
and drift must not cap it.**

- Must not register/launch: exactly one type per job (worker_ops
  lesson: never a composite build+review type); `jobsdb.TYPES` is a
  closed vocabulary (`build, ops, research, publish, review,
  research+build`) with only the one live research+build composite
  grandfathered; verdict copying copies nothing for build+review
  (redo_chain.py docstring), so it can never be a review of another
  job by mechanism. Live census (`census.log`, from OPS
  `python3 -c "import json,collections,jobsdb; d=json.load(open('jobs.json')); print(len(d['jobs'])); print(dict(collections.Counter(str(j.get('type')) for j in d['jobs']))); print(jobsdb.TYPES); print([j['id'] for j in d['jobs'] if j.get('type')=='build+review'])"`):
  1283 jobs, types build 623 / research 81 / review 466 / ops 102 /
  publish 10 / research+build 1, build+review live [].
- Must not cap in drift: a REV-<base> id is exempt whatever its
  type field says, or copied verdicts double-count the reviewed
  chain. Capping in drift while the registration/launch cap guard
  exempts would be two answers at two enforcement points.
- So the cap predicate already agreed everywhere; the enumeration
  conflated "cap refusal" with "any refusal". The registration/
  launch refusal in build+review cells is the type vocabulary in
  `jobsdb.validate()` (gate order in `jobsdb.update`: code-done
  review-entry, redo cap, ..., long-job, validate), a different
  gate. Fix is in the enumeration: assert CAP refusal ==
  drift capped in every cell, assert cells the cap lets through
  really register/launch, except build+review, which must be
  refused by the vocabulary by name ("not in" TYPES) at both
  points.

## What else was broken when this job ran (measured, before.log)

By 06:39 EST the test was 125 PASS / 29 FAIL lines, not 153/1:
gates that landed after registration broke its fixtures, the same
disease this file already adapts to for the entry/code-done-
evidence/started-kind gates.

- Long-job split-reason gate (05:02): registering/launching with
  no `est_min` refuses by name. Every fixture registration refused,
  including allowed cells and the live U-PREVIEW-MODE-4 cell.
- Code-done review-entry gate (05:46, runs BEFORE the cap):
  build/research entering code-done with no scheduled/running
  review naming it refuses, so defect-3 code-done cells refused
  with the wrong gate's name and allowed cells never passed.
- Held fixture reason "test hold" was under the held gate's
  12-char floor; lengthened to name the blocker.

Fixture fix in `_entry_ready` (the file's existing fixture-duty
home): `est_min` default on unfinished fixture jobs, and on
entering code-done a scheduled fixture review naming the job,
registered in the same edit as a real builder must. No gate
weakened; those gates have their own probes.

## Proof

- Before: from OPS `python3 test_redo_chain.py` rc 1, 125 PASS /
  29 FAIL lines (`before.log` beside this file; heavy run under
  render-slot/cpulock --job SYS-REDO-CHAIN-CLAIM-ENUM).
- After: from OPS `python3 test_redo_chain.py` rc 0, 154 PASS /
  0 FAIL, ALL PASS (`probe.log`; re-run `probe-rerun.log` diffed
  before code-done). Claim enumeration line: 324 cells, cap ==
  cap == drift, build+review refused by type vocabulary only.
  Defect-3 enumeration (7 prev statuses x running/code-done x
  counts 2/3 x note) green, including code-done cells where the
  cap, not the review-entry gate, is the refusing gate.
- Diff confined to `test_redo_chain.py` (`pre/` copy beside this
  file): docstring, fixture duty, `attempt2` cap-specific helper,
  enumeration assertion, held fixture reason. Test already
  classified report-tier in kit/ci.py (`redo-chain`); no new test
  file, no CI classification owed.

## Named limits (rule-12 form)

- Limit: the enumeration proves cap agreement, not that every
  other gate agrees cell-by-cell; build+review vocabulary refusal
  is asserted, other gates are fixture-satisfied. Consumer grep:
  the only consumers of the cap predicate are jobsdb.update
  (registration + launch) and drift_check.r_redo_chain, both
  enumerated here. No must-fix a/b/c: nothing Hadi sees, no rule
  of his broken (the vocabulary refusal enforces his one-type
  rule), no wrong data downstream (a build+review job cannot
  enter the register). Disposition: dropped with this reason.
- Limit: no known-bad catalogue run; no check predicate was built
  or changed (redo_chain.py untouched), the enumeration and its
  malformed-spelling/hostile sections are the hostile proof.
  Disposition: dropped with this reason.
