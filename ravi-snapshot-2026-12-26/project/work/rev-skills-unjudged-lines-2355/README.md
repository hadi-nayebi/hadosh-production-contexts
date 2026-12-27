# REV-SKILLS-UNJUDGED-LINES-2355

Verdict: **right way** — no must-fix. Evidence: `census.py`/`census.log`
beside this file, builder evidence `work/skills-unjudged-lines-2355/`.

## Critical list covered

- Real product re-run: from OPS `python3 skills-audit/table.py` at review
  time prints PROBLEMS (2), both lines added after the builder's run
  (worker_research scene-data and viewlayer lessons); builder's
  table-after/table-rerun logs show exit 0, pre 816, live-new 334 at run
  time. New lines unjudged is the builder's named limit, by design.
- Own census (`census.log`): judgments 133, all class right way, all by
  SKILLS-UNJUDGED-LINES-2355, reason reuse max 1, unique reasons 133,
  duplicate skill+sha 0. Reasons citing a job 103, ghost cited 0
  (count_outside 0), cited status in every reason still matches the
  register, openings of all 133 reasons present in live skill text.
  Cited verdicts now: right way 67, shortcut 31, none 5 — lesson lines
  from shortcut jobs judged as lessons, no contradiction found in a
  keyword sweep of census texts for rule-breaking content.
- Original task lines all inside the judged set: AUDIT-U3-METHOD-2,
  KIT-BUILD-NO-CI-GATE-4, SYS-WRANGLER-PARKED-FINAL, DRIVE-SNAPSHOT-HEAVY
  (census rows verified); ghost shorthand ids in 3 lines (U3-58, CI-TIERS,
  U3-REBIND-C01) each beside a real cited job.
- Stale successors: applied.json total 95, last 7 entries are this job's,
  each naming the live successor phrase judged in its judgment file.
- Wording fixes diffed vs pre-edit/: blender_film_atomic_changes draft
  line gained the home phrase; worker_build skill-text-edits line dropped
  "(currently fails; owner ...)". Both single-line diffs as claimed.
- Known-bad re-derived: builder probe.log KNOWN-BAD PASS (default reason,
  reused reason, ghost citation refused by name).
- Unseen plants (mine, temp copy): class spelling "right-way" refused
  (conflicting judgments named), ghost-sha judgment and empty-reason
  judgment each keep table rc 1 with PROBLEMS named; temp copy without
  plants rc 1 only for the 2 post-run lines above.
- Method: reproducible-build verification (re-derive from source, compare)
  and Google eng-practices review looking-for, cited in worker_research /
  worker_review skills; every judgment checked against register + live
  skill text, not sampled.

## Archive

2 rows appended, `archive_report.py --check` rc 0, both dropped:
(1) reasons are one template with citation/status/opening slot fills —
item-specific and unique live, consumer reads class + reason, builder
census holds full line text; (2) 3 judged lines cite shorthand ids absent
from the register beside a real citation — table does not read them.
Named limit accepted on builder evidence (new lines after the run are
unjudged by design; live count 2 at review), not archived again.
