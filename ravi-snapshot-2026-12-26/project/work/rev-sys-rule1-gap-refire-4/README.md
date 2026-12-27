# REV-SYS-RULE1-GAP-REFIRE-4 — verdict: right way

No must-fix. The re-scoped redesign closes the class: no number
shapes are enumerated, every maximal digit-bearing token binds
whole, and the only way out is the named hash/identifier/path
exemption list proven against the live census. An unlisted shape
binds (stricten), so the three-round failure mode — enumerate,
miss one, fragment-bind — cannot recur by construction.

## Critical list covered

- Known-bad first stands: probe-before.log PROBE FAIL 43;
  before-rev-sys-rule1-gap-refire-3.log PLANTS FAIL 4 (1280X720,
  1280x720x30, 1/2, 16:9). My re-runs: builder probe diff-empty
  vs probe.log (PROBE PASS 0 failures); reviewer plants rounds
  1–2 diff-empty vs after-*.log, round 3 diff is register growth
  only (live derived claims 278 → 287), all PLANTS PASS 0.
- Census re-run: derived claims 287, digit tokens 996, bound 762,
  exempt hash 33 / identifier 195 / path 6, residual tokens 0 —
  diff vs census.log is register growth only (one new exempt
  identifier U3-COMPARE-HARDEN-2, a genuine job id). Every
  distinct exempt token printed; all genuine names.
- Own unseen plants (plants.py/plants.log, rerun diff-empty):
  en-dash range, ×, pipe, semicolon, triple fraction, clock,
  dotdot triple, 1E+5, underscore thousands, $42, word42word,
  percent range, superscript, Arabic-Indic digits, parenthesised
  and comma-tailed fractions — all refuse over a fragment-only
  log and pass printed whole; bare 42 / 42/35 / 42.0 refuse
  inside larger log tokens (42nd, x42, _42, 42_1, 42%, -42,
  142/35, 42/35/36, 42.0.1).
- Exemption-abuse census (plants.log): shapes that read as names
  (test_total_42, counts/42.json, sha42, unit42, total/f42,
  C42/C43, abcdef12...34, f1-9999) — live census of each shape
  holds only genuine names (test_rules_0155; Unit2/float64/mp4/
  python3/rc0; C5/C6, u3/c04; e6ecc3aa...4901; f-range frame
  spans) or none. This is the builder's named limit
  (identifier-shaped counts exempt by design, census evidence,
  dropped-with-reason) — accepted on that evidence, not
  re-archived.
- Baseline census-bound same job: worker build rule 1
  t 2026-12-26T09:19:52-05:00, count_at_fix 15, fix_job
  SYS-RULE1-GAP-REFIRE-4; archive --check rc 0, rule 1 total 15,
  0 since fix. Other SKILL GAP lines (prose count drift,
  unseen spellings) have owners elsewhere, not this job.
- Consumers: test_code_done_evidence.py re-run under cpulock
  FAILURES: none, diff-empty vs builder log. Diff vs pre/
  confined to jobsdb.py token grammar, test, gap-baselines.json,
  worker_build gate sentence, plus sibling
  SYS-CODEDONE-COPIED-RECORD-BIND edits named in the README.

Named limits accepted on rule-12 evidence (token-presence-not-
proof; identifier-shaped counts; unlisted names stricten; spaced
fragments; add-record owner SYS-CODEDONE-ADD-RECORD-BIND).

Archive: no new rows. Ravi closes and refills.
