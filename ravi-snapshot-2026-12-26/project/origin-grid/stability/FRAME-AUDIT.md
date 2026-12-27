# FRAME-AUDIT — Units 1–6 against Hadi's one-frame standard (Dec 24, 2026, 20:24)

Read-only research. Nothing was saved or changed; every number below comes from the final scenes, measured with Blender 4.3.2 in background mode.
Unit reports: [FRAME-AUDIT-U5.md](FRAME-AUDIT-U5.md) (items 14–25) and [FRAME-AUDIT-U6.md](FRAME-AUDIT-U6.md) (items 26–30).

Scenes measured:

- U1: `work/cut14-private/Scenes/Direction-01-FINAL.blend`
- U2: `unit2-ravi-v1/work/project/opening/Picture-02-FINAL.blend`
- U3: `unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend`
- U4: `unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v5-final.blend`
- U5: `unit5-ravi-v2/project/Direction-05-Ravi-v7-edits.blend` plus the final camera data. The `-land` file was too large for memory; it differs only in the landing camera.
- U6: `unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend`

Converting joined-film time to unit frames: unit frame = (joined seconds − unit start) × 30 + 1. Unit starts are U2 0:45.2, U3 2:16.8, U4 4:32.933, U5 5:38.333 and U6 7:26.2.

---

## 0. The main question: is there one world frame? **No (proven).**

| Unit | Grid XY normal (grid Z) | Angle to world Z | Grid origin vs arrow tails |
|---|---|---|---|
| U2 | 2D tray, world XY | 0° | — |
| U3 | `Grid • size and history` at (0.1, −0.58, 0.086), world axes | **0°** | tails at (0.1, −0.58): **0.000** ✔ |
| U4 | tray grid (0.1, −0.58, 0.086) and suspended `B037 \| Suspended XY` (0.1, −0.58, 1.384), both world axes | **0°** | fan tails lifted to (0.1, −0.58, 1.384): **0.000** ✔ |
| U5 | g.AX Z = (−0.172, −0.809, 0.562) | **55.8°** | tails at O until about f880, then slide to FAR, **1.023 u** from the grid (29.6 px at f1101) ✘ |
| U6 | grid #14 = TURN frame; grid #17 fitted to pins | **55.8°** (#14), **83.2°** (#17) | fleet tails at FAR, 1.023 u / 37.7 px from grid #14; #17 is 0.500 u off ✘ |

**Root cause R1 (frame from the camera).** `origin-grid/prep/u5geom.py:12–15` and `origin-grid/stability/camera_lookback.py:44–51` (`world_frame()`):

```
TURN = Q(camera-handoff.json unit4_end[-1].rotation_wxyz) @ Q(plate3.camera.rx).inverted()
AX   = (TURN@X, TURN@Y, TURN@Z)
W(p) = E0 + TURN@(p*0.031)
```

Every Unit 5/6 grid, dashed axis, arrow and boat-map point is placed with a basis made from two **camera** rotations. The result:

- X = (0.978, −0.208, 0) is horizontal.
- Y = (0.117, 0.550, 0.827) is 34° from vertical.
- Z = (−0.172, −0.809, 0.562) is 55.8° from world up.

Inside that frame everything is consistent: the dashed axes lie on the grid axes to 0.000. The frame itself is the defect. Units 3–4 were built in world Z-up, so the film switches frame at the 4→5 join.

**Root cause R2 (two hub sources).** The U5 shafts' rear point slides from O to FAR (`a01_u5_hearth_world.py:2–5`, `memory.py:182`). Grids and dashed axes are built at O from the grid spec (`g3_build_u5v7.py`, `camera_lookback.world_frame`). Two independent sources for "the hub" put the arrows' origin and the grid origin 1.023 u apart from about f880 to the end of U5. Unit 6 inherits this (see its section).

**Root cause R3 (the audit cannot see it).** `origin-grid/stability/motion_audit.py` checks G1–G7 compare grids with each other and with O. None compares grid Z with world Z, the shaft tails with the grid origin, or grid visibility with arrow visibility. Every review therefore passed these defects.

---

## 1. Numbered problem list (Hadi's 30 + found)

Legend: **M** = measured; **L** = likely (stated as not proven).

