# SYS-CENSUS-NEARMISS-UNNAMED

SKILL GAP 'new: census near-miss objects unnamed' (archive rows
203/210/211, plus 230 landed during this job): a census whose
universe is keyword-bound leaves assembly members with no keyword
neither classified nor named near-miss. The worker_research skill
line alone re-fired, so the fix is structural at the register
write edge, inverted like the prose/spelling gates: detecting a
census in prose would be a spelling list, so every build/research
job entering code-done (or done skipping code-done) declares
`census_evidence` in jobsdb.py -- claim none with a reason, or
each census naming its full source (every drawn object in the
dump; keyword sets only classify) with source_count =
judged_count + named_unjudged_count, unjudged reasons, and every
count printed whole in its stored log. A keyword universe cannot
satisfy the arithmetic against the full source count; the residue
refuses by name. Recorded censuses records are monotonic in
recorded shape (never weaken to claim none or lose an entry,
whatever the mutable logs now say); re-typing in the entering
edit cannot evade; history passes unrelated edits.

## Known-bad first

from PROJ `python3 work/sys-census-nearmiss-unnamed/probe.py`
before the fix (probe-before.log): keyword universe 139+24 of
1356 drawn accepted, absent record accepted, and the three live
archive jobs entering code-done with no record accepted. After
the fix (probe.log): PROBE PASS 8 FAIL 0 -- keyword universe
refused by name, full universe 66+158 of 224 accepted, claim none
accepted, live jobs refused.

## Proof

from OPS `python3 test_census_evidence.py` (test.log): ALL PASS,
catalogue mutants 120, survivors allowed by name 15. Transition
enumeration, hostile record shapes, weakening including
invalidate-then-weaken, and the live archive rows replayed.
New test classified report tier in kit/ci.py + kit/CI-TIERS.md
in this job; kit/test_ci_tiers.py ALL PASS. Consumer gate suites
updated with the new fixture field and passing:
test_prose_count_evidence.py, test_review_spelling_evidence.py,
test_code_done_evidence.py.

Baseline recorded in review-method/gap-baselines.json in this
job. from OPS `python3 review-method/archive_report.py --check`
(archive-check.log): rc 0, census near-miss total 4, 0 since
source fix; the unseen-spellings SKILL GAP line there is owned
elsewhere.

Skill lines: worker_research census lesson and worker_build
code-done gate section name the structured record.

## Named limits

- Source/command/reasons are attestations review re-derives
  against the dump; the gate binds the arithmetic and the counts
  to the stored log. A builder who records a keyword count as
  source_count under a full-source name makes a false attestation
  the review census catches, the same direction as claim none.
  No consumer reads census_evidence counts downstream today
  (grep: jobsdb gate and its test only), so a/b/c absent for the
  attestation residue; disposition dropped with that reason.
- Other ops suites entering code-done through jobsdb.update
  (test_code_done_review_entry.py, test_estimate_rebase.py,
  test_long_job_split.py, test_redo_chain.py,
  test_started_kind_gate.py, test_timestamp_order_gate.py,
  test_rules_0155.py) were already red on the earlier prose /
  spelling gates before this job (their failure lines name those
  gates, never census); fixture updates for those suites are
  their owners' between-units work, not this boundary. The three
  gate suites this gate composes with were updated and pass.
- Census universes that are not object sets (pauses, segments,
  materials) use the same form with their full source named;
  jobs claiming no census record claim none with a reason.
