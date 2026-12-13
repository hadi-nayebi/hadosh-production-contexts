# ATOM-B046-CROWD-R (row 12295, redo of 6227) — maturity: raw

Cause (6227 review): cutter cap fix landed (29.5 -> 34.0px) but crowding
>=1 cap-height clear not met: cutter/houseboat plate-edge gap -47px
(overlap, worsened from -36px); no rendered frame.

## Change (one staging file, enqueued)
`system/scenes/section-zero/b036-040.json`, b039-map / space b036:
- point `chip-cutter` [1.02418, -1.71001, 0.65725] -> [1.51908, -1.13515, 0.65725]
  (+130px screen-right at the held b036 camera; depth unchanged, y unchanged)
- point `chipedge-cutter` moved by the same world delta, so the leader
  tip -> plate-edge geometry relative to the plate is preserved.
- `_why` note appended on `chip-cutter-active`.
No size/cap/opacity/arrow/narration change; houseboat unmoved. The cream
cutter plate shares the point, so B039-B042 spacing improves too
(cream pair gap -36px -> +94px). Moving down was rejected: the B045-B047
coords ink sits at box [292,546,354,46], directly below the plates.

Enqueued via stage_writer.py only: spool `1797160703051-ATOM-B046-CROWD-R`,
1 file, base-from pristine blob 5468a6b (= staging head e2827bf rem for
this path, queue was 0), spool blob 8e7907b != base (hash-checked).
GitHub calls: 0. Live branch untouched.

## Measured (player projection math, held b036 camera, 1280x720)
Reproduced 6227's numbers exactly before the move (cutter-active plate
171.4x69.1px, houseboat gap -47.4px, coracle dy +0.6px).
After:
- cutter-active centre (493.0, 516.5) -> (623.0, 516.5); plate bbox
  x 537.3-708.7, y 482.0-551.1 (inside 5% safe area, above y=634).
- plate-edge gap cutter vs houseboat-active: -47.4px -> **+82.6px**
  (>= 1 cap-height = 34px; 2.4 cap-heights).
- cutter vs coracle (dimmed): dx +39.8px; every other chip separation
  max(dx,dy) >= 39.8px for cutter.
- cap heights unchanged: cutter 34.0px (>=34), houseboat 43.5px.
- readable labels at the B043-B046 held frame: 2 (cutter+houseboat
  active at opacity 1; 11 dimmed 0.30, cream pair 0) <= 6; 13 arrows stay.
- Known remaining adjacency (pre-existing, out of this atom's pair scope):
  houseboat vs dimmed coracle dy -5.3px; other dimmed pairs in the map
  also sit <34px apart (whole-map spacing is a separate breach).

## Validator
`tools/validate_scene.py --no-smooth` on the root scene, before and after:
16 errors / 36 warnings, 126 beats, runtime 813.270s both times; sorted
output identical -> **delta 0** (all 16 pre-existing, none from this change).

## 390px still
Rendered after the move (review.py, heavy lane, --time 302 303 --fps 2
--scale 0.3047 = 390x218, no overlay): `work/12295/b046_390.png`
(frame 1 of /tmp/b046_390.mp4). Eyeballed: houseboat and cutter plates
fully separated with clear tray between them, both names readable at
390px wide, cutter leader runs diagonally from its tip to the plate's
top edge without crossing another plate; dimmed labels stay dimmed.
Staging landing verified after enqueue: queue drained, head e2827bf ->
8dfbde1 (batch 06:21:10, ledger stage-20261213-062110), rem blob for
b036-040.json = spool blob 8e7907b. json_writes=1.

maturity: raw only (no plan-ready / checked claim).
