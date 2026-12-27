# REV-U4-CAMERA-FRAMING-AUDIT verdict: right way

Reviewed Dec 26, 2026 ~09:15 EST against task/claim_proof and
evidence in `work/u4-camera-framing-audit/`. No must-fix.

## Critical list covered

- Known-bad first stands: re-ran `--known-bad` under cpulock,
  diff-empty vs builder log (208.1919 px, trireme f1376, planted
  off-frame OUT / centred clear / behind BEHIND). Points-vs-extents
  distinction stated in README and consumer text.
- Derived re-runs: `--u4` to scratch CSV diff-empty ex csv path
  line, CSV byte-identical (1356 rows); `summary.py` diff-empty.
- Census re-derived (plants.log): dump types MESH 1022 / EMPTY 201
  / FONT 193 / CURVE 98 / CAMERA 1 / LIGHT 1; drawn rows 1356 =
  judged 1008 (MESH 958 + CURVE 50) + rigs 186 + FONT 160 +
  camera/light; no duplicate objects, no judged row without a
  worst margin, ever OUT/TIGHT/PARTIAL/BEHIND 743/505/275/281.
  Unknown types refuse by name in code (else branch); no live case.
- Unseen-spelling census + plants: summary group patterns checked
  against every drawn name (plants.log) — near misses are EMPTY
  rigs (Head/Map pin/Word/Vector/Length 13 each, B039 Fine leader
  rigs, Model rigs) whose geometry members are judged rows in the
  CSV; count of drawn non-EMPTY objects outside judged set = 0
  (FONT 160 named unjudged). Own plants (plants2.log) beyond
  builder's: tight at margin 13.1 px, just-out, partial across
  camera plane, huge centred crossing plane = partial.
- Consumer landed: `U4-GEN-INPUTS` task carries census, speed-grid
  dissolve decision, tight settled, end-rush exits, shutter, FONT
  not-proven via G7; depends_on includes U4-CAMERA-FRAMING-AUDIT.
- Named limits accepted on builder evidence (bbox vs silhouette,
  shader fade/draw-on not read, static evaluated mesh bbox, FONT
  extent, near-plane margin magnitude).

## Archive

2 rows dropped, `archive_report.py --check` rc 0: README
"Leaders clear / boat models clear" group patterns cover only
2 thread meshes / 4 Fleet meshes (fine-leader and Model rigs
unjudged, members judged in CSV; consumer text does not carry
the claim); summary "judged OUT from f1: 580" set-bleed read as
story defects is already separated in README/consumer.
