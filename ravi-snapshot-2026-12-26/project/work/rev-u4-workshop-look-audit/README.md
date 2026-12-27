# REV-U4-WORKSHOP-LOOK-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Evidence beside this file: census.py/census.log,
known-bad-rerun.log, run-rerun.log, members.csv (scratch re-run).

## Critical list covered

- Known-bad re-run from a scratch copy diff-empty: moved MOVED,
  hidden ABSENT, shrunk SCALED, NaN NONFINITE, extra EXTRA, lowercase
  `window wash` near-miss not judged, instance key judged; light
  plants moved sun FAIL-ROTATION, shadow off FAIL-SHADOW-OFF, energy
  FAIL-ENERGY, colour FAIL-COLOR, NaN NONFINITE, contract sun PASS —
  through classify()+judge() together.
- Audit re-run diff-empty (run log and members.csv byte-identical):
  census keys 1516, judged 717, near-miss 18 named, other 781,
  difference 0; membership set 639, Unit 4 set collections 664,
  common 637, extra 27, missing 2 (Set rest sign/tray rigs);
  verdicts PASS 626, ABSENT 10 (sign family), ANIMATED 1 (camera).
- Static members exactly at locked Unit 3 place/scale: pos_dev max
  0.0000, basis_ratio 1.0000..1.0000, per-axis ratio judged (one-axis
  shrink plant SCALED). KEEP collections match kit/check_set.py.
- Sun on contract: one LIGHT, Window wash SUN, energy 2.8700, colour
  1.0/0.9300/0.8200, shadow on, rotation exact, matrix_spread 0,
  energy/colour channels constant every frame. Cycles preset values
  match; set materials 70, used-by-common 55, not-in-set 0.
- Decisions verified in U4-GEN-INPUTS task text, depends_on includes
  the audit: GEN links kit/workshop_set.blend never the local copy;
  extra 27 land in beat layers or are declared, never set overrides;
  CRT housing drawn 1949/1962 declare exit or keep drawn; sign
  restore stands; sun/shadow/materials/preset need no decision.
- Unseen plants: Window wash.001 / window_wash / Window Wash / Key
  light near-miss named; Oiled floorboard#2 and Set rest tray#2
  judged instance keys. Synonym census count_outside 26, all
  boat/photo rims and Trial Point, no live look object; lights are
  judged by inventory type, so a second light cannot hide by name.

## Archive (3 rows, archive_report.py --check rc 0)

1. judge() flat-axis growth PASS, animated+moved reads ANIMATED,
   both-absent PASS, half-drawn PASS. Live: flat growth 0, ANIMATED
   only the camera, ref_drawn 0 none, drawn-short only CRT 8 named.
2. Reference PASS 639 is judge(ref,ref) self-judge (cannot produce
   MOVED/SCALED; plants cover that logic, live comparison real);
   census judged 717 includes 53 identical #2 duplicate keys
   (drawn/pos identical to base, verified) and 27 named extras;
   row-judged 637.
3. Synonym count_outside 26, Fill plant other unnamed; no live look
   object, conclusions unchanged.

Lessons folded into the worker_research census line same hour.
Named limits accepted on builder evidence (shader material values,
sun angle not in inventory, rendered pixels, animated members named
not frame-compared). Note check still prints SKILL GAP
audit-judge-NaN x4 and unseen-spellings x3 since 09:36 baseline,
owned elsewhere.

Ravi closes and refills.
