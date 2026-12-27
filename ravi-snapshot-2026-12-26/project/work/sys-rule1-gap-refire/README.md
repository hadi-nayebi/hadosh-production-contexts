# SYS-RULE1-GAP-REFIRE — code-done

Cause: worker_build rule 1 re-fired 4 times since the 08:06 Dec 26
baseline (rows 08:13, 08:13, 08:22, 08:33) because the jobsdb
code-done gate checked that a derived entry HAS a command and an
existing log, never that the numbers quoted in the claim are printed
in that log. A bucket count, a PASS-line count and wrapper wall times
all entered code-done over logs printing none of them.

Structural fix (not a skill line alone): in OPS `jobsdb.py`,
`code_done_record_problems(rec, bind_numbers=True)` refuses a derived
entry whose claim quotes a standalone number (integer/decimal;
identifier digits like f490/C1 not extracted, basis numbers unbound)
that is not printed as a standalone token in its log, in the printed
form. Binding applies entering code-done/done and to NEW entries
added to a recorded record; recorded entries are history, never
re-judged, monotonicity unchanged. The refusal names the missing
numbers and the fix (store the command that prints the count, or move
the number to basis). worker_build "Code-done evidence gate" states
the rule where builders read it. Baseline recorded same job in
`review-method/gap-baselines.json` (count_at_fix 12, census-bound).

Known-bad first (`probe.py`, verbatim live derived entries):
before.log PROBE FAIL 8 failures — all four live rows accepted.
After: after.log PROBE PASS 0 failures, rerun.log diff-empty.
From PROJ `python3 work/sys-rule1-gap-refire/probe.py`

Census (gate's own functions, history never re-judged):
from PROJ `python3 work/sys-rule1-gap-refire/census.py`
census.log: derived entries 246 unbound claim numbers 102 — the
disease scale the binding now refuses at entry.

Consumers: from OPS `python3 test_code_done_evidence.py`
test-evidence.log FAILURES: none (binding cases added; its good-case
claim itself quoted unbound numbers and now does not; one pre-existing
failure repaired — new-job-created-done fixture lacked finished_at,
refusal named the finished-at gate, not this gate).
From OPS `python3 test_code_done_review_entry.py`
test-review-entry.log ALL PASS. jobsdb check OK, only pre-existing
residue named.

Catalogue: from PROJ `python3 work/sys-rule1-gap-refire/catalogue.py`
catalogue.log CATALOGUE PASS mutants 125 allowed survivors 31
(free-text equivalence and extra keys, each named with reason in
catalogue.py; not-applicable shapes named there too).

Archive: from OPS `python3 review-method/archive_report.py --check`
archive-check.log rc 0; worker_build rule 1 total 12, 0 since source
fix SYS-RULE1-GAP-REFIRE (gap re-fires at 3). The unseen-spellings
SKILL GAP line remains, owner SYS-UNSEEN-SPELLINGS-GAP already
registered, not this job.

Diff vs pre/ confined to jobsdb.py (binding + comment + template),
test_code_done_evidence.py (binding cases + fixture repairs),
gap-baselines.json (rule 1 baseline), worker_build SKILL.md (one
gate-section sentence). No film, pins, manifests, draft, delivery,
Blender.

Named limits (rule 12 form):
- Token presence is binding, not proof: a claim number printed in
  the log for an unrelated reason binds. Consumer: the reviewer
  re-runs each derived command and diffs (worker_review critical
  list), which is the proof; the gate makes the recurring shape —
  a count nobody printed — impossible at entry. Must-fix c absent
  for the bound-but-coincidental case only insofar as review
  re-runs; disposition dropped with that reason.
- Omission quotes no wrong number (row 08:13 pin note naming a
  subset of stale inputs): the gate cannot detect prose omission;
  reviewer pin re-hash covered it in that review. Dropped.
- Numbers in README/report prose outside the code_done claim, and
  derived_none abuse, are outside the register write edge; review
  critical list covers. Research/ops jobs stay ungated (existing
  build-only boundary). Dropped.
- Claim forms the extractor reads strictly: dates/times in a claim
  bind (move them to basis), scientific notation extracts its tail
  digits and refuses unless printed standalone (quote the printed
  decimal form). Both stricten only; no live claim shape loosens.
  Dropped.
