# REDO-SYS-CLERK-FULL-BODIES

Must-fix from REV-SYS-CLERK-FULL-BODIES: `chat_scan.main()` defaulted a
missing/non-list rows container to an empty scan written rc 0
(`{}`, `{"result":{}}`, `{"rows":{}}`), and crashed unnamed on
`{"rows":null}`, `{"result":5}`, top-level `5`. Consumer drift_check
reads an empty chat-scan.json as no replies / no VOICE findings.

Fix (OPS/chat_scan.py only, plus tests): `_rows(d)` accepts exactly a
bare rows list, `{"rows": [...]}`, or `{"result": {"rows": [...]}}`;
every other container refuses by name (`chat rows container ...`) via
RowRefused, so main() returns 1 and writes nothing. Honest empty
`{"rows": []}` still passes. Header docstring states the rule.

Evidence beside this file: `pre/` copies, `before.log` (known-bad on
pre-fix code: 3 shapes rc 0 sentinel overwritten, 3 unnamed crashes),
`proof.log` + `proof-rerun.log` (identical modulo cpulock wait line),
`test-drift.log`, `live-probe.log` (live roles/state/chat-rows.json
container `{"rows": [...]}` accepted rc 0 on a temp copy; live files
untouched).

Derived, re-run right before code-done:
- from OPS `python3 test_chat_scan.py` -> 44 PASS, 0 FAIL (16 new
  container cases: 11 refused by name rc1 writing nothing, 5 honest
  containers accepted; catalogue 66 mutants, binding killed).
- from OPS `python3 test_drift.py` -> 21 rules, 42 cases, ALL PASS.

Named limits: extra sibling keys beside an honest container are
ignored (db result metadata; same allowance as extra row columns);
both `result` and `rows` present judges `result` and fails closed if
it is malformed. 300-char truncation and refusal-leaves-previous-scan
limits from the base job stand.
