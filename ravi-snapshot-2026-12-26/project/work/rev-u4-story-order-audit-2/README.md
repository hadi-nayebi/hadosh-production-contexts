# REV-U4-STORY-ORDER-AUDIT-2 — verdict: shortcut (1 must-fix)

Evidence beside this file: plants.py/log (independent census), known-bad-rerun.log,
probe-rerun.log, rerun.log + regenerated table.csv/rigs.csv/leader-counts.csv
(byte-identical to work/u4-story-order-audit/).

## Must-fix (c — feeds wrong counts to U4-GEN-INPUTS)
`Ink | SPEED.001` and `Ink | SPEED.001#2`, drawn f1305 with the register
cluster (Ink | HISTORY, Ink | SIZE.001, brackets, commas — all EARLY vs
B045 f1324), are assigned to "census Z/speed axis heading" intro 1 PASS:
the heading pattern `^(B036 \| Brass keyline|Ink \| SPEED|SPEED \| enamel)`
is an unanchored prefix and swallows the register's SPEED ink; the
readout-ink exclusion never reaches it. Plants log PLANT lines show the
split. True counts: register EARLY 17 → 19, total EARLY 134 → 136,
PASS 1130 → 1128; README and the U4-GEN-INPUTS consumer text carry the
wrong numbers. Redo scope exactly this: anchor the heading pattern to
the exact heading names (or put register Ink | SPEED.001 in the register
rule ahead of it), regenerate table/counts/README and the U4-GEN-INPUTS
consumer text in the same batch; known-bad: Ink | SPEED.001 is an EARLY
row vs 1324. Lesson written into worker_research census line same hour.

## Covered right way
- Census completeness, independently re-derived from unit4-build/dump
  (plants.log): drawn keys 1356, table rows 1318, rigs 88, drawn minus
  rows minus rigs []; rows not drawn 50 = 45 clear plates + 4 Echo +
  LANGUAGE MODELS sign (FONT basis); rigs all EMPTY in dump types; no
  duplicate rows; census-row spans all match the dump.
- Known-bad first stands: U3 GridZ spindle f98 + Leader galleon f203
  EARLY; redo known-bad Principal measure f76 + Indicator | SIZE f1356
  EARLY rows (absent round 1); probe boundaries at-intro PASS /
  1f-before EARLY / unknown refused by name. Re-runs byte-identical
  (known-bad, probe, full audit table/rigs/leader-counts; run.log
  identical modulo cpulock line).
- EARLY groups recount from table.csv: grid 88 f76–128 vs B037 143
  (Drop warm ×42 f128), photo 12 f682 vs 692, register 17 f1305–1318
  vs 1324 (19 with must-fix), highlights size 5 / history 7 / speed 5
  before words 1363/1415/1469. UNPLACED 54 named (45 clear, 4 Echo,
  5 right-angle marks f172–221). Z f58 inside B036.
- Leader counts unchanged: 11 ranges, f1–16 0 shapes/12 words needed,
  f17–46 0/2 not needed, f574+ words 5→13 needed.
- f1 continuity 778: name census is workshop/tray set; only speedboat
  label parts match story words, inherited at the join.
- U4-GEN-INPUTS consumer text + depends_on updated in the same batch
  (counts wrong only by the must-fix). Named limits accepted on
  rule-12 evidence, not re-archived.

## Archive (2 rows, archive_report --check rc 0)
- Corner extension group f1745 basis fourth-slot not trial-direction:
  PASS either way, consumer does not name them; dropped, redo anchors
  the pattern family.
- 110 never-drawn objects unnamed: drawn-only census is the task scope,
  never on screen; dropped.
Note: check prints SKILL GAP unseen spellings ×4 (owner
SYS-UNSEEN-SPELLINGS-GAP already registered) — this review's must-fix is
that same shape in the builder's patterns.
