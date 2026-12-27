# REV-U4-ORIGIN-GRID-PULSE-AUDIT

Verdict: right way. No must-fix.

Critical list covered, on the real product:
- Re-ran known-bad and audit (cpulock, scratch CSV): both logs and
  grids.csv diff-empty against builder evidence.
- Census: keys 1516 unique = tray 62 + speed core 54 + near-miss 24
  + non-grid 1376; judged 116, named unjudged 1400, overlaps empty,
  no member outside the dump keys. Reviewer census (census.log):
  synonym count_outside 5 named; parallel keys outside core none;
  radial keys 4, all core; grid keys outside judged/near none.
- Findings re-derived/spot-checked from dump: Principal measure
  f76-1801 (EARLY-67f vs B037 f143, cross-checked story-order
  audit), spindle/inlay f58-1325 vs plane to f1801, pulses
  f154-207/f463-515, tray grid f1-93 squash basis in run.log,
  slant 0 both grids; slant_deg plant rotated 2 deg reads 2.0000,
  identity/squash read 0.
- Glow: all 18 Speed-grid Glow channels identical series,
  nchange 104 each (reviewer-measured), so CONTRAST-DRIFT-104f
  stands; principal/history/spindle change counts as printed.
- Tray/core drawn alpha 1.0 throughout, basis/origin finite
  (reviewer-measured), so tray PASS stands.
- Decisions (1)-(7) verified in U4-GEN-INPUTS task text;
  depends_on includes U4-ORIGIN-GRID-PULSE-AUDIT.
- Known-bad plants flagged by name; locked Unit 3 C1 grid PASS
  f1-842 slant 0.0000, ring members drawn 0 named.
- Named limits accepted on builder evidence: shader dissolve/
  material alpha not in dump, word-level pulse timing unjudged,
  EMPTY rigs excluded from visible spans, grid-arrow geometry
  other audit's scope.

Archive (3, lesson folded into worker_research same hour):
1. glow() measures first of 18 channels while printing channels=18;
   live all 18 identical, verdict unchanged.
2. Tray judge inputs hardcoded finite/glow/alpha; live measured
   clean by reviewer, no tray glow channel exists.
3. Extra variants Parallel to speed / Radial light.002 / size#2
   synonym-named unjudged, not refused; live count outside judged
   families 0, task allows named near-miss.
