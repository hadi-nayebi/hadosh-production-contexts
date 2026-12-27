# REV-SYS-VOICE-CATCHUP-NOTE-2 — verdict: right way

Critical list covered:
- Diff vs pre/ confined to OPS drift_check.py (parse_t huge-int refusal,
  _outage_t docstring) and test_drift.py (every-field table). Nothing in
  front of Blender/delivery.
- Builder probe re-run diff-empty (probe-rerun.log): PROBE PASS 36/36 —
  huge-int ±10**400, inf, -inf, nan, bool on start/end/catchup.t/
  covers_start/covers_end each named malformed + reply fires (2 findings),
  never a raise; catalogue mutants=121, nonfinite_mutants=15 over the
  epoch-number record; outside-outage reply still fires; covered windows
  still covered.
- test_drift re-run under cpulock diff-empty: 22 rules, 44 cases, ALL PASS.
- Reviewer unseen plants (plants.py/plants.log): '1e400' exponent string,
  '+1798293300' signed epoch string, list time, dict catchup.t, False end,
  'Infinity' covers_end all named malformed + reply fires; huge-int chat
  reply t fires without raising.
- Live census (census.py/census.log): 15 outage time fields, all ISO
  strings, count_outside: 0.

Archive (1 row): chat reply t = inf raises OverflowError in clock()
(plants.log 7/8). No live input reaches it: chat-scan t is 15/15 ISO
strings from the clerk db scan, nonfinite 0; outage-record fields (this
job's scope) are all named. Lesson folded into the worker_build
REV-SYS-VOICE-CATCHUP-NOTE line same hour. Named limits accepted on
builder evidence (spoken content not judged; recording stays Ravi's act).
