# U4-C1-COMPARE-TRIAGE-REDO

Must-fixes from REV-U4-C1-COMPARE-TRIAGE, exactly:

- Focus ring.002#2/.003#2 rows 166 (presence 134, matrix 32) relabelled
  SO-1 speed-grid shift duplicates, not OG-4 hub rings, and added to the
  declaration-gap list in work/u4-c1-compare-triage/README.md
  (speed-grid-on-words objects name .002/.003, not the #2 duplicates).
  Presence speed grid 5829, matrix speed grid 5006, hub presence 306,
  hub matrix 168.
- work/u4-c1-compare-triage/table.py: 22 explicit object-set rules
  (kind + named objects; boat shaft/head partitions on axis error),
  exactly-one asserted per row, no catch-all/substring/prefix rules.
  Unseen-family plants 11 of 11 refused by name in table.log.

Class counts unchanged: DECLARED 23669, DEFECT 5433, UNJUDGED 20209,
TOTAL 49311, count_outside 0.

Proof, from PROJ `python3 work/u4-c1-compare-triage/table.py`
(run under render-slot/cpulock --job U4-C1-COMPARE-TRIAGE-REDO),
log work/u4-c1-compare-triage/table.log.

Registered scheduled after whole-unit build U4-GEN-C3:
U4-C1-SPEEDGRID-GEOMETRY-JUDGE, U4-C1-COMPARE-DECLARATIONS,
U4-C1-LOOK-SHEEN-MAP, U4-C1-LEADER-EXIT-1F. Review
REV-U4-C1-COMPARE-TRIAGE-REDO scheduled. No Blender/spec edits.
Backups: table.py.before-redo, README.md.before-redo beside the originals.
