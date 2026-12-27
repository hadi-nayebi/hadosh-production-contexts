# REV-U4-NAMING-EMPHASIS-AUDIT-2 — verdict: right way (Dec 26 2026)

No must-fix. Evidence beside this file: census.py/census.log,
plants.py/plants.log. Builder evidence:
work/u4-naming-emphasis-audit/ (README, audit.py, naming.csv,
members.csv, known-bad/run/rerun/spans logs, pre/ round 1).

Critical list covered:
- Known-bad re-run diff-empty: Fleet-shape EMPHASIS with absent card
  named, still STILL, absent ABSENT, stays-put CONTRADICTS, NaN
  ABSENT nonfinite 40, all through metrics_for+classify+judge;
  locked U3 B027 EMPHASIS objects 15 drawn_in 9.
- Derived re-run to scratch diff-empty (run.log, naming.csv,
  members.csv; builder rerun.log diff-empty vs run.log): rows 36
  EMPHASIS 20 CONTRADICTS 1 STILL 4 ABSENT 4 UNJUDGED 7,
  member_rows 373 EMPHASIS 143 STILL 130 ABSENT 100, nonfinite 0.
  Every naming row's objects count equals its member rows and its
  absent_members list equals its ABSENT members (checked from CSVs).
- Shape members classified: boat census speedboat 17, houseboat 18,
  cutter 25, count_outside 0; reviewer substring census over 1516
  dump keys also count_outside 0 each (census.log). B043 cutter
  EMPHASIS (Fleet | Cutter f983 grow 0.972 pos 0.2813), B044
  houseboat EMPHASIS (Fleet | Houseboat.001 f1176 grow 0.983),
  B043 houseboat STILL objects 18 drawn 12 absent named.
- No aggregation masking: size/history/speed separate rows; B038
  size/history ABSENT and B043 size/history ABSENT, speed STILL
  with Indicator | SPEED absent named; spans re-run diff-empty
  (axes last f93, in-window 0).
- Pin-rise contradiction named: B038 mark CONTRADICTS, Map pin
  z 2.147..2.403 vs "stays put", decision 2 in U4-GEN-INPUTS;
  corrected decisions 4/5 landed there, depends_on includes the
  redo, round-1 decisions superseded in consumer text.
- Two-arrows and mark rows name excluded members in naming.csv.
- Unseen-spelling census + plants (census.log): substring census
  count_outside 0; plants Fleet | Speedboats / Vector | speed_boat /
  Fleet | Houseboat2 classify NONE, cutter-2 / CUTTER#2 /
  houseboat.002 classify. No live member missed.

Archive: 2 rows, archive_report.py --check rc 0 — axis label/rig
near-miss members drawn in-window unnamed (plants.log; axis
verdicts and consumer decisions unchanged) and plural/joined
boat-name plants outside the word-boundary pattern (live
count_outside 0). Both lesson disposition, folded into the
worker_research census line same hour. Named limits accepted on
builder evidence (whole-beat window, parent/scene MOVES, colour
unjudged from dump, abstract UNJUDGED rows).
