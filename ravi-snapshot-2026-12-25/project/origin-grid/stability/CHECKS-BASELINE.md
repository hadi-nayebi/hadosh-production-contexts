# G8–G11 checks: baseline on the current finals (J1-checks, Dec 24, 2026 ~20:52 EST)

Code: `motion_audit.py` (new block "G8-G11 frame rules": `FRAME_SPECS`, `frame_dump()`, `frame_rules()`; CLI `--frame-spec u3|u4|u5|u6`, `--from-frame-dump`).
These checks are separate from `analyse()`, so G1–G7/W and their 9 stub cases are unchanged.
Tests: `tests/test_motion_audit.py` now has 15 cases (the old 9, plus 6 new G8–G11 cases). **All pass.**
The runs were read-only: Blender 4.3.2, `flock render-slot/blender.lock`, `-t 2`, every 4th frame plus window ends. Nothing was saved or rendered.
Per-unit results: `checks-baseline/uN-g8-11.json`. Frame dumps: `checks-baseline/fd-uN.json`. To re-run without Blender: `python3 motion_audit.py --from-frame-dump checks-baseline/fd-u5.json`.

## The checks

| Check | Rule | Limit |
|---|---|---|
| G8 | Every visible grid: grid Z = world Z, and X/Y lie in world XY | ≤ 0.1° |
| G9 | Every frame a grid and arrows are both visible: shaft tail = grid origin. The tail is the shaft end farther from its head, taken from the shaft's own matrix. | ≤ 1e-4 u and ≤ 1 px |
| G10 | Inside a subject window, a listed grid is visible on every frame (scale on, line alpha ≥ 0.05) = FAIL if not. Alpha < 50% of the window's peak = FLAG (dim/fade). A unit with no window only gets a FLAG when arrows are on with no grid. | — |
| G11 | Card / label / model screen rects vs tips, pins and balls (other boats only; a model may sit on its own pin): gap ≥ 8 px (negative = overlap) | ≥ 8 px |

## Known cases: all four FAIL ✅

| Case | Unit | Check | Measured |
|---|---|---|---|
| #18 grid seen as a wall | U5 | **G8 FAIL** | Common grid (f1357–1649, also f1981–2221, f2973–3121) Z is **55.82°** from world Z. Origin grid is the same 55.82°. |
| #24 landed hub off | U5 | **G9 FAIL** | Origin grid vs tails **1.0230 u** at f3089–3157 and f3213–3236 (all 13 shafts at FAR). Common grid vs tails = 0.0000 u. |
| #9 grid gone | U4 | **G10 FAIL** | Window f504–1851: no grid on 329 of 339 samples, **f541–1851**. FLAG: alpha 0.099 at f525–537 (the fade). |
| #10 cutter overlap | U4 | **G11 FAIL** | `B043 \| Patrol course` over `Head \| houseboat` by **−21.3 px** (f989–1285), and over `Map pin \| houseboat` by −9.2 px (same frames). |

## Full results table

