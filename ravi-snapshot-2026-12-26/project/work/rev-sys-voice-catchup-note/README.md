# REV-SYS-VOICE-CATCHUP-NOTE verdict: shortcut

1 must-fix. Evidence beside this file: plants.py/plants.log, census.py/census.log,
probe-rerun.log, test-drift-rerun.log.

## Must-fix (c — wrong data downstream; claim_proof "malformed named" false)

A huge-int time (10**400, valid JSON) in `start` or `catchup.t` raises
OverflowError out of r_voice (plants.log): _outage_t -> parse_t float(v)
uncaught. The record is not named malformed; the whole VOICE rule dies for
that run, so outside-outage text-only replies are unjudged too (run() turns
it into a generic RULE-ERROR, per_rule r_voice counts no VOICE findings).
Birthplace: catalogue allow_not_applicable nonfinite_value justified "no
numeric fields", but the time fields accept epoch numbers. Redo scope:
_outage_t refuses huge-int/non-finite numeric times by name (named malformed
finding, reply still fires); probe huge-int on every time field
(start/end/catchup.t/covers_start/covers_end); correct the catalogue
justification. Lesson folded into worker_build Lessons same hour.

## Covered right way

- Diff pre/ vs live confined to drift_check.py (_voice_outages, r_voice,
  context load), test_drift.py outage table, voice-outages.json, worker_ops
  lesson. Nothing in front of Blender/delivery.
- Builder probe re-run diff-empty: PROBE PASS 29/29, catalogue mutants=101;
  probe-before covered replies fired, outside-outage fired.
- test_drift re-run under cpulock: 22 rules, 44 cases, ALL PASS.
- Live census re-run: records 3, with catchup 2, without 1, live VOICE
  findings 3, all in the open 09:52 outage; covered windows silent.
  Seeded truthfully: windows/catch-up times match register voice_cause,
  both catchup mp3 paths exist (census.log).
- Plants refused/fired by name: inf end, 12-digit epoch string, disclosed
  1/'true', .opus/.MP3/.mp3.exe paths, whitespace/unhashable id, falsy
  catchup 0/'', items tuple. (Epoch-float plant window was my arithmetic
  error, outside the reply; not a finding.)

## Archive (1 row, lesson)

Future-dated catchup t (2030) over a year-wide window covers, and catchup
t equal to the reply covers: the record is Ravi's attestation (builder named
content-not-judged limit; disclosed/window equally attestable, no live input
— census all ISO, catchup t after window). Folded into worker_ops
voice-outage line same hour: fill catchup only when actually sent.
