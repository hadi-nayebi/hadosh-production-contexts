# REV-U4-PARENT-STRUCTURE-AUDIT (Dec 26, 2026)

Verdict: right way, no must-fix. Evidence: census.py/census.log,
kb-rerun.log, run-rerun.log beside this file.

## Critical list covered

- Known-bad and live re-runs from a scratch copy diff-empty
  (known-bad.log, run.log, chains.csv byte-identical): bead/aniso
  FAIL-INV-NORM, shear FAIL-INV-SHEAR, camera card CAMERA-PARENT,
  grandchild CAMERA-ANCESTOR, cycle/missing/bone/vertex FAIL-*,
  NaN/string/bool/none NONFINITE, clean/root/extra PASS, synonym
  Cam near-miss named. Reference Unit 3 source 1631 judged 1631
  PASS 1615 CAMERA-PARENT 2 (B033,Flash) CAMERA-ANCESTOR 9
  NONFINITE 5 named no-inverse rigs; GEN spec camera_parent 2
  B033,Flash — the claim_proof "no camera parent" assumption was
  corrected by the builder against the locked film, not carried.
- Census re-derived from chains.csv and the dump: rows 1376,
  verdicts PASS 1361 CAMERA-PARENT 3 CAMERA-ANCESTOR 12, families
  camera-subtree 15 near-miss 1 other 1360, flags DELTA-LOC 9
  DELTA-SCALE 5, depth_max 6 roots 35, inv_norms distinct exactly
  "1.0 1.0 1.0", camera subtree root Camera | Wide → Tray only.
  Dump objects 1376 distinct names 1376 duplicate names 0,
  parent_type OBJECT 1376, types CAMERA 1 CURVE 49 EMPTY 201
  FONT 102 LIGHT 1 MESH 1022.
- Decisions (1)-(5) verified in U4-GEN-INPUTS task text; its
  depends_on includes U4-PARENT-STRUCTURE-AUDIT.
- Unseen-spelling census: lens/strobe/snapshot/aperture/viewfinder/
  flash/photo/shutter/cam names outside builder SYN count_outside 0;
  SYN hits 12 (11 camera-subtree, 1 near-miss camera itself).
  Reviewer plants the builder did not contain: lowercase object
  and ARMATURE parent_type FAIL-PARENT-TYPE, camera-parent with
  bone type FAIL-PARENT-TYPE, inf inverse and int parent
  NONFINITE, self-parent live plant FAIL-CYCLE, missing-geom
  NONFINITE; Lens/Strobe synonym names family other but still
  judged PASS, Scamp substring near-miss named.

## Archive

2 rows in review-archive.jsonl, archive_report.py --check rc 0,
lesson folded into worker_research same hour:
(1) judge() proves norms/dots/|det| only: reflection, translation,
row4-scaled and rotation inverses PASS, and a root with BONE
parent_type PASSes; live inverses exact identity 1376 of 1376 and
parent_type OBJECT everywhere, consumer decision (1) says inverse
identity, so the GEN check must compare the full matrix (or state
norm-only) before relying on the same judge.
(2) camera-rig synonym family is SYN-bound: Lens/Strobe names land
other (still judged, verdict unaffected); live count_outside 0.
Named limits accepted on builder evidence (static inverse only,
parent scale over time elsewhere, evaluated duplicate keys not
separate objects, bone subtarget moot with OBJECT everywhere).
SKILL GAP lines still print (NaN-judge x8, census near-miss x8,
unseen-spellings x7/x5 since baseline), owned elsewhere.
