# SYS-REDOCHAIN-DECIDE-THREE — evidence

Decisions recorded on the latest entry of each capped chain; no chain
entry launched. Census command, from OPS
`python3 ~/workspace/projects/section-zero-blender/work/sys-redochain-decide-three/census.py`
logs census-before.log (before), census.log (after), census-rerun.log
(re-run, diff-empty against census.log).

Before: capped chains 3 (CHUNK-MAP, RQ-FLAMENCO-TRIAL,
SKILL-CHECKS-IN-SKILLS), each with shortcuts 2 and latest_decision
False. After: capped chains 0, latest_decision True on CHUNK-MAP-3
(held), RQ-FLAMENCO-TRIAL-3 (held) and SKILL-CHECKS-IN-SKILLS-2
(done). Judged chain members 8; every other job in the register is
named unjudged in the census because it is in none of the three
chains. Source job count grows between the two census runs as
sibling jobs and the fresh review register; the chain readings are
the claim.

Decisions (full text on the entries in jobs.json):

- CHUNK-MAP-3, rescope_decision: launch only at the Unit five turn
  per its existing hold. The entry binds every hand override to the
  footage it was measured on and deletes the superseded parity
  filter and raise, removing the cause REV-CHUNK-MAP and
  REV-CHUNK-MAP-2 named (overrides keyed by unit and beat only,
  applied unconditionally on new footage). A failed review means
  redesign of chunk derivation with no hand-override table, never
  another patch round.
- RQ-FLAMENCO-TRIAL-3, rescope_decision: trigger-only, not launched.
  The queue is unbuilt and the single-machine slot order works; the
  entry runs only if a second machine joins or the slot queue grows
  past its hold trigger, and then as a build checked against the
  live register schema and every loop path. Cause cited from
  REV-RQ-FLAMENCO-TRIAL and REV-RQ-FLAMENCO-TRIAL-2: a spec written
  against an imagined schema and loop, patched defect by defect.
- SKILL-CHECKS-IN-SKILLS-2, redesign_decision: chain closed, the
  redesign already executed as SKILL-COMMANDS-RUNNER-2 (done, right
  way). Cause cited from REV-SKILL-CHECKS-IN-SKILLS and
  REV-SKILL-CHECKS-IN-SKILLS-2: hand-edited claims about live code
  with runs self-reported as prose, checked on changed lines only;
  the runner stores real runs in a file instead.

Named limit: decision content is free text; the register gate proves
a decision rides the latest entry, and the fresh review judges
whether each cited cause matches its reviews. The two held entries
keep their holds; recording a decision licences a future launch
under its stated trigger, it does not launch anything.