| Unit / scene | G8 world Z | G9 hub | G10 grid life | G11 clearance |
|---|---|---|---|---|
| **U3** `Picture-03-Ravi-v6.blend` (1022 samples) | PASS 0.00° (`Grid • divisions` f101–4084) | **FAIL** 0.0380 u, 3.8 px, f1377–4084. Grid sits on the tray (z 0.086); the hub/tails are at z 0.124. | No window (no reported issue). INFO: arrows are never on without the grid. | **FAIL** 17 pairs. Mostly single samples f2553–2593 (cards landing): `Rim \| speedboat` vs `Head \| longship` −52.2 px at f2573. **Persistent:** `Rim \| speedboat` vs `Head \| hovercraft` −14.3 px, f2581–4084. |
| **U4** `Picture-04-Ravi-v5-final.blend` (494) | PASS 0.00° (both grids) | **FAIL** `B037 \| Suspended XY` 0.0040 u, 0.4 px, f1–61, f129–153, f165–189 (grid at z 0.120 while the tails are at 0.124, before the lift). `Grid • size and history` 0.0380 u, 6.3 px, f1–93 (same tray-vs-hub offset as U3). | **FAIL #9** (above) | **FAIL** 13 pairs: **#10** (above). `Rim \| cutter` vs `Head \| houseboat` −46.1 px, f1881–1889. `Rim \| speedboat` vs `Head \| yacht` −23.2 px and vs `Head \| hovercraft` −20.5 px, f1–217. `Rim \| trireme` vs `Head \| hovercraft` −7.0 px, f629–1873. |
| **U5** `Direction-05-Ravi-v7-land.blend` (811) | **FAIL #18**: both grids 55.82° | **FAIL #24** (above). Also 0.0017–0.0046 u at f297–333 and 0.128 u at f849–877 (tails sliding off O). | **FAIL** window f186–3236 (proposed, not decided): no grid at f237–293, f337–749, f881–1353, f1653–1745, f2225–2969, f3161–3209 (alpha < 0.05 inside the landed event). FLAG: dims at f221–233, f297–333, f769–869, f1797–1977, f2029–2189, f3025–3073, f3125–3157, f3213–3236 (peak 0.600, min 0.055). | PASS (2 tag rims × 26 points). |
| **U6** `Direction-06-Ravi-v5g-baked.blend` (590) | **FAIL** worst 83.21° at f2245 (#17). #14 (f1–669) is the 55.8° frame (per the audit; the check prints only the worst frame). | **FAIL** 1.0230 u, 37.7 px, f1–669 (fleet tails at FAR, grid at O). Same numbers as FRAME-AUDIT-U6. | **FAIL** f673–1348 (#28: grid gone while the fleet is the subject). Also f2220–2229 (#17 still below alpha 0.05). FLAG: #14 floor 0.115 vs exit peak 0.424 (f1–637), and #17 dims to 0.072 (f2265–2346). | **FAIL** 6 pairs: `Drum 2 rim` vs `Head \| speedboat` −32.3 px, f113–781. Drum 2 vs speedboat/longship pins/heads; Drum 1 vs longship f769–781 (#26). |

## Caveats

- **U5 scene:** U5 was run on the real final `-land` scene, not `-edits`. Memory allowed it: lowest available was about 1.8 GB while it loaded. So its arrows, grids and camera are all from the same file.
- **G9 px values** are only meaningful when both points are on screen. The U5 #24 px figure (7053.7) is a point projected near the camera plane during landing; read it as "off-screen", and use the 1.023 u figure.
- **G10 windows** come from the audit and are re-derived for no other cut: U4 f504–1851, U5 f186–3236 (proposed, not decided), U6 f1–1348 and f2220–2346. A retimed scene needs new windows. Alpha means object-colour alpha of the grid's line objects:
  - U4: the `B037 | Parallel to…` and `Principal measure` lines
  - U5/U6: the `line Px` segments
  - It does not capture every source of brightness, so a frame check is still needed for brightness.
- **G11** uses projected bounding-box rects, which is conservative: a diagonal model can report overlap where the pixels clear it. Single-sample hits while cards are flying in (U3 f2553–2593, U4 f1881–1901) need a frame look before they are called defects. A cover is not checked against its own boat's points.
- **New findings not in the audit, for Ravi to group:**
  - The U3/U4 tray grid sits 0.038 u below the arrow hub (z 0.086 vs 0.124).
  - U4 suspended grid at z 0.120 vs hub 0.124 before the lift.
  - U5 tails 2–5 mm off O at f297–333.
  - Persistent U3/U4 card-over-head overlaps (U3 `Rim | speedboat`/`Head | hovercraft` f2581–4084; U4 `Rim | speedboat` f1–217; U4 `Rim | trireme`/`Head | hovercraft` f629–1873).
