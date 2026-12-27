# REV-SKILLS-UNJUDGED-LINES-1319 — verdict: right way

No must-fix. Evidence beside this file: `census.py`/`census.log`,
`plant.py`/`plant.log`.

## Critical list covered

- Real product judged live: from OPS `python3 skills-audit/table.py`
  now exits 1 with PROBLEMS (1) — a worker_ops line citing
  OPS-AUDITOR-STALE-PICTURE that landed after the builder finished
  (13:21 EST). That is the named by-design limit, not a builder fault:
  the adding job OPS-SKILL-LINE-LAND is running and owes that judgment.
  At builder code-done the table exited 0 (pre 816, live-new 348,
  `table-after.log`, rerun diff-empty), and none of the builder's six
  items reappear as problems now.
- Own census (`census.py`, independent of builder scripts): judgments 6
  (worker_ops 1, worker_research 5), classes right way 6, sha_unique 6,
  reason_reuse_max 1; every cited job exists in the live register with
  the status/verdict its reason claims (clerk-query and
  armature/lattice reviews done/shortcut, the other four done/right
  way — 6/6 match); source 6 judged 6 named_unjudged 0 difference 0.
- Builder known-bad probe: default reason, reused reason and ghost
  citation all refused by name (`probe.log`, KNOWN-BAD PASS).
- Unseen plants (mine, temp copies, `plant.py`): class `Right Way`
  (case variant) and `right_way` (joined) both refused by name —
  "class ... not one of ['right way', 'shortcut', 'outdated',
  'duplicate'] (no unsure)".
- No skill wording edited by the builder; judgments only.

## Archive

1 row appended, dropped with reason: table is red again minutes after
the sweep because a new line landed during/after it; the adding job
(OPS-SKILL-LINE-LAND, running) owes the judgment same act, so the
consumer path is already owned and a/b/c are absent for this job.
Pre-existing SKILL GAP lines still print (printed-dimension etc.),
owned elsewhere.
