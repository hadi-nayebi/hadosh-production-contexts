# REV-U4-DRAWN-INVENTORY-AUDIT (Dec 26, 2026)

Verdict: right way, no must-fix. Evidence: census.py/census.log,
known-bad/run re-run logs beside this file.

Critical list covered:
- Known-bad and live re-runs from a scratch copy diff-empty
  (logs identical, inventory.csv byte-identical): never boat/
  lowercase/rig NEVER-DRAWN, 2-frame flash BRIEF, nonfinite/
  string/bool NONFINITE, over-range/negative/drawn-over-pres
  FAIL-COUNT, extra member PASS-CARRY, unknown type near-miss
  judged, mixed duplicate family counted; reference locked
  Unit 3 union keys 1651 PASS-CARRY 1568 NEVER-DRAWN 74 BRIEF 9.
- Census re-derived from inventory.csv: rows 1516, types
  MESH 1022 EMPTY 201 FONT 193 CURVE 98 CAMERA 1 LIGHT 1;
  verdicts PASS-CARRY 1354 NEVER-DRAWN 156 NONFINITE 6 BRIEF 0;
  carry renderable 1166 rig 186 camera 1 light 1; never
  pres_never 45 tiny_absent 111 families 110; drawn-zero 160;
  min drawn positive 8; duplicate families 208 members 1027
  max 81 mixed 0; episodes 0:160 1:1298 2:58. Every row
  re-judged from its own counts, class/family/family_size
  re-derived: mismatch 0.
- Nonfinite rows spot-derived: B001 | LLM#2 and B007 | Google#2
  drawn 1864 pres 1962 nonfinite 98; four Echo duplicates drawn
  0 pres 1962 nonfinite 98. Decisions (1)-(5) verified in
  U4-GEN-INPUTS task text; its depends_on includes the audit.
- Unseen-spelling census: dump types outside the claimed TYPES
  set count_outside 0; unstripped-suffix names 12, all
  "Alternative N.N" real names correctly ungrouped; hash names
  140 and dot-3 names 689 grouped. Reviewer plants the builder
  did not contain: drawn 5 PASS-CARRY / drawn 4 BRIEF boundary,
  never+nonfinite and brief+nonfinite NONFINITE precedence,
  float/None counts NONFINITE, pres/nonfinite over-range
  FAIL-COUNT, lowercase/empty type near-miss classed.

Archive: 3 rows, archive_report.py --check rc 0, lesson folded
into worker_research same hour.
