# SYS-UNSEEN-SPELLINGS-GAP-3 — test pin redo

Redo of the round-two job (review shortcut, Dec 26 2026). The gate
in `OPS/jobsdb.py` was judged right way and is unchanged; the only
must-fix was its test pinning the live archive count. The archive
grows by design, so the exact pin went red as new rows landed.

## Known-bad first

From OPS `python3 test_review_spelling_evidence.py` on live inputs
before the fix (`test-before.log`): FAIL live rows since baseline,
live rows 6, FAILURES 1 — the only failure, the gate cells passing.

## Fix (test only)

`OPS/test_review_spelling_evidence.py` derives the expected rows
from the archive present: it prints the live row count, asserts at
least the 3 baseline rows since 08:52:19, and replays every such
row's review close without evidence, each refused by name. A row
whose review job is missing from the register fails by name instead
of crashing. Diff against `pre/` is confined to that test.

## Proof

From OPS `python3 test_review_spelling_evidence.py` (`test.log`,
rerun diff-empty): live rows since baseline: 6, every replayed live
close refused by name, catalogue mutants 114, survivors allowed by
name 21, ALL PASS. From OPS `python3 jobsdb.py check`
(`jobsdb-check.log`): jobsdb OK 1370 jobs, only pre-existing residue
named. Archive check rc 0 (`archive-check.log`); the unseen-spellings
gap line there is owned elsewhere, not this redo.

## Named limits

The replay covers rows present at run time; a future row whose
review close is accepted without evidence would fail this test by
name, which is the detector working. No gate code, film, pins,
manifests, draft or delivery touched.
