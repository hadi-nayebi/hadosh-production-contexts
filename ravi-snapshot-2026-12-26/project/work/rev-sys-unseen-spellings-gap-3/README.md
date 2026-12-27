# REV-SYS-UNSEEN-SPELLINGS-GAP-3 — verdict: right way

Critical list covered:
- Diff `pre/test_review_spelling_evidence.py` vs live OPS test is
  confined to that test: exact pin `len(since) == 3` replaced by
  printed live count + `>= 3` baseline assert, missing review job
  fails by name instead of KeyError. Gate code in jobsdb.py not in
  the diff (pre/ holds only the test).
- Known-bad stands: builder `test-before.log` FAIL live rows 6,
  FAILURES 1, only the pin.
- Re-ran from OPS `python3 test_review_spelling_evidence.py` under
  cpulock (`test-rerun.log`): diff-empty vs builder `test.log`,
  live rows since baseline: 6, every replayed live close refused
  by name, catalogue mutants 114, survivors 21, ALL PASS, rc 0.
- Census (census.log): claimed repeat_key rows since baseline 6,
  count_outside 0 (no variant spellings live). Unseen plant:
  underscore variant `unseen_spellings` row is not selected by the
  test predicate — archived as lesson; gate refuses every close
  without evidence regardless of archive spelling, and
  archive_report canonical merging counts variants, so no consumer
  reads wrong data (a/b/c absent).
- jobsdb check OK (1372 jobs, pre-existing residue only);
  archive_report --check rc 0.

Archive: 1 row, lesson folded into worker_build rule 9 same hour.
Named limit accepted on builder evidence (replay covers rows
present at run time; a future accepted close fails by name).
