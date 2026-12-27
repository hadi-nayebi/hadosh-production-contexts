# SYS-PROSE-COUNT-DRIFT-3 — invalidate-then-weaken refused

Dec 26 2026. Redo of SYS-PROSE-COUNT-DRIFT-2 (review shortcut:
strength monotonicity judged only while the previous record
revalidated against the mutable prose/log files, so editing the
prose, deleting a log or staling an exemption first let a
recorded files record be emptied to claim none or lose
entries; live on U4-NAMING-EMPHASIS-AUDIT).

## Known-bad first

from PROJ `python3 work/sys-prose-count-drift-3/probe.py` with
the jobsdb dir pointed at pre/ (probe-before.log): PROBE PASS
24 FAIL 19 — every invalidate-then-weaken shape accepted
(prose edited unbound, log deleted, exemption stale, prose
deleted; files-to-none, entry drop, record removed), plus
files-empty/files-nonlist/none+files to none, invalid none
removed, and the live naming-audit record to none.

## Fix

OPS jobsdb.py prose gate: strength judged on the recorded
shape (`_prose_record_shape`), never current validity. A
recorded files-form record stays files-form and keeps its
declared entries, matched by declared cwd+path first, then
file identity (`_prose_entries_gone`); a recorded claim-none
may strengthen to files or be repaired, never removed or
turned bogus. An unchanged currently-invalid record passes
unrelated edits and repair of an invalid record stays
allowed; validity monotonicity still refuses invalidating a
record that currently revalidates. Diff pre/ vs live confined
to the prose gate (comment, shape/entry helpers, strength
branch) plus the gate test and the worker_build prose
paragraph.

## Proof

- Probe after (probe.log, re-run diff-empty): PROBE PASS 43
  FAIL 0 — all invalidation routes refuse weakening, repair
  and unchanged edits accept, recorded-shape edges, duplicate
  and malformed entries, identical-copy swap refused, live
  naming-audit files-to-none refused and unchanged accepted.
- Gate test from OPS `python3 test_prose_count_evidence.py`
  (test.log): enumeration cells 68, catalogue mutants: 94,
  ALL PASS, with invalidate-then-weaken cells added.
- Consumers pass: code-done, spelling and census gate suites
  (consumer logs beside this file).
- Census from PROJ
  `python3 work/sys-prose-count-drift-3/census.py`
  (census.log): source_count 16, judged_count 16,
  named_unjudged_count 0, records invalid 1
  (U4-NAMING-EMPHASIS-AUDIT, the live shape; its record now
  cannot be emptied, only repaired).

## Named limits

Within a kept entry, log-swap and exemption-addition remain
accepted (earlier-round archive disposition, unchanged): strength
protects the recorded shape and its declared entries, not
the binding inside an entry; a false claim-none attestation
is review's catch, as before. A prose file renamed before
the register edit cannot prove identity from the recorded
path, so replacing its entry refuses by name; adding the
renamed entry beside the recorded one is the repair. No
live input reaches either limit beyond the census above:
every live record is files-form and judged.
