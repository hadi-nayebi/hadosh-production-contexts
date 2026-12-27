# REV-SYS-FIX-TURN-LEGACY-VERDICT-2 — verdict: right way

No must-fix. Critical list (classifier/verdict reader + register metric)
covered on the real product: live `throughput.py`, live `jobs.json`,
builder probe/census/consumers re-run from OPS at nice 15 (each sub-second,
no cpulock queue). Logs beside this file: probe-rerun.log,
census-rerun.log, round1-probe-rerun.log, round1-census-rerun.log,
plants.py/log, test_*.log.

## Covered
- Gate is the single classifier: diff vs builder `pre/` confined to
  `throughput.py` one condition + comment
  (`_verdict_class(j.get("method_verdict")) != "right"`, line 287) and
  the new spelling cells in `test_throughput_first_round.py`. No
  substring test remains in the fix-turn path (grep: `_verdict_class`
  at 187/220/229/287 only).
- Known-bad first stands: before.log PROBE FAIL, 8 FAILs — shortcut-
  with-right, mixed x2, not-right-way x2, list/dict shapes counted;
  the 4 live jobs counted n=4 med=19.4; wide fix_n=33.
- Derived re-runs: probe re-run byte-identical to after.log and
  rerun.log (diff empty): right/right-way/case variants counted
  turn 30.0; shortcut, shortcut-with-right, mixed, not-right-way,
  legacy, unsure, empty/None/int/bool/list/dict not candidates
  (n=0, excl=[]). Live 4 not counted, each class=shortcut.
  Census re-run identical except register growth (jobs 1320 -> 1325;
  verdict_class right 546 / shortcut 298 / None 6 at review time):
  4 jobs class shortcut substring-right True; 05:39-07:39 Dec 26
  fix_n 0 med None excluded [RD-AUDIO]; wide fix_n 29 med 12.0
  (33-4, exactly the four).
- Round-1 proofs still green: round-1 probe re-run diff-empty vs its
  after.log; round-1 census diff only register growth (reviewed_by
  str:review 438 -> 442, new legacy-marker job ids are this job
  family's own names); RD-AUDIO excluded+named unchanged.
- Consumers re-run ALL PASS, diffs vs builder logs empty except
  test_roles tmp paths: test_throughput_first_round.py,
  test_throughput.py (1014 checks), roles/test_roles.py (248/248).
- Own plants (plants.py, ALL PASS) beyond the builder's cells:
  unseen spellings/shapes — padded/case RIGHT WAY counted;
  Shortcut-with-right, mixed-without-shortcut, wrong-then-right,
  notright, xright, NaN, bytes, dict-key, nested list, 0, False
  not candidates, no crash; interaction — right verdict + legacy
  reviewer excluded+named, right + 24h+1s excluded+named,
  right + exactly 24h counted.
- Live census (plants.log): all 852 method_verdicts are str;
  starts-with-right containing "shortcut": 0; right-prefix first
  tokens only `right` (542) and `right-way` (4); the 6 class-None
  verdicts are pro / n/a / mixed (per job) / not-reviewed-legacy x2,
  none a verified fix being missed.

## Named limits accepted, not re-archived
Builder's rule-12 limits accepted on the evidence above:
starts-with-right prose mentioning "shortcut" counts as right
(`_verdict_class` semantics shared with first-round counting; live
census 0 such verdicts, so no a/b/c today; changing the classifier
is out of this job's boundary). Reviewer plants `rightway` /
`rightly done` also count under the same starts-with-right semantics;
live first-token census shows neither spelling exists, same limit,
same disposition. Round-1 limits unchanged (accepted in
REV-SYS-FIX-TURN-LEGACY-VERDICT).

Archive: none. No finding outside the accepted named limits.
