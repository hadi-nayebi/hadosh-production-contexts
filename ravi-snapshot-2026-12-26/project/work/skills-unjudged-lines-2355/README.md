# SKILLS-UNJUDGED-LINES-2355

Judged every unjudged skill line so the skills table passes again.
Evidence beside this file: `census.py`/`census.log`/`census.json`,
`judge.py`/`judge.log`, `probe.py`/`probe.log`, `counts.log`,
`table-before.log`, `table-after.log`, `table-rerun.log` (rerun diff-empty),
`pre-edit/` skill copies.

## What was wrong

The job was registered for the original unjudged lines, but by run time
every job since had added skill lines without judgments:
`table-before.log` prints PROBLEMS (140) — unjudged live lines, stale
judgments whose text a later job rewrote, one missing home phrase, one
changed Hadi line with no recorded home. The original lines named in the
task (unit_upgrade method-audit and judge-inputs lines, worker_ops
wrangler-parked and process-review lines, worker_publish Drive lesson)
are all inside the judged set.

## Method

- Census first (`census.py`): every problem item with full text, cited job
  ids checked against the live register. Rows citing a register job were
  judged against that job's status/verdict; rows citing none against their
  dated source in the text. Every line was read before judging.
- Known-bad first (`probe.py`, temp copies, live files untouched):
  KNOWN-BAD PASS — a round-1 default reason and a reason reused across
  items are refused by name by the table; a line citing a job id absent
  from the register is refused by name by the judge script, so a judgment
  written without reading the line's source cannot be emitted.
- Judgments: `judgments total 133` in
  `skills-audit/round2/judgments/skills-unjudged-lines-2355.jsonl`
  (`judge.log`, `counts.log`), each class right way with an item-specific
  reason (cited job, its register state, the line's own opening words);
  reason reuse max 1. No line needed a class other than right way: each
  states a measured lesson or a current rule, none contradicts drafts per
  chunk, the lanes, story order or the pipeline freeze.
- Stale judgments: `applied mine 7` successor records appended to
  `skills-audit/round2/applied.json`, each naming the live successor phrase
  (the rewritten line, itself judged in the set above).
- Wording fixes where the code/text disagreed, diffed against `pre-edit/`:
  blender_film_atomic_changes draft line now carries the home phrase the
  round-1 record requires, beside the existing changed-chunk phrase;
  worker_build skill-text-edits line no longer says the table currently
  fails. Both edited lines are judged in the set. (worker_research also
  differs from its pre-edit copy: a sibling job's camera-data lesson landed
  during this job and is judged in the set too.)

## Result

From OPS `python3 skills-audit/table.py` exits 0 (`table-after.log`):
pre 816 items judged, live-new 334, no PROBLEMS line; rerun diff-empty
(`table-rerun.log`). problems before 140, problems after 0 (`counts.log`).

## Named limits

- Judging checks a line against its cited job's register state and current
  rules; it does not re-derive every number inside a lesson line (those
  were bound at their own jobs' code-done). A wrong number inside a cited
  lesson would pass here; its owner is that lesson's job/review, not this
  sweep. No must-fix a/b/c: nothing viewer-facing, no rule broken by the
  judgment record itself, downstream consumer (the table) reads class +
  reason only.
- New skill lines added after this run are unjudged again by design; the
  table names them and the adding job owes the judgment (worker_build
  skill-text-edits line).
