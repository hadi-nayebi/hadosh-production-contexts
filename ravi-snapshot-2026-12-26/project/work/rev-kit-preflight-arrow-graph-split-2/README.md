# REV-KIT-PREFLIGHT-ARROW-GRAPH-SPLIT-2 — verdict: right way

No must-fix. Evidence beside this file: rerun.log (scratch-copy re-run
of plan.py, diff-empty vs census.log), probes.log, census.log.

Critical list covered:
- Known-bad first: old plan check ACCEPTED layer case unassigned
  (known-bad-before.log); new check refuses by name unassigned /
  dropped / owner-outside-plan / named-twice, plus round-1 plants and
  bool/negative est_min, non-string boundary (census.log).
- Census re-run diff-empty: enum problems 253 assigned 253, modules
  14, probes missing 3, sub-jobs 6; owned FAIL cases 4 assigned 4,
  each named with owners; live layers 15, FAILURE_MODES 15,
  PROBES 12, hard-coded count 12.
- Register matches plan exactly (probes.log): all six sub-jobs
  scheduled, est/task/claim_proof equal to PLAN incl. extended
  KIT-PREFLIGHT-PROBES-ROWS owning the layer case (derive count from
  FAILURE_MODES, never hard-coded); every sub-job reaches LOCK-U3
  transitively, none launched (freeze held); remainder est 15,
  depends_on/split_into unchanged, equal to the six.
- Unseen plants (probes.log): underscore case name, owners bare
  string/None, lowercase/int owner, non-dict entry, empty case name
  all refused by name. Census (census.log): case-like tokens in
  register tasks count_outside 17, none an owned-case spelling
  variant reaching the checker.

Archive: 2 rows — duplicate owner in owners list accepted (owner
still a real sub-job, no consumer miscounts); SPLIT-2 claim_proof
known_bad copied from round 1 (names the over-atomic case, not the
layer case; gates read presence, review judged truth, task text is
exact). Named limit accepted: future fifth case enters OWNED_CASES
when registered.
