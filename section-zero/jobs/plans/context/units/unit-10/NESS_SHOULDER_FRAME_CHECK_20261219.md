# Ness-ride shoulder camera — frame checklist + non-maker check (C480 / R-152)

Hadi 2026-12-19 21:26: "reduce the angle or the difference between the
angle of camera and the line so that the camera is closer to the line
looking at the perspective and it's like following on the shoulder of
the nest [ness] arrow so we come very close in the first camera move to
the tip of the arrow and then we start walking along it. in a way that
looks like we are walking along the shoulder of the nest arrow
perpendicular. and the arrows that needs to come and join they should
come from all different directions. Think about that and make it from
the rendering."

Pinned as D09-15 (unit-09/HADI_DESCRIPTION.md) and D10-20
(unit-10/HADI_DESCRIPTION.md); `plans/core/jobs/description_check.py`
PINNED refuses any U9/U10 verdict if either element is deleted or
gutted of: angle between camera and line · shoulder of the ness arrow ·
tip of the ness arrow · first camera move · perpendicular · all
different directions.

## Frame checklist — every ness-ride render must pass all five

1. REDUCED ANGLE: camera sits close to the line, looking along its
   perspective (line recedes toward a vanishing point near frame
   centre), never a wide side-on view of the whole line.
2. SHOULDER: the ness arrow is beside/just below the camera, large in
   frame edge, as if the camera rides on its shoulder — not a small
   distant arrow centred in frame.
3. TIP-CLOSE FIRST MOVE: within the first camera move the camera comes
   very close to the tip of the ness arrow (tip fills a large part of
   frame / passes close by camera).
4. PERPENDICULAR WALK: after the tip, the camera walks along the ness
   arrow perpendicular — travel direction across/along the shoulder,
   ness arrow staying large at frame edge while the line is ridden.
5. ALL-DIRECTIONS JOINS: each arrow that joins arrives from a visibly
   different direction (above, below, left, right, behind camera);
   joins from a single side or a single plane FAIL.

A frame set missing the moment for an item is NOT SHOWN for that item,
not PASS. Any FAIL/NOT SHOWN caps a unit verdict below 80 via
description_check.py (D09-15 / D10-20).

## Non-maker check, 2026-12-19 ~21:50 EST (render still running)

Frames checked (main-chat Blender sketch worker, scratch/u9ride/out2/,
not made by this checker; render in progress, more frames owed):
- frame-F01.png sha256 ed2d8c859d05e2f362726ad4951e8c032482d10cda92b16e6fc52a187d62719f
- frame-F02.png sha256 746b9a75ffca7484dccbb3f24c8c2225c733122c6237f005cdc10a22d78e04d3
- frame-F03.png sha256 48f6530335659b95b43876c3fa25e169bfa76897955002f55bd66fbf28d0a97d
- frame-F04.png sha256 5ab62687df9fe738f5de7c2ec1294c42981121125601d1c0909f69626f125d3c

- 1 REDUCED ANGLE: FAIL in F01 (wide side-on view, boat/boatness
  converging to a point at right, camera far from the line); closer in
  F03/F04 (blue line recedes diagonally to the green grid). Opening
  must start at the reduced angle, not arrive there.
- 2 SHOULDER: PARTIAL — F03/F04 show the yellow ness arrow large at the
  right frame edge beside the camera, which reads as shoulder; F01 has
  no ness arrow in frame at all.
- 3 TIP-CLOSE FIRST MOVE: PARTIAL — F02 is very close to the yellow
  ness tip (tip fills lower-right frame), but F01 before it is wide, so
  "very close to the tip in the first camera move" is not yet shown as
  the opening move.
- 4 PERPENDICULAR WALK: NOT SHOWN — F03/F04 are static-feeling
  shoulder frames; no frame pair yet shows walking along the shoulder
  perpendicular while riding the line.
- 5 ALL-DIRECTIONS JOINS: NOT SHOWN — no joining arrows in F01–F04
  (only boat, boatness, ness, line, grid); later frames must show joins
  arriving from visibly different directions.

Verdict: D10-20 / D09-15 NOT PASS on frames so far (FAIL item 1 in F01,
NOT SHOWN items 4–5). Re-check the completed frame set against all five
items before any U9/U10 verdict scores this element PASS.
