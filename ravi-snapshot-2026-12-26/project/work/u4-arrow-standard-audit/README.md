# Unit 4 arrow-standard audit

Read-only prep the first Unit 4 build consumes. Rule: arrowheads about
twice their old size; kit proportion head length 8.5x shaft diameter,
base 0.80x head length, needs-upgrade line ratio_min 7.65; flat arrows
fine in flat 2D, truly 3D round shaft + cone head in computer space.

Known-bad first (known-bad.log): planted old small head 0.077 on 0.018
FAIL-SMALL-HEAD, planted flat head/shaft FAIL-FLAT-IN-3D, NaN refused
by name, kit reference 0.154/0.124/0.018 PASS, classify plants refused
by name. KNOWN-BAD PASS.

Census (run.log, census.csv): keys 1516, broad 84, rows 84,
difference 0; head 19, shaft 20, rig 39, near-miss 6 named
(Direction head flat never drawn, Major axis bars, Panel rails,
Speed heading label).

Pairs (pairs.csv): 19 pairs, PASS 15, FAIL-SMALL-HEAD 4. Every pair
ROUND/ROUND: no flat arrow in computer space.

- Boat arrows PASS local: head 0.154, base 0.124, shaft 0.018,
  ratio 8.56, base/len 0.81. World ratio varies with animation:
  cutter med 3.30, houseboat med 3.91 (focus shaft thickened, head
  shrunk), background boats med up to 13.37 (shaft thinned).
- Register size and speed FAIL: head 0.096, base 0.072, shaft 0.015,
  ratio 6.40. Register history PASS ratio 8.27, base/len 0.94.
  The trio is inconsistent.
- B045 size/speed highlight pairs FAIL: head 0.174, base 0.132,
  highlight rod 0.024, ratio 7.25. The rod paired is the highlight
  overlay; whether it is the visible shaft is named uncertain.
- Speed axis PASS ratio 12.00, head 0.216, base 0.172: oversize
  against kit proportion, already readable.

Decisions written into U4-GEN-INPUTS: rebuild register trio at kit
proportion or declare; B045 head vs highlight rod; focus emphasis
keeps head proportion in world or declare; speed axis normalise or
leave; Direction head not carried.

Limits: local dims from geom dump, world ratio from basis norms on
grown frames; screen px size not judged (camera audit scope);
overlap shrink episodes not separated from focus thickening.
Re-run diff-empty (rerun.log).
