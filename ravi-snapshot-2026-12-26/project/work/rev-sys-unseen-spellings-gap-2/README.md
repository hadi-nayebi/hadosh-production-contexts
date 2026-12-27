# REV-SYS-UNSEEN-SPELLINGS-GAP-2 — verdict: shortcut

One must-fix; the gate itself is right way. Redo scope is exactly
the must-fix.

## Must-fix (c: feeds wrong data into a later step; b: worker_build rule 9)

`OPS/test_review_spelling_evidence.py:267` pins the live archive
count: `chk("live rows since baseline = 3", len(since) == 3, ...)`.
The archive grows by design — row 4 (REV-U4-LABEL-STANDARD-AUDIT,
09:39) landed three minutes after code-done — so the builder's own
test is red on live inputs now. Re-run under cpulock
(`test-rerun.log`): FAIL live rows since baseline = 3 (actual 4),
FAILURES: 1, rc 1; every other cell passes, including the new row's
close refusing without evidence. The report-tier CI consumer
(`kit/ci.py` review-spelling-evidence) reads that failure, and the
SYS-PROSE-COUNT-DRIFT builder already had to name it as a
pre-existing failure owned by this job. Birthplace: live-row replay
written as an exact-count pin instead of per-row behaviour.
Redo: derive the expected rows from the archive present (assert at
least the 3 baseline rows and each replayed close refuses), re-run
ALL PASS on the live archive; gate code unchanged. Lesson folded
into worker_build rule 9 same hour.

## Covered right way

- Known-bad replay: probe re-run (`probe-rerun.log`) passes all
  live closes refusing without / census-only / plant-only evidence
  and accepting census+plant and claim-none; diff vs builder
  `probe.log` is register growth only (row 4 added). Before-log:
  PROBE FAIL 6 failures.
- Gate in `OPS/jobsdb.py` `review_spelling_problems`, wired in
  `update()`; diff vs `pre/` confined to the gate + wiring (sibling
  prose-count hunks landed after `pre/`). Inverted grammar, no
  spelling list; absent/malformed refuses by name with template;
  re-type evasion read from before OR after; history untouched.
- Own unseen plants (`plants.py`/`plants.log`, `plants2.log`):
  claim 'None' capital, whitespace reason, none+census, falsy
  record/census/plant, unhashable spelling, float/huge/fragment
  count_outside (1 against log printing 10), directory log, bare
  python3 command, silent-PASS plant result, born-done review,
  verdict rewrite with evidence removed — all refuse by name.
- Census (`census.py`/`census.log`): live type/status spellings
  reading as review/done outside the exact trigger spellings,
  count_outside 0. Builder census re-run diff is growth only
  (rows 10→11, done reviews 481→482, carriers 2→3).
- Baseline: gap-baselines t 2026-12-26T09:36:27-05:00,
  count_at_fix 10; archive --check rc 0, total 11, 1 since fix
  (re-fires at 3) — detector working.
- CI classification report tier in kit/ci.py CHECKS+TIERS +
  CI-TIERS.md same job; worker_review critical list names the
  structured field; jobsdb check OK, residue pre-existing.
- Named limits accepted on builder evidence (false none attestation
  + re-fire detector, one census/plant pair, build-side
  review_verdicts census 4, token-presence binding, free text).

## Archive

2 rows dropped/lesson in review-archive.jsonl: record replacement
weakening (census record replaced by claim-none, or stale under a
rewritten verdict, accepted — lesson in worker_build Lessons);
free-text accepts (FAIL-prefix result, `python3 x` command, extra
key, whole-job deletion) dropped under the named free-text /
register-boundary limits.