### Group A — One frame / hub (grid not in world XY, grid origin ≠ arrow hub)
| # | Joined time → unit frames | Measured evidence | Root cause (file:line) | Similar instances |
|---|---|---|---|---|
| 18 | 6:25 → U5 f1354–1612 | **M** The camera looks 74.5° into the grid XY plane, so the grid reads as a wall. The shafts run along grid Y because FAR−O is only about 8° from AX Y. Camera up is 81° from world Z. | R1. Also FAR = −back·33, with back taken from the plate4 camera Z (`u5geom.py:11,19`), so the "4th direction" lies inside the grid plane. | U5 Common-grid windows f1980–2225 and f2972–3123; the U6 grids (U6 section) |
| 20/21 | 6:39–6:40 → U5 f1724–1978 | **M** The grid is seen face-on as a disc (same frame and roll as #18). The yellow sphere is covered in Group D. | R1 | as #18 |
| 17 | ~6:1x → U5 f838–990 | **M** The dashed axes sit exactly at O while the tails slide to FAR (0 → 1.023 u). At f1101: 29.6 px apart on screen. | R2 | every U5 Origin-grid window after f1101 |
| 24 | 7:23 → U5 f3075–3236 | **M** Tails to O 1.023 u, tails to FAR 0.000 at every sampled frame f3051–3231. Grid Z draws at 83°/131° on screen; world Z draws at 159°/142°. | R1 + R2 | U5 f1744–2019 |
| 25 | 7:20–7:26 → U5 f3051–3231 | **M** O travels 887 px on screen (x 483–994, y 348–510). Maximum step 16.1 px per frame at f3068; up to 358 px from centre. | The look-back camera path (`camera_lookback.py:15–19`, `build_path`) keys a turn of 8° then 112.7° without holding O centred. It must also aim into the tilted frame (R1). | landing f3123–3236: O swings 106 → 5 → 145 → 39 px from centre |
| 15 | 5:48 → U5 f291 (overlay f186–334) | **M** The 3D hub is about 50 px above the photo's hub; tips miss their photo pins by up to about 55 px; tips are up to 15.5° out of grid XY. **L** cause | The 3D fan is in the TURN frame (R1). The B040 photo was **swapped** (J44) for a Unit 4 render-v5 exposure, whose camera is not the plate3 camera TURN assumes. | — |
| 26, 27 | 7:31, 7:42 → U6 | see the U6 section | R1/R2 inherited | — |

### Group B — Grid absent, dimming or leaving while its arrows are still the subject
| # | Frames | Measured evidence | Root cause | Similar instances |
|---|---|---|---|---|
| 8 | 4:50 → U4 f513 | **M** All 38 `B037 \| Parallel to …` grid lines and `Principal measure` objects have colour-alpha keys **f504 = 1 → f545 = 0**. Also `B037 \| History` x/z scale goes to 0.36 at f542, and `B036 \| Speed axis` x/y scale to 0.776 at f508 and 0.33 from f538. | `origin-grid/grammar/gg7/apply_u4c.py:10, 70–72` ("one smooth fade to zero" at the end of the phrase "without touching size or history"). The exit was tied to a word, not to the fan leaving. | — |
| 9 | 4:55 → U4 f663 | **M** Grid alpha is 0 from f545. The fan, pins and labels stay on screen until the camera handoff at about f1852–1873 (**44 s with no grid**). | same | #12 |
| 12 | 5:29 → U4 f1710 | **M** Same: grid alpha 0 while the 13-arrow fan is the subject (narration 292.5–330 s: "every vessel a number for speed", "which two arrows…", houseboat/cutter). | same | — |
| 14, 16 | 5:53, 5:55 → U5 f441, f501 | **M** No Origin-grid event f334–748 while the fan at O is the subject. | U5 grid windows were set per word event (A12) in `g3_build_u5v7.py` / `stability/u5-windows-v7fixed.json`, not "while the arrows are the subject". | U5 also has no grid f881–1353, f1652–1743, f2226–2971 |
| 17 (dim) | U5 f838–880 | **M** The A2 grid fades out (exit0 838, leaves 880) while the fan stays. | same | fades at U5 f287–334 (A1) and f1613–1651 (C1) |
| 28 | 7:51 → U6 | see the U6 section | same principle | — |

### Group C — 2D or stale anchors reused after things moved (leaders, tethers, cards)
| # | Frames | Measured evidence | Root cause | Similar instances |
|---|---|---|---|---|
| 7a | 4:22 → U3 f3757 | **M** `B035 \| Copper line` runs from the moved speedboat pin (0.724, −1.22) to a **fixed end at world (0.517, −1.382)**. The speedboat word now sits at (1.033, −1.506), so the line ends in empty tray: 0.24 u long at f3757, 0.36 at f3800. | `origin-grid/stability/atomic/c1_u3_true_map_xy.py:45` `TETHER_FIX = (.417, −.802)` is a hard-coded word end (from `maproom.py:238`); it is not read from `Word \| speedboat` after the word moved. | Check every leader end in c1: `HOUSE_LEADER_END` (c1:46) is also hard-coded. |
| 7b | 4:22 → U3 (carrack, beside trireme) | **M** `Leader thread \| carrack` floats at z 0.137, 0.05 above the tray (0.086), with `visible_shadow = True`. Its shadow lands offset, so it reads as a double line. `B035 \| Copper line` has shadow off and shows single. | Inconsistent shadow flag on thread meshes (`maproom.py` leader builder vs `maproom.py:239`). | `Leader thread \| houseboat` also casts a shadow |
| 10 | 5:06 → U4 f985–1301 | **M** The cutter model (`B043 \| Patrol course`, world scale 0.46) sits **on the cutter's pin tip**. By meaning, that pin is next to the houseboat pin. The model covers the houseboat pin, the orange shafts and the houseboat label (rendered frame t306). | `origin-grid/stability/atomic/c2_u4_cutter_world.py:53–60`: the rule "rest the model on its data point" was applied with no clearance check against the pins, shafts and labels already there. | `B044 \| Home` and the B045 register use the same old `placed()` construction (flagged in c2:15–17) |
| 11 | 5:25 → U4 f1550–1604 | **M** `Indicator \| FOURTH` (underline) sits at x 781–862 px, y 663–669. It slides under SPEED (x 733–807) and then into the closing bracket (`Bracket.001` x 829–841) before the card widens at f1589–1604. The `?` and its comma are still at scale ≈0 (x 809, 1 px) at f1595. | The card's widening (f1589–1604) runs **after** the indicator reaches the fourth slot (f1553), so the underline and bracket overlap SPEED for about 1.2 s. **L**: the exact script is not located; the keys are in `Indicator \| FOURTH` / `Bracket.001`. | — |
| 13 | 5:35 → U4 f1852–1873 | **M** The labels are world-fixed in position (correct); they move in px only because the camera moves (f1852 onward). Their rotation stays frozen to the pre-move camera, and the move pushes `houseboat` and the [SIZE…] card off the frame edge. | The handoff camera move frames the labels out; card rotation is not re-faced. In U5 the axis pills and 30 ticks are **camera-pinned** f721–967 (U5 W1 fail), the opposite fault. | U5 f721–967 |

### Group D — Arrowhead and marker world sizes chosen from one frame or one rule
| # | Frames | Measured evidence | Root cause | Similar instances |
|---|---|---|---|---|
| 5, 6 | 2:37 → U3 f≈600–620 (RECENT); the EARLIER head likewise | **M** `Arrowhead.001` (RECENT) has a cone base **0.24 u** across and is 0.268 long, on a 0.014-wide history rod (17×). The boat heads are 0.124 across. Its centre is at z 0.107, only 0.021 above the tray (0.086), so with radius 0.12 about 0.10 u of the cone is **below the tray surface**. That is the half-disc / "umbrella" (#5) and the huge teardrop (#6). | `arrows-and-gaps/tools/apply_arrows.py:22–23` applies `arrows.upgrade_rodcone_head` (`kit/arrows.py:403`, ×2) to **every** `Arrowhead*` mesh. That includes the B023 history-axis heads, which `sheets.py:83–84` records as already larger (23×26 / 33×31 px). It scales about the cone axis with no lift, so the cone sinks into the tray. | The U3 boat heads (0.124 across, centre z 0.124, radius 0.062) also dip **0.024 u below the tray**. |
| 20/21 sphere | 6:39 → U5 from f1745 | **M** `Distant \| hearth` at O has radius 0.0115 u = **42% of an arrow length**, about 75–80 px; that is 5.8× its own size at f441. | `origin-grid/stability/atomic/a03_u5_joint_light_world.py:6–11, 34–41`: radius = old on-screen px × depth / F, measured when it sat at FAR (depth about 1.19), then kept in world units at O (depth about 0.2). | the same object at FAR f1101–1700 and f2100–3236 |
| 29 | 7:43 → U6 | see the U6 section | — | U4 end-on arrowheads (flagged earlier) |

### Group E — Timing and camera (hold, gap, too-fast exit)
| # | Frames | Measured evidence | Root cause | Similar instances |
|---|---|---|---|---|
| 4 | 1:41 → **U2** f1621–1695 | **M** `B016 \| Right means larger` grows f1621–1661, holds **only f1661–1681 (0.67 s)**, shrinks to f1695, hidden at f1696. The next line ("But a galleon…") starts at 101.9 s = f1695. The "Qualitative size" card it explains stays until f2442. | `work/cut16/opening/sizeguide.py:79–84`: `on(a,1638,8)` … `off(a,1704,17)` is authored right after the growth, not held while "larger" is the subject. U2 is a locked unit; Hadi now calls this a defect. | — |
| 19 | 6:26–6:32 → U5 f1399–1612 | **M** 7.1 s with nothing moving (camera matrix identical f1354–1612; frame diff ≤0.11 grey levels). Narration: "…or" (f1584) then "bend" at f1745 = a **5.4 s gap mid-sentence**. | Camera hold in the final camera, plus a gap from the A/B time-map (`grammar/ab/ab-timemap.json`, `ab_twoway.py`). This breaks the 0.7–0.95 s sentence-pause ceiling. | — |
| 22 | 6:33 → U5 f1612–1785 | **M** Dashes come in f1644–1701 and the bend arrives at f1785, though "bend" is spoken at f1745. The zoom moves O from x 1152 → 929 → 730 px. | `u5_world.py` calibrate / u_joint plus the u5-windows B_ARRIVE 1785 / DASH_IN timing, combined with the #19 gap | — |
| 23 | 6:44 → U5 f1724–1978 | **M** Camera identical for 8.5 s. | camera_lookback / u5-camera-final static run | U5 f2085–2972: **29.6 s hold** |
| 30 | 8:30 → U6 | see the U6 section | — | — |

### Group F — 3D letter faces (Unit 1)
| # | Frames | Measured evidence | Root cause | Similar instances |
|---|---|---|---|---|
| 1–3 | U1 desk words | **M** `B001 \| Words` ("WORDS") and `B003 \| First numbers` ("1, 2, 3…") use **Fraunces Bold** (`Fraunces_700Bold.ttf`); `B002 \| English` uses **Lora Bold**. Contour scan with fontTools: in Fraunces, **W** has 2 contours with the *same* winding (−716474, −792685), **R** 2 same-winding (−974640, −253877; the leg overlaps the bowl, so there is no true counter), **2** 2 same-winding, E 2 and H 3 same-winding. Real counters (O, D) have opposite winding. | Blender's text fill uses **even-odd**, so where two same-winding contours overlap it leaves a hole. The extruded side walls show through as the dark wedges on W, R and 2. **L**: Fraunces "3" and Lora "N" are single contours, so their wedges are probably self-intersections (not proven). | Every extruded Fraunces/Lora 3D text with W, R, 2, E or H. In U1: `B001 \| Words` enamel + sides, `B003 \| First numbers` enamel + sides, `B002 \| English`. Other units not scanned yet (job F2). |

### Found beyond Hadi's list
- **X1** U4 `B036 \| Speed axis` shrinks to 0.33 width at f538 and the speed `History` axis to 0.36 at f542, while the fan's speed is still the subject (part of #8/#9).
- **X2** U3 boat arrowheads dip 0.024 u below the tray surface (Group D).
- **X3** U3 `Leader thread \| houseboat` casts a shadow too (Group C).
- **X4** U3 `HOUSE_LEADER_END` is hard-coded like the tether (c1:46). It is right today, but it is the same fragile pattern.
- **X5** U5 has three more grid gaps while the fan is the subject (f881–1353, f1652–1743, f2226–2971), and three more camera holds of 20 frames or more (U5 report).
- **X6** The U5 "fourth direction" FAR is about 8° from the history axis, not perpendicular to size, history and speed (`u5geom.py:19`).

---

## 2. Grouped root causes (measured)

1. **R1 — Camera-derived frame (Units 5–6).** `TURN` comes from camera rotations (`u5geom.py:13`, `camera_lookback.py:48`), so the grid Z is 55.8° from world Z. FAR comes from a camera axis (`u5geom.py:19`). Causes 18, 20/21 (disc), 24, 25 (in part), 15, 26/27 (U6).
2. **R2 — Two hub sources.** The arrows' rear point is FAR (`memory.py:182`, A01); grids and axes are at O (g3 spec). Causes 17, 24, 27.
3. **R3 — Grid life tied to words, not to the subject.** U4 alpha 504→545 (`apply_u4c.py:70–72`); U5 windows per word (A12). Causes 8, 9, 12, 14, 16, 17, 28.
4. **R4 — Stale or hard-coded anchors after moves; no clearance check.** `c1_u3_true_map_xy.py:45`, `c2_u4_cutter_world.py:53–60`, U4 card indicator order. Causes 7, 10, 11, 13.
5. **R5 — Sizes from one rule or one frame.** `apply_arrows.py:22` ×2 applied to every cone without a resting lift; `a03_u5_joint_light_world.py:34–41` sized from px at another depth. Causes 5, 6, 20/21 sphere, 29.
6. **R6 — Timing: holds and gaps not checked against narration.** U2 `sizeguide.py:83`, the U5 A/B time-map gap, camera holds. Causes 4, 19, 22, 23.
7. **R7 — Font overlap under even-odd fill.** Fraunces/Lora glyphs with overlapping same-winding contours. Causes 1–3.
8. **R8 — The audit's blind spot** (`motion_audit.py` G1–G7). This is why all of the above passed review.

---

## 3. Fix spec per group (objectively correct + how code proves it before any render)

**F-R1 One film frame.** Define `FILM_FRAME` once in `kit/` (new `film_frame.py`): Z = world (0,0,1), XY = world XY, X = world X. Every map point, grid, axis rod and shaft is built as `W(p) = HUB + p*S` with an identity basis. No camera rotation may appear in any basis. The 4D "fourth direction" for Units 5–6 is drawn along world Z from the hub; or, if the unit's meaning needs it, along a direction **perpendicular to all three shown axes in the picture**, chosen from data, never from a camera. Cameras are re-aimed at the world-frame objects; objects never follow cameras.
*Proof asserts, every frame of every unit, before render:*
- every grid object's world Z · (0,0,1) ≥ cos(0.01°);
- every grid's XY normal is equal across all grids on screen, to 1e-6;
- a static grep test: no `rotation` / `matrix_world` of a camera object read in any build script that places map, grid or arrow geometry.

**F-R2 One hub.** The grid origin, axis-rod crossing and every shaft tail are read from one object, `Hub | <origin>`, per origin. Arrows from the distant origin get their **own** grid at FAR when shown.
*Proof:* for each frame where a grid is visible, |grid.origin − tail(shaft)| ≤ 1e-4 u for every shaft attributed to that origin; dashed-axis crossing = grid origin ≤ 1e-4.

**F-R3 Grid life = subject life.** The grid window for an origin is computed: on from the first frame its arrows are on screen and named, off only when those arrows leave or the narration leaves that space (per-grid duration still decided per grid, per Hadi's grid concept). No alpha or scale dip on grid lines or axis rods while the window is open (contrast constant).
*Proof:* for each frame f, `arrows_visible(origin, f) ⇒ grid_alpha(origin, f) == 1 and axis_scale == 1`; violations listed with frame ranges.

**F-R4 Live anchors + clearance.** Leader/tether ends are evaluated from the live word/card object every frame (no constants). Any model placed at a data point gets a screen-clearance check against pins, shafts and labels (≥ 8 px). If it fails, the model sits beside the point with a leader, not on it. Card indicators move only after the card has widened.
*Proof:* |tether_end − word_anchor| ≤ 1e-4 per frame; bbox-overlap test, label vs label/pin/shaft/model, zero overlaps per frame; card slot k bbox does not intersect indicator/bracket before slot k opens.

**F-R5 Sizes in world units from one standard.** One head standard (cone base = 8.5× shaft width, per the arrow standard). Axis-rod heads use the same rule on their own rod width. Every cone rests on or above the surface: centre z − radius ≥ tray z + 0.001. Markers (hearth sphere) are sized in world units relative to the shaft length (e.g. ≤ 15%), never from px at another depth.
*Proof:* per cone, base/shaft-width ratio in [8, 9]; min z of the evaluated mesh ≥ surface z; sphere radius / arrow length ≤ 0.15; projected head size ≤ the agreed px bound on every frame.

**F-R6 Timing.** Every pause comes from the researched ranges (sentence 0.7–0.95 s, idea 1.1–1.5 s, rhetorical question about 1.6 s). Mid-sentence gaps above 0.95 s are forbidden. A picture whose subject is spoken about holds at least until the end of its phrase plus about 1 s. Camera holds longer than about 4 s while new content is introduced are flagged for a slow push or orbit around the world hub.
*Proof:* SRT/time-map check of gaps per sentence; object on/off vs phrase timing table; camera-matrix delta per frame (hold-run list).

**F-R7 Fonts.** Remove overlaps once with fontTools (`removeOverlaps`, which needs skia-pathops), save as `Fraunces_700Bold-merged.ttf` / `Lora_700Bold-merged.ttf` in the kit, and point the 3D text at them. Flat labels are unaffected.
*Proof:* contour scan shows no same-winding overlapping pairs for the used glyphs; evaluated text mesh has no interior boundary edges where none should exist.

**F-R8 Audit.** Add checks G8–G11 to `motion_audit.py`: G8 grid Z = world Z; G9 grid origin = shaft tails (1e-4); G10 grid on while its arrows are on; G11 label/model overlap = 0. Prove each check by running it on the current finals and confirming it catches the known bugs (#18, #24, #9, #10) before any fix. That is the "prove the check works" lesson.

---

## 4. Draft atomic jobs (one aspect, edit under 5 minutes each; rendering is last)

| ID | Type | One aspect | Skills to read first | Depends on |
|---|---|---|---|---|
| J0 | build (code) | Audit checks G8–G11 in `motion_audit.py`; run on the current finals; must FAIL on #18/#24/#9/#10 | worker_build, section_zero_standards | — |
| J1 | build (code) | `kit/film_frame.py` (identity basis, `Hub` objects) + static no-camera-basis test | worker_build, section_zero_standards | — |
| J2 | build | U5: replace TURN with FILM_FRAME in `u5geom.py` / `camera_lookback.world_frame` (geometry only) | worker_build, section_zero_standards, section_zero_unit_upgrade | J1 |
| J3 | build | U5: the fourth-direction FAR defined from data in FILM_FRAME, not the plate4 camera | same | J2 |
| J4 | build | U5: shafts' tails and grid origin from one `Hub` per origin (O, FAR) | same | J2, J3 |
| J5 | build | U5: re-aim the camera keys at the world objects (keep timing; O centred ±40 px on landing) | same | J2–J4 |
| J6 | build | U5: grid windows = subject windows (gaps f334–748, f881–1353, f1652–1743, f2226–2971; no fades while subject) | same | J4 |
| J7 | build | U5: hearth sphere radius in world ratio | same | J4 |
| J8 | build | U5: remove the 5.4 s mid-sentence gap (voice move only; music untouched) + bend arrives on "bend" | same + section_zero_narration_fal (timing only, no generation) | — |
| J9 | build | U5: camera holds f1399–1612, f1724–1978 → slow world-hub move | same | J5 |
| J10 | build | U5: B040 tray photo = the render from the same camera as the 3D overlay (or drop the overlay) | same | J2, J5 |
| J11–J14 | build | U6: the same as J2, J4, J6 and J7 for Unit 6 (see the U6 section for frames) | same | J1 |
| J15 | build | U4: remove the f504→545 alpha fade and the axis-rod 0.33/0.36 shrink; the grid stays until the fan leaves (about f1852) | same | — |
| J16 | build | U4: cutter model beside its pin with clearance (or leader) | same | J0 (G11) |
| J17 | build | U4: card widening before the indicator moves into slot 4 | same | — |
| J18 | build | U4→U5 join: one shared FILM_FRAME transform at the join (the U4 world grid equals the U5 grid) | same | J2 |
| J19 | build | U3: B023 history heads to the standard ratio + rest on the tray; lift the boat heads to the surface | same | — |
| J20 | build | U3: the tether end live from `Word \| speedboat` | same | — |
| J21 | build | U3: thread meshes shadow off (consistent with the copper line) | same | — |
| J22 | build | U2: hold `Right means larger` until the end of its phrase plus about 1 s (exit by f1725 at the latest, before "galleon"); U2 is locked, so this needs Hadi's go | same | Hadi |
| J23 | build | Fonts: overlap-merged Fraunces/Lora; point U1 3D text at them (U1 is locked, so this needs Hadi's go) | same | Hadi |
| F2 | research | Scan every extruded text object in Units 2–6 for Fraunces/Lora glyphs with overlaps | worker_research | J23 |
| R1 | review | Run G1–G11 on every edited scene, every frame; pass/fail table | worker_review, section_zero_standards | each build job |

Estimates: each job is one aspect, an edit under 5 minutes; its proof is a code/audit run, not a render. J2/J4/J5 touch shared geometry. If any one measures longer than 5 minutes, split it by object group and record the measured reason.

## 5. Render-batch plan (last step only)

1. No render until R1 (G1–G11) passes on **every frame** of the edited scene, and the static no-camera-basis test passes.
2. One render per unit window, merging all of that unit's edits:
   - U2: f1600–1760
   - U3: changed frames only (head and tether windows)
   - U4: f480–1873
   - U5: full unit (frame changes everywhere)
   - U6: per the U6 section
3. Splice into the unit; re-run the music, join and stitch check; deliver the joined Units 1–6.
4. One well-chosen still per fix as proof alongside the video.

---

## U6 section

Measured in `Direction-06-Ravi-v5g-baked.blend` and the mp4; detail in [FRAME-AUDIT-U6.md](FRAME-AUDIT-U6.md). Unit 6 starts at joined 7:26.2.

| # | Unit frames | Measured evidence | Root cause (file:line) | Group |
|---|---|---|---|---|
| 26, 27 | f1–671 | The 13 fleet arrows start at the common origin W(FAR) (`build.py:21, :170`). Grid #14 sits at O (`u6_grid_frames.py:57`), **1.023 u** away: **37.7 px** off on every frame. The dashed axes miss the hub by 21–28 px. The hub is 0.142 u off the grid plane, and the arrows tilt 7–10° out of it. Grid #14's Z is **55.8°** from world Z. | R1 + R2 (inherited from U5) | A |
| 26 (cards) | f145–766 | The longship and speedboat balls sit 5–6 px inside the AGE drum card. | `b11_drum_world.py:91` (`B11_DEPTH=scene`) keeps the old screen layout at the cluster depth, with no clearance check | C (R4) |
| 28 | gone from f672 | The grid exits on "So let's choose a different three" (`bake_u6v5.py:40`, `LEAVE14=672`) while the fan stays the subject until "Look at the houseboat" at f1349: **about 22 s with no grid**. | R3 | B |
| 29 | f1 to about f1340 | The camera looks down the line from FAR to the cluster (0.3° off axis), so every arrow points at the lens (164–176°). Cones are seen end-on: 2.4–11.5 px long on an 11–28 px base. The tip spheres (10.7–16.5 px, `build.py:172`) make each head read as a ball. | Camera direction chosen along the arrows, plus the tip-sphere marker | D (R5) + camera |
| 30 | f1915–1944 | Line widths are fixed in world units with no on-screen minimum. After an about 10× pull-back, the house lines are **0.06 px** and the fleet lines 0.09–0.12 px wide, so they break into dashes; the far fleet becomes a thumbnail "??" cluster. | No on-screen minimum for line width; wide-shot framing | D (R5) |
| X7 | f2220–2346 | Grid #17 is fitted to the house pins: its Z is **83.2°** from world Z and 59.9° from #14, and its centre is 0.500 u from the arrows' hub. So Units 4, 5 and 6 use **three different up directions**. | `u6_grid_frames.py` fit to pins (R1) | A |
| X8 | f2220–2290 | Grid #17 dims 0.31 → 0.21 → 0.115 after it appears (breaks the steady-contrast rule). | R3 | B |
| X9 | about f1650–2135, f2220–2346 | Sub-pixel lines (0.12–0.55 px) in the wide shot and the landing | as #30 | D |

**Decisions for Hadi from Unit 6 (not made):**
- Where the Unit 6 grid belongs: either at the common origin the arrows actually use, or keep it local at O and redraw the arrows from O while it is on. The older "no grid at the common origin" rule conflicts with his 20:24 "grid origin = arrows' hub" rule.
- Arrows must be rebuilt in FILM_FRAME together with the grid (`build.py:21, 134–138`), or a Z-up grid will match the world but not the arrows.

Extra jobs for Unit 6 (same skills as J2–J14):
- J24: drum cards clear of the balls by at least 8 px.
- J25: camera off the arrow axis (at least about 25°), so the cones read as cones.
- J26: minimum on-screen line width (≥ 1.5 px) or a closer framing at f1915–1944.
- J27: grid #17 rebuilt Z-up at the hub, constant contrast.

U6 render window: f1–2346 (frame and hub changes affect the whole unit).
