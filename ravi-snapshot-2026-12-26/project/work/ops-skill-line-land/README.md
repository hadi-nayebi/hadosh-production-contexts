# OPS-SKILL-LINE-LAND

Landed the proposed worker_ops wording from the
OPS-AUDITOR-STALE-PICTURE README (its review's archive item owned
landing it) and judged the new line in the same act.
Evidence beside this file: `SKILL.md.before`, `judge.py`/`judge.log`,
`census.py`/`census.log`, `counts.py`/`counts.log`,
`table-known-bad.log`, `table-after.log`, `table-rerun.log`
(rerun diff-empty).

## What landed

One Lessons line in `worker_ops/SKILL.md` (line 35, `judge.log`),
directly after the SYS-MIX-STALE line it extends: lane rules judge
the register at report time, not the auditor snapshot; a refill
landed before delivery never reports; an unreadable live register
is named, never silently clean; non-lane rules keep the one
snapshot. The diff against `SKILL.md.before` is that line only.

## Known-bad first

The line landed before its judgment existed, and the table named
exactly it: problems before 1 (`counts.log`), the single problem
being the new line with no explicit judgment
(`table-known-bad.log`). The judge script also refuses by name if
the cited job or its review is not done right way in the live
register, so the judgment cannot be emitted without reading its
source.

## Judgment

judgments added 1, judgments total 1 (`judge.log`), written to
`skills-audit/round2/judgments/ops-skill-line-land.jsonl`, class
right way, reason naming the cited job, its review, and how the
line scopes against SYS-MIX-STALE. Census: source_count 1,
judged_count 1, named_unjudged_count 0, difference 0
(`census.log`).

## Result

From OPS `python3 skills-audit/table.py` exits 0
(`table-after.log`): live-new 349, no PROBLEMS line; rerun
diff-empty (`table-rerun.log`). problems before 1, problems
after 0 (`counts.log`).

## Named limits

- Judging checks the line against its cited job's register state
  and current rules; the drift_check behaviour itself was proven
  by OPS-AUDITOR-STALE-PICTURE and its review, not re-derived here.
- New skill lines added after this run are unjudged again by
  design; the table names them and the adding job owes the
  judgment in the same act, as here.
