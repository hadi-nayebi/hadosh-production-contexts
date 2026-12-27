# REV-SYS-RULE1-GAP-REFIRE-2 — verdict: shortcut

1 must-fix group (3 shapes), all consequence (c): unbound or
fragment-bound claim numbers still enter code-done, and unvalidated
hostile evidence still enters a recorded record. Redo scope is
exactly this group. Plants: from PROJ
`python3 work/rev-sys-rule1-gap-refire-2/plants.py`
plants.log PLANTS FAIL 4 failures, through jobsdb.update on a temp
register. Live census (263 derived claims at review start, 267 by
the recount): dimension NxN 4 claims (DAILY-U3-C3/C4/C5,
DAILY-U3-C6-CHUNK), slash-unit 1 (U4-ASSEMBLY-DRYRUN-PLAN
0.74s/f), time N:N 7, version a.b.c 0, comma thousands 0,
upper-E 0, e-plus 0, fps 0.

Must-fix:
1. Dimension extracts nothing: claim 'still 1280x720' enters
   code-done over an empty log (plant FAIL ok=True;
   _claim_numbers('still 1280x720') == []). Same shape as round
   1's integer+unit must-fix, live in 4 claims. The builder census
   put dimension tokens in its residual 'other tokens' bucket
   (159 tokens) and never inspected them for number shapes, so
   "spellings enumerated from the live census" is incomplete.
2. Slash-unit fragment-binds: claim 'render est 0.74s/f' passes
   over a log printing only 'wall 0.74s' (plant FAIL ok=True).
   Live in 1 claim.
3. Strengthening validates new derived entries only: appending a
   silent-PASS hostile entry, or a wrong-shape (string) hostile
   entry, to an already-invalid recorded record is accepted
   (plants FAIL ok=True). Controls: the same appends to a valid
   record refuse (weakening into invalid), bound derived repair
   on an invalid record passes, new derived entry with directory
   log refuses by name. Same silent-skip family as redo group 3,
   one entry kind over.

Redo: dimension and slash-unit as one token each in extractor and
log boundary (bind only on printed form; honest printed forms
pass); census residual bucket inspected for number-bearing tokens
so the enumeration is complete over live claims; strengthening
validates every new entry kind (derived and hostile) whatever the
recorded record state. Known-bad first: these plants FAIL 4.
Lesson written into worker_build Lessons (REV-SYS-RULE1-GAP-REFIRE
line) same hour.

Covered right way:
- Known-bad first stands: round-1 reviewer plants before.log
  PLANTS FAIL 8; my re-run plants-rerun.log diff-empty vs
  after.log PLANTS PASS 0. Builder probe re-run probe-rerun.log
  diff-empty vs probe.log PROBE PASS 0.
- One token grammar for the enumerated spellings: integer/decimal
  + optional e-notation + optional unit suffix; 842f, 775.7s,
  40%, 2e-6, 5.83e-05 bind only on printed form; hash fragments
  and identifier digits unextracted. My unseen plants beyond the
  builder set: 2E-6, 1e+5, 30fps, 775.7S fragment forms all
  refuse by name.
- Strengthening derived entries: missing/wrong-shape/directory
  log refuses by name on invalid and valid records; bound repair
  passes.
- Baseline census-bound same job: gap-baselines.json worker build
  rule 1 t 08:51:40 EST count_at_fix 13 fix_job
  SYS-RULE1-GAP-REFIRE-2; archive --check rc 0, rule 1 total 13,
  0 since fix (re-run at review).
- Consumers re-run green: test_code_done_evidence.py FAILURES
  none; catalogue CATALOGUE PASS mutants 125 allowed survivors
  31; jobsdb check OK 1339 jobs, only pre-existing residue.
- Diff vs pre/ confined to jobsdb.py, test_code_done_evidence.py,
  gap-baselines.json (rule 1 baseline; unseen-spellings baseline
  added by its own job), worker_build SKILL.md gate sentence.
  No film, pins, manifests, draft, delivery, Blender.
- Named limits accepted on rule-12 evidence (.74, underscore,
  word numbers, hex, sign-blind, add-record route owner
  SYS-CODEDONE-ADD-RECORD-BIND, ordinal/respelled stricten).

Archive (dropped, census in plants.log INFO lines): version
4.3.2 binds on 4.3 and comma 1,479 on 1+479 (0 live claims each);
time 06:27 binds on both fragments printed (7 live, basis-like,
adjacency is the accepted token-presence limit); +21.2px
sign-blind, same dropped shape as -24.6px.
