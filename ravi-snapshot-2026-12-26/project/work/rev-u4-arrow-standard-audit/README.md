# REV-U4-ARROW-STANDARD-AUDIT verdict: shortcut

1 must-fix group. Evidence beside this file: known-bad-rerun.log,
run-rerun.log, pairs.csv/census.csv (scratch re-run), plants.log,
census.log.

## Covered right way

- Known-bad re-run from scratch copy diff-empty: old small head
  0.077/0.018 FAIL-SMALL-HEAD, flat head/shaft FAIL-FLAT-IN-3D, NaN
  refused by name, kit reference 0.154/0.124/0.018 PASS, classify
  plants refused — through classify+judge together.
- Audit re-run diff-empty (pairs.csv/census.csv byte-identical):
  keys 1516, broad 84, rows 84, difference 0; pairs 19, PASS 15,
  FAIL-SMALL-HEAD 4; every pair ROUND/ROUND, no flat arrow in
  computer space; boat arrows kit proportion ratio 8.56; register
  size/speed 6.40 FAIL, history 8.27; B045 size/speed 7.25 FAIL;
  speed axis 12.00. Kit constants verified in kit/arrows.py
  (HEAD_LEN_PER_SHAFT_D 8.5, base 0.80, needs_upgrade line x0.9).
- Decisions (1)-(5) landed in U4-GEN-INPUTS task text; depends_on
  includes the audit.

## Must-fix (c — wrong/incomplete data downstream)

`B045 | Highlight.001` (history highlight rod, parent B045 | history,
dims 0.024 x 1.903, drawn f1405-1438, census.log) is classified
"shaft" and counted in census judged 78, but pairs() never pairs it:
no pair row, no verdict, no name in README or consumer. Its siblings
size (f1348-1387) and speed (f1454-1520) highlights each carry an
arrowhead and a FAIL decision; history carries none and is unnamed,
so the GEN builder deciding B045 from U4-GEN-INPUTS (2) sees
size/speed only and can carry a headless history highlight unnamed —
the trio inconsistency this audit exists to surface. Birthplace:
pairs() hand-lists the non-boat pairs and nothing asserts every
classified head/shaft is paired or named-unpaired; plant
Arrowhead.099 classifies head and pairs() silently drops it
(plants.log), B045 | Highlight.003 classifies shaft likewise.

Redo scope: completeness assert over classified heads/shafts (paired
or named-unpaired with reason, extra member refused/named by plant
through classify+pairs+judge); judge or name the history highlight
rod and add its decision to U4-GEN-INPUTS (2); correct census judged
count to what was actually judged. Lesson folded into
worker_research census line same hour.

## Archive

2 rows, archive --check rc 0: judge() ignores head_base (needle-head
plant base 0.01 PASS; live base/len 0.75-0.94, history 0.94 PASS vs
kit 0.80, consumer rebuild-trio decision covers; lesson folded);
synonym census outside broad = 5 (Indicator SIZE/HISTORY/SPEED/
FOURTH rods + pencil tip) unnamed in this audit (dashed-line audit
named indicators near-miss; no head, verdicts unchanged; lesson
folded). Named limits accepted (local dims, world basis ratio,
screen px camera scope, overlap shrink not separated); reference is
kit constants, not measured locked Unit 3, but boat pairs measure
exactly kit dims live, conclusions unchanged.
