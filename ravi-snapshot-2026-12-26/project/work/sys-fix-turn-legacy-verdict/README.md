# SYS-FIX-TURN-LEGACY-VERDICT

Throughput fix turnaround excludes legacy/backfill verdicts and names them
in `fix_turn_excluded`, same honesty form as `first_round_unwindowed`.
Metric only, never a gate. Boundary: throughput fix-turnaround inclusion
only; out of scope verdict copying, first-round counting, Blender/draft
admission. No Blender, no film/pins/delivery touched.

## Cause (known-bad first)

Window 05:39-07:39 EST Dec 26 2026 read `fix_turn_med_min 535.6, fix_n 1`
while first-round right-way was 13/13 and rework 0. The one "fix" was
RD-AUDIO (started Dec 25 22:19 EST, finished 22:29 EST), whose right-way
verdict was backfilled in-window by REV-LEGACY-U3-NO-METHOD-VERDICT
(finished Dec 26 07:14 EST) — 535.6 min after its start. `before.log`
reproduces it live and on the synthetic enumeration (legacy lag 8h50m
counted at 540.0; lag 24h+1s counted; missing reviewer dropped unnamed;
verdict before start counted as -60.0).

## Change (OPS `throughput.py`, diff vs `pre/` confined to this)

A fix candidate (fix/redo video build, right-way verdict landing in the
window) is counted only when its verdict is a verification. Excluded and
named in `fix_turn_excluded` (sorted ids, also named in `line()`):

- reviewer is a legacy-verdict job: LEGACY marker in its id or in the
  verdict fields it wrote (`method_verdict` / `review_verdicts` values).
  No structured field exists live; task text is never read (an own
  review's task can mention a legacy job).
- verdict lands over 24h after the job finished (exactly 24h counts;
  over = strictly over, boundary probed at 24h and 24h+1s).
- reviewer missing (no `reviewed_by`, absent from register, or a hostile
  non-string shape) — excluded and named, never silently dropped.
- verdict before the fix started, or no start recorded — never a
  negative turn in the median.

Shortcut verdicts and out-of-window verdicts are not candidates and are
not named. A present non-review `reviewed_by` keeps the reviewed
SYS-REVIEW-TIMESTAMP-WINDOW behaviour (turn by target finish).

## Proof

- from OPS `python3 /home/hatch/workspace/projects/section-zero-blender/work/sys-fix-turn-legacy-verdict/probe.py`
  — `before.log` PROBE FAIL (live 535.6 n=1, no excluded field);
  `after.log` PROBE PASS, 23 PASS lines: enumeration reviewer
  {own, legacy, missing} x lag {<=24h, >24h}, 24h boundary both sides,
  legacy marker spellings (id upper/lower, method_verdict,
  review_verdicts), hostile reviewed_by shapes, verdict-before-start,
  real fix + RD-AUDIO shape together (median 30.0, RD excluded), live
  window (med None, n=0, excluded [RD-AUDIO]).
- from OPS `python3 /home/hatch/workspace/projects/section-zero-blender/work/sys-fix-turn-legacy-verdict/census.py`
  — `census.log`: reviewed_by shapes {str:review 438, str:None 1};
  legacy-marker jobs are the two not-reviewed-legacy targets, the one
  legacy reviewer REV-LEGACY-U3-NO-METHOD-VERDICT, and this job's id;
  live window line names RD-AUDIO as fix-turn excluded.
- Consumers, each under 5 s direct at nice 15 after a measured ~264 s
  cpulock queue behind U3-COMPARE-HARDEN (wrapper killed, queue not work):
  from OPS `python3 test_throughput_first_round.py` ALL PASS
  (`test-first-round.log`, includes the new fix-turn enumeration + live
  RD-AUDIO case); from OPS `python3 test_throughput.py` ALL PASS
  (1014 checks, `test-throughput.log`); from OPS
  `python3 roles/test_roles.py` 248/248 PASS (`test-roles.log`).

## Named limits (rule-12 form)

- Legacy detection is a marker read (id / verdict fields), not a
  structured field: a future legacy batch that writes no LEGACY marker
  anywhere would count unless its verdict also lands >24h after finish.
  Live census: the one legacy reviewer carries the marker in all three
  places, and the >24h rule catches the long-lag half regardless.
  Must-fix a/b/c absent: metric only, nothing gates on it, excluded ids
  are named either way once either rule fires. Dropped with reason: a
  structured `legacy: true` register field is a register-schema change
  for between units, not this metric job.
- A batch review mixing one legacy marker with real own verdicts excludes
  all its fix candidates (named). Live census: no such mixed reviewer;
  the one marker-carrying reviewer is the legacy batch itself. Direction
  is strictens/reports only (named, never hidden), so archive-form.
- Known-bad catalogue (`known_bad_shapes.assert_all_fail`) not run: this
  is a metric inclusion classifier over register records, not a check
  returning pass/fail on an input; the enumeration + hostile shapes in
  `probe.py` are its proof, same form as the first-round counter.
