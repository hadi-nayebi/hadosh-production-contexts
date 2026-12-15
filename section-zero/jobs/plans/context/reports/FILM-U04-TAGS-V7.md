# FILM-U04-TAGS-V7 (row 30025, taken_from noema) — producer report 2026-12-14 23:35 EST

## Dependency check
Row 52847 C3-MIGRATE-U04 = done/effective yes; staging
`system/scenes/section-zero/unit-04.json` exists (state.json rem blob
b11675fd). BUT that compartment file contains no chip prims/points
(legacy_picture descriptive layers only; C3-ROOT row 53289 still pending,
root still renders the legacy stretch pieces). The houseboat/cutter plate
points the job names live, at exactly the job's before-values, in
`system/scenes/section-zero/b036-040.json` spaces.b036.points — so the
atomic fix was applied there, where the film actually renders. The
NOEMA-QUEUE-CLEAN-1702 retarget to unit-04.json was premature; editing the
compartment file would have changed nothing on screen.

## Change (one staging file, enqueued)
`system/scenes/section-zero/b036-040.json`:
- chip-cutter [1.51908,-1.13515,0.65725] -> [1.02418,-1.71001,0.65725]
  (back by the row-12295 delta -0.4949,-0.57486,0)
- chipedge-cutter [1.51161,-1.12046,0.83156] -> [1.01671,-1.69532,0.83156]
- chip-houseboat [0.41373,-2.32687,0.71977] -> [0.17767,-2.60104,0.71977]
  (62 px screen-left at held b036 camera, delta -0.23606,-0.27417,0 from
  the 12295 calibration +130 px = +0.4949,+0.57486)
- chipedge-houseboat [0.91373,-1.76687,1.01977] -> [0.67767,-2.04104,1.01977]
- _why src note appended on chip-cutter-active citing the Unit 4 v7 PDF
  (plans/context/units/unit-04/unit-04-storyboard-v7.pdf P8-P11,P13-P17).
No size/cap/opacity/arrow change.

Enqueued via stage_writer.py only: spool `1797309297642-FILM-U04-TAGS-V7`,
1 file, --base-from pristine blob e571d244 (= staging rem for this path,
queue 0), spool blob f4c11481 != base (hash-checked in the spool).
GitHub calls: 0. Live branch untouched.

## Rendered evidence (1280x720, review.py --no-overlay, work/30025/)
- b040.png (t=286): cream houseboat plate whole, left edge x=176, clear of
  the photo card at its left (card ends x~110).
- b042.png (t=288) vs b042-before.png (pristine, same t): houseboat cream
  plate left edge 238 -> 176 = exactly -62 px. Cream cutter plate absent at
  this t in BOTH before and after (pre-existing, not caused by this change).
- b044.png (t=296) + b046.png (t=302): active plates whole and readable;
  measured green-plate runs houseboat x176-390, cutter x409-576,
  houseboat-right -> cutter-left gap 18 px; cutter left edge x=409 (job's
  stamped-art spot x~419); no plate on the B044 houseboat-home toy, plant/
  smoke, or B046 axes (cutter now left of the toy, clear of the bracket).
Render root = scratch copy of work/3279-root with only the edited
b036-040.json swapped in; the scratch unit-04.json copy was reformatted
locally and NOT enqueued (enqueue named b036-040.json only).

Owed: staging writer landing + different-worker review.
