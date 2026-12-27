# SYS-FIX-TURN-LEGACY-VERDICT-2 — redo of the shortcut verdict

Must-fix (REV-SYS-FIX-TURN-LEGACY-VERDICT): fix-turn candidate gate was
substring `"right" in method_verdict`; 4 live shortcut-prose verdicts
containing "right" counted as verified fixes. Fix: gate on the module's
single classifier `_verdict_class(j.get("method_verdict")) == "right"`
(OPS `throughput.py`, one condition + comment; diff vs `pre/` confined
to that and the new test cells in `test_throughput_first_round.py`).

## Known-bad first
From OPS `python3 /home/hatch/workspace/projects/section-zero-blender/work/sys-fix-turn-legacy-verdict-2/probe.py`
before the fix: `before.log`, PROBE FAIL, 8 FAIL lines — shortcut-with-
right, mixed (x2 spellings), not-right-way (x2), list/dict verdict shapes
all counted, and the 4 live jobs verbatim (records + reviewers from
jobs.json) counted n=4 med=19.4. Wide live window fix_n=33.

## After
Same command after the fix: `after.log`, PROBE PASS — right-way/right/
right-way/case variants counted (turn 30.0); shortcut, shortcut-with-
right, mixed, not-right-way, legacy, unsure, empty, None, int, bool,
list, dict verdicts are not candidates (n=0, not in fix_turn_excluded:
exclusion stays for right-way candidates whose verdict is a backfill).
Live 4 not counted; wide window fix_n=29 med=12.0 (33-4, exactly the
four); round-1 live window unchanged: fix_n=0, excluded [RD-AUDIO].
Rerun right before code-done diffed against `after.log`: `rerun.log`.

## Census
From OPS `python3 /home/hatch/workspace/projects/section-zero-blender/work/sys-fix-turn-legacy-verdict-2/census.py`
log `census.log`: verdict_class over live method_verdicts right/shortcut/
None as printed there; each of the 4 jobs class=shortcut with
substring-right True.

## Consumers (direct at nice 15, each under 1 s, no cpulock queue)
From OPS `python3 test_throughput_first_round.py` log
`test_throughput_first_round.log`: ALL PASS (includes the new verdict-
spelling cells and every round-1 cell).
From OPS `python3 test_throughput.py` log `test_throughput.log`:
ALL PASS (1014 checks).
From OPS `python3 roles/test_roles.py` log `test_roles.log`: 248/248 PASS.

## Named limits (rule-12 form)
- Starts-with-right prose that later mentions "shortcut" counts as
  right: that is `_verdict_class` semantics, shared with first-round
  counting (single source, rule 8), probed in probe.py. Live census:
  no live verdict starts with "right" and contains "shortcut"
  (checked Dec 26 in this job), so no a/b/c today; dropped with reason
  — changing the classifier is a first-round-counting change, out of
  this job's boundary.
- Round-1 named limits unchanged (legacy marker read, mixed batch
  strictens/reports, catalogue not run for a metric classifier;
  accepted in REV-SYS-FIX-TURN-LEGACY-VERDICT).
