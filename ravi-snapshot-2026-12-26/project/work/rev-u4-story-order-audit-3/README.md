# REV-U4-STORY-ORDER-AUDIT-3 — verdict: right way

No must-fix. Plants: `plants.py`/`plants.log` (PLANTS PASS),
`known-bad-rerun.log` diff-empty vs builder `known-bad.log`.

Critical list covered:
- Anchored heading pattern `^(B036 \| Brass keyline|Ink \| SPEED(#2)?|SPEED \| enamel)$`
  (audit.py:206); heading rows exactly 4, all f84 PASS.
- Both `Ink | SPEED.001` / `.001#2`: census register members,
  first_drawn 1305, intro 1324, EARLY. Known-bad first stands:
  redo3-before KNOWN-BAD FAIL 2 (both PASS), after KNOWN-BAD PASS,
  re-run by reviewer diff-empty; probe PROBE PASS.
- Counts re-derived: rows 1318, PASS 1128 / EARLY 136 / UNPLACED 54;
  EARLY groups grid 88 (intro 143), viewfinder 12 (692), register 19
  (1324, f1305-1318), highlights 17 (1363/1415/1469).
- Census completeness re-derived from dump (pres/mw, drawn =
  present + basis norm > 1e-3): drawn keys 1356, drawn-rows-rigs
  empty, rigs 88 all EMPTY in dump types, no duplicate rows, every
  row first_drawn matches dump, rows-not-drawn 50 (45 plates +
  4 Echo + sign).
- Swallow probe (round-2 must-fix shape): element-group first_drawn
  clusters >300f apart all explained by per-object intros (cutter
  f566/intro 535, grid light second pass f463, register rig empties,
  right-angle UNPLACED); PASS rows with intro 1 drawn after f300 are
  readout ink (B036 onset f1) and EMPTY rig B046 | Make room only.
- Consumer: U4-GEN-INPUTS task cites -3 census PASS1128 EARLY136,
  register 19, depends_on includes U4-STORY-ORDER-AUDIT-3; no stale
  round-2 counts. Read-only held: no Blender/spec/pins/delivery.

Archive: 1 row — counts derived entry command is prose, not runnable
(counts correct, re-derived by plants); disposition job
SYS-RULE1-GAP-REFIRE-2.
