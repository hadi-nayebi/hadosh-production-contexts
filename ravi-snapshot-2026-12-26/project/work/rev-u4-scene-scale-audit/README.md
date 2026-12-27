# REV-U4-SCENE-SCALE-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Evidence beside this file: census.py/census.log,
spot.log, known-bad-rerun.log, run-rerun.log, scratch/ (audit copy
+ its scale.csv).

## Critical list covered

- Known-bad and live re-runs from a scratch copy diff-empty (logs +
  scale.csv byte-identical): 2x boat FAIL-SCALE, one-axis card
  FAIL-SCALE-ANISO, NaN/string basis NONFINITE, extra Fleet member
  NAMED-NEW, lowercase fleet/Hull near-miss named, unit-scale
  0.01 FAIL-UNIT-SCALE / absent NAMED-ABSENT; reference u3-gen
  keys 1582, drawn-measured 1120, self-PASS 986 (self-judge scope
  stated; independent evidence is the common-name median).
- Census re-derived from scale.csv: keys 1516 = judged 1168 +
  named unjudged 348 (NEVER-DRAWN 160, RIG 188); families arrow
  68, boat 4, card 40, grid 121, near-miss 43, other 563,
  workshop 677; verdicts PASS 800, FAIL-SCALE 30,
  FAIL-SCALE-ANISO 21, NAMED-NEW 317. Dump pres-never-drawn 45;
  the other 115 NEVER-DRAWN are pres-drawn at basis max
  0.000148 (absence by scale, spot.log).
- Findings spot-derived: workshop judged 648 pass 648 ratio
  exactly 1.000000 min/max; Fleet Speedboat 1.371585 / Houseboat
  1.338798 FAIL, Cutter/Houseboat.001 NAMED-NEW; card judged 27
  pass 15 fail 10 (five Rim/Glaze pairs 0.8211..0.9454, grown
  4 frames each, named limit); arrow heads 16 all NAMED-NEW
  wdim present, head_len_med 0.1540, shafts 13 shaft_d_med
  0.0179, ratio 8.5866; grid extent span 6.1380 4.1020 1.3090
  matches origin-grid line origins; unit_scale_settings_found 0
  NAMED-ABSENT. Decisions (1)-(8) verified in U4-GEN-INPUTS task
  text; its depends_on includes the audit.
- Unseen-spelling census: SYN-token names outside the claimed
  family patterns count_outside 43 (the near-miss set, all named
  in scale.csv); grid token outside grid family 0, cone/pointer
  outside arrow 0, card token outside card 1 (B004 | Prompt
  card, near-miss named). Plants the builder did not contain:
  Vessel | canoe / Fleet|Speedboat / FLEET | Speedboat near-miss
  FAIL-SCALE, Fleet | Speedboat#2 boat FAIL-SCALE, Barque |
  canoe / ArrowheadX / Shafts | canoe other NAMED-NEW (judged
  row, never silent), Grid | speed.001 / Cone | canoe near-miss
  NAMED-NEW, zero/negative basis FAIL-SCALE, bool basis
  NONFINITE.

## Archive

5 rows, archive_report.py --check rc 0, lesson folded into
worker_research same hour — (1) settled() finite-filter PASSes
the 2 partly-nonfinite terminal duplicates B001 | LLM#2 /
B007 | Google#2 (already never-carry by font/orientation
decisions) and judge() ref_basis string raises TypeError, bool
ref PASSes (live ref numeric from dump); (2) run.log near-miss
list truncates at 40, Ink | LONGSHIP#2 named only in scale.csv
(count 43 and consumer correct); (3) family/common ratio
statistics include 97 rig/never ratio rows of 948 (judged-only
851; workshop exact and card ratio median 0.9703 unchanged);
(4) arrow head proportion is median-only, 3 heads bigger
(0.216/0.174/0.174) not per-head judged (decision 4 GEN proof);
(5) unit-scale found-token path would PASS 1.0 unread (live
found 0, NAMED-ABSENT). Named limits accepted on builder
evidence (grown-frames settled window, FONT/CURVE/EMPTY basis
only, most-grown reference chunk, static geom dims, unit
settings absent). SKILL GAP lines still print (NaN-judge x7,
census near-miss x7, unseen-spellings x4 since baseline), owned
elsewhere.
