# REV-U4-GEN-C1 — verdict shortcut (2026-12-26)
Critical list coverage:
1. G11 REAL, MUST-FIX (a viewer sees it): gate.json 12 failing pairs; settled Rim|houseboat vs Head|galleon -16.4px f581, trireme -21.7 f613, carrack -21.6 f602; Rim|speedboat vs pins settled -1.8/-4.7. Eyeballed draft f_0580/f_0613: houseboat card sits over tray arrowheads at rest. Not taste; moving fly-overs alone would be Hadi's call, settled cover is not.
2. Story order PASS: Z spindle first drawn f58 (B036 intro), none before (film-checks-c1.json, gate ZAX PASS); leaders f1-17 only while ~13 word labels/no boat shapes (f_0001), gone f18; LANGUAGE MODELS sign visible f154/f580/f613.
3. Compare MUST-FIX (c feeds downstream): every-frame compare CRASHED IndexError head_geometry_fail line465 genname without pipe (work/u4-gen-c1/checks/compare.log); no draft/u4/compare.json pin; film_gate refused record. Only refv5 speedboat PASS — no whole-chunk v5/v3 verdict, so lock/redraw scope is unproven.
4. Shortcut-input redos applied: focus rings f182-235/f440-492 and B023 hidden 0 frames on built dump (film-checks-c1 PASS); census proof.log rings/B023/speedboat delta=v3 keys/null actions 0; C2-ROWS redo already right way (C2 scope, not C1 picture).
5. Length basis named: CHUNK-NOTES 1962->1950 pauses [[119,-9],[1290,-3]], chunk retimed 1-671, compare basis 1-680, joined 8859. Cut P=119 max jump 0.43px, cam 0, flips 0.
Archive: CHUNK-NOTES flag shorthand (rows-C out, RD-J28 v3 keys...) unexplained — dropped, Hadi got the named fault in chat; redo notes must spell flags out.
Redo scope = must-fixes only: fix card clearance (houseboat/speedboat cards) in spec, fix compare crash by name + write pin, rerun compare+gate, redraw only C1, re-record film checks. Draft already with Hadi per as-is order; never held.
