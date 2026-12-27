# SYS-VOICE-CATCHUP-NOTE-2

Redo of SYS-VOICE-CATCHUP-NOTE (review shortcut, Dec 26 2026): a huge-int
time in an outage record raised OverflowError out of the VOICE rule; the
record was not named malformed and outside-outage replies went unjudged
that run. Birthplace: the catalogue justification claimed nonfinite_value
not applicable ("no numeric fields") while the time fields accept epoch
numbers.

Fix (OPS drift_check.py, diff vs pre/ confined to it and test_drift.py):
parse_t refuses a huge int by returning no time; _outage_t docstring
records that time fields are numeric fields. Every time field
(start/end/catchup.t/covers_start/covers_end) with huge-int, inf, -inf,
nan or bool is a named malformed finding and the reply still fires.

Proof, from PROJ `python3 work/sys-voice-catchup-note-2/probe.py`:
probe-before.log FAIL 25/36 (huge-int raised on every field);
probe.log PROBE PASS 36/36, catalogue mutants=121 with
nonfinite_mutants=15 over an epoch-number record (nonfinite_value and
bool_fraction_as_int now mutate real numeric sites; fractional-epoch
survivors allowed by name, True refused); probe-rerun.log diff-empty.
From OPS `python3 test_drift.py`: test-drift.log 22 rules, 44 cases,
ALL PASS (table now probes huge-int/non-finite/bool on every field).
consumers.log: round-1 probe still PASS 29/29, live census VOICE
findings 0.

Named limits: catch-up spoken content not judged (round-1 limit,
unchanged); recording the outage and filling catchup stays Ravi's act.
No Blender, film, pins or delivery touched.
