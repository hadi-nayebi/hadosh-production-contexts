# SKILLS-UNJUDGED-LINES-1339

Scope: `table.py` printed PROBLEMS (3) — three worker_research lesson
lines citing REV-U4-PALETTE-BRUSH-AUDIT, REV-U4-MASK-TRACKING-AUDIT and
REV-U4-WORKSPACE-SCREEN-AUDIT. During the job two worker_ops process-review
lines landed and the workspace line grew a redo clause, so those were
judged in the same set: judgments total 6. Each line was read against its
cited job in the register and current rules; no skill wording edited.

Known-bad first, PASS (`probe.log`): on temp copies, the round-1 default
reason and a reason reused on 3 items are refused by name by table.py; a
line citing a job id absent from the register is refused by name by
judge.py, so a judgment written without reading the line's source cannot
be emitted.

Judgments: 6 written to
`skills-audit/round2/judgments/skills-unjudged-lines-1339.jsonl`, all class
right way, item-specific reasons, reason reuse max 2 (the workspace line
judged before and after its redo clause landed) (`judge.log`,
`judge2.log`, `judge3.log`, `counts.log`). Census: census source_count 6
judged_count 6 named_unjudged_count 0 (`census-all.log`, `counts.log`).

Result: from OPS `python3 skills-audit/table.py` exits 0 — pre 816,
live-new 356, no PROBLEMS; problems before 3, problems after 0; rerun
diff-empty (`table-before.log`, `table-after.log`, `table-rerun.log`).

Named limits: judging checks the line against its cited job's register
state and current rules, not every number inside the lesson (bound at
that lesson's own code-done); new skill lines after this run are
unjudged again by design, owed by the adding job.
