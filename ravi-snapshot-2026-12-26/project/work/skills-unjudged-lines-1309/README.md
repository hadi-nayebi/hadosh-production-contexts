# SKILLS-UNJUDGED-LINES-1309

Judged every unjudged skill line so the skills table passes again.
Evidence beside this file: `census.py`/`census.log`/`census.json`,
`judge.py`/`judge.log`, `probe.py`/`probe.log`, `counts.log`,
`table-before.log`, `table-after.log`, `table-rerun.log` (rerun diff-empty).

## What was wrong

`table-before.log` prints PROBLEMS (8): seven worker_research lesson
lines added by the scene-data, view-layer, custom-props, vertex-group,
UV, particle and colour-attribute audit reviews, and the rewritten
worker_build rule line on refusing or building every declared thing.
Each adding job owed its judgment; none was written. A ninth line
(the physics audit review lesson) landed during this job and is judged
in the same set.

## Method

- Census first (`census.py`): every problem item with full text, cited
  job ids checked against the live register. Every line was read before
  judging; each cites a register job whose status and verdict were read.
- Known-bad first (`probe.py`, temp copies, live files untouched):
  KNOWN-BAD PASS — a round-1 default reason and a reason reused across
  items are refused by name by the table; a line citing a job id absent
  from the register is refused by name by the judge script, so a judgment
  written without reading the line's source cannot be emitted.
- Judgments: `judgments total 9` in
  `skills-audit/round2/judgments/skills-unjudged-lines-1309.jsonl`
  (`judge.log`, `counts.log`), each class right way with an item-specific
  reason (cited job, its register state, the line's own opening words);
  reason reuse max 1. No line needed another class: each states a
  measured lesson or a current rule, none contradicts drafts per chunk,
  the lanes, story order or the pipeline freeze. No skill wording was
  edited.

## Result

From OPS `python3 skills-audit/table.py` exits 0 (`table-after.log`):
pre 816 items judged, live-new 342, no PROBLEMS line; rerun diff-empty
(`table-rerun.log`). problems before 8, problems after 0 (`counts.log`).

## Named limits

- Judging checks a line against its cited job's register state and current
  rules; it does not re-derive every number inside a lesson line (those
  were bound at their own jobs' code-done). A wrong number inside a cited
  lesson would pass here; its owner is that lesson's job/review, not this
  sweep.
- New skill lines added after this run are unjudged again by design; the
  table names them and the adding job owes the judgment.
