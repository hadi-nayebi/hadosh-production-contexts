# REV-OPS-SKILL-LINE-LAND verdict: right way

No must-fix. Evidence beside this file: census.py/census.log,
table-live.log, plant.log.

## Critical list covered
- Real product judged live: diff of builder SKILL.md.before vs live
  worker_ops/SKILL.md is exactly one added line (L35, after the
  SYS-MIX-STALE line it extends); wording scopes against SYS-MIX-STALE
  so the skill does not contradict itself.
- Own census (census.py): landed_lines 1 at [35], judgment_rows 1,
  classes ['right way'], sha 7edcde7a99b1, reason_len 533;
  OPS-AUDITOR-STALE-PICTURE and its review both done right way in the
  live register, as the judgment's reason claims;
  source 1 judged 1 named_unjudged 0 difference 0 count_outside 0.
- Builder counts re-derived: problems before 1, after 0; judgments
  total 1; known-bad log names exactly the landed line
  NO EXPLICIT JUDGMENT before judgment existed.
- table.py re-run live under cpulock (table-live.log): exits 1 with
  PROBLEMS (1) — a worker_research node-group lesson landed after the
  builder's code-done; the builder's line is not among problems. That
  is the builder's named by-design limit; SKILLS-UNJUDGED-LINES-1325
  owns judging it. At code-done table exited 0, live-new 349.
- Unseen plant (mine, temp round2 copy): judgment class 'right-way'
  (joined spelling) refused by name — "class 'right-way' not one of
  ['right way', 'shortcut', 'outdated', 'duplicate'] (no unsure)"
  (plant.log).

## Archive
1 row appended, disposition job SKILLS-UNJUDGED-LINES-1325: table red
again from a line landed after code-done; by-design limit, a/b/c
absent for this job. Pre-existing SKILL GAP lines owned elsewhere.
