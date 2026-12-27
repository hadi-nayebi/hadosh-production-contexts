# REV-U4-STORY-ORDER-AUDIT — verdict: shortcut (1 must-fix)

Evidence beside this file: plants.py/log, plants2.py/log, plants3.py/log
(reviewer census, read-only, cpulock), audit_rerun.py + rerun.log +
table.csv + leader-counts.csv (builder audit re-run on a copy),
known-bad-rerun.log, probe-rerun.log.

## Must-fix (c: feeds wrong data to U4-GEN-INPUTS; a if built from it)
The table is not a census of visible drawn objects. Builder judged
260 inventory element objects + 43 hand-picked extras and claimed the
extras were "visible story objects the inventory element patterns
missed", but the dump census (plants3.log) shows 237 drawn non-EMPTY
objects with first_drawn > 1 never judged, including EARLY members of
the very groups the consumer task enumerates:
- speed grid vs B037 f143: Principal measure x2 f76, B037 | Pivot f79,
  Focus ring.002/.003 (+#2) f98, Porcelain pin.002 f98,
  Drop | warm core/edge x42 f128 (consumer says "38 objects f77-100");
- photo vs B040 f692: Viewfinder corner x8, 02 | enamel, Ink | 02 x2,
  all f682;
- register vs B045 f1324: Bracket x4, Coordinate ink, Ink HISTORY/
  SIZE.001/SPEED.001 and commas x10 at f1305, Corner | Copper rivet
  f1318 (consumer says register+jaws, 3 objects);
- highlights vs words: Indicator | SIZE f1356 vs "size" f1363,
  Indicator | HISTORY f1413 vs f1415, Indicator | SPEED f1462 vs f1469.
Redo scope is exactly this: census every drawn dump object not in the
table (non-EMPTY judged; EMPTY rigs named), assign introduction or
UNPLACED, update table/counts/README and the U4-GEN-INPUTS consumer
text in the same batch. Known-bad for the redo: Principal measure f76
and Indicator | SIZE f1356 must appear as EARLY rows (absent today).
Lesson written into worker_research Lessons same hour.

## Covered right way
- Known-bad first: U3 GridZ spindle f98 + Leader galleon f203 EARLY
  through classify(); re-run byte-identical (known-bad-rerun.log).
  Probe boundaries (at intro PASS, 1f before EARLY, unknown element
  refused by name) re-run identical (probe-rerun.log).
- Derived re-run: audit on a copy under cpulock; run.log, table.csv,
  leader-counts.csv byte-identical to builder's.
- Per-object spans, never aggregate first_drawn: table spans match
  inventory drawn_by_name for all 260 (sign excepted, presence 1-1962
  verified in dump, drawn 0 by FONT basis); Arrowhead judged once as
  Z head f58; rig empties verified type EMPTY in dump.
- EARLY/UNPLACED groups named with frames and words; Z f58 inside
  B036 (onset f1, "pointing straight up from the tray"); register
  word frames 1363/1415/1469 mapped through retime edits.
- Leader counts per frame Fleet/Model shapes vs Word labels:
  f1-16 0/12 needed, f17-46 0/2 not needed, f574+ words 5->13 needed;
  extras spans re-derived from dump, 43/43 match.
- Findings written into U4-GEN-INPUTS task + depends_on same batch
  (counts in that text are the must-fix above).
- Named limits accepted on rule-12 evidence, not re-archived:
  beat-level introductions except register words; material-alpha
  fades not read; sign by presence.

## Archive
1 row dropped (archive_report --check: my row valid; rc 1 on 4 pre-existing dead targets U3-COMPARE-HARDEN + 2 known skill gaps with owners SYS-RULE1-GAP-REFIRE / SYS-UNSEEN-SPELLINGS-GAP): run.log ends "ALL PASS"
while 53 EARLY rows print above it; README/table carry the verdicts
and no consumer reads run.log's last line.
