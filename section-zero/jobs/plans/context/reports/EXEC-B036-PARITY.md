# EXEC-B036-PARITY — B036 to cut parity (PLAN row 2440)
Branch `muse/sz-beat-B036-parity` @ `2b2708213db13fd87f12c95ac4107f2e0e198a0e` (base `muse/section-zero-polish@cc698c6`). Not live. Author Muse (Ravi).

## Root cause found (camera)
`Space3D.camera()`/`point()` sample at GLOBAL film time; node prims/time run node-local (film − 2.1333). The b036 camera keys were authored as local, so the drop ran film 248.60→253.37: it started 2.13 s before B036 and the world node opened mid-move (hard jump at 250.733), ~2 s ahead of the cut. Fix: all camera keys (eye/target/f/center) +2.1333 → move 250.733→255.503, shape unchanged.

## Changes (system/scenes/section-zero/b036-040.json, nodes.film[0] "b036-world")
- spaces.b036.camera.tracks.* keys +2.1333 s.
- prims: new `room-floor` plane (index 0; closes mid-move hole that showed the B035 layer as a ghost tray, also present in the base at film 251.75).
- I1 B035-frame plane (asset b036-b035) opacity local 248.5997→249.1197 (film 250.733→251.253).
- I2 12 B035 chip planes: staggered 0.25 s fades inside voice+0..+0.52 (plan said end at 250.635; B035's last frame contains them, so a pop would break continuity).
- I3 grid prims rgb(38,95,82) α0.47 w2; axes rgb(37,87,69) α0.67 w2; fade film 250.753→252.353.
- new `axis-arrow-size`, `axis-arrow-history` (rgb(28,79,80), w3, heads) — scene.py axis arrows.
- I4 new planes `ink-history`, `ink-size` (assets b036-inkHistory/b036-inkSize = assets/cut-parity/b036-040/ink_history.png, ink_size.png; Kalam Bold, ink 34,24,13, no plaque; generator make_ink_b036.py).
- I5 new `vec-speedboat(-halo,-dot)`, `vec-houseboat(-halo,-dot)`, `origin-dot` (scene.py colours/widths).
- I6 new `perp-size`, `perp-history` rightAngle at originBase, draw film 256.25→256.75, held to B039 fade. Placed at the origin (scene.py corners), not the speedboat foot.
- I7 walls (b036-wall_left/back) + room-floor `tracks.blur` 0→3 px film 253.3→255.5.
- assets: b036-inkHistory, b036-inkSize with sha256. `_readme` + every touched `_why` updated.

## player.js (generic)
Plane prims accept optional `tracks.blur` (px at 1x, scaled by device transform), applied as a canvas filter on the single composite draw. Video-agnostic; no B036 code. Absent track = identical output.

## Checks (renders: 22 frames, voice-aligned film = cut + 12.25)
- V1 side-by-side: sheets in hidden_files/exec/B036/ (A 250.73–254.23, B 254.73–257.73, handoff). Camera now matches the cut's pose at each 0.5 s (was ~2 s ahead).
- V2 settle (grey mean-abs vs cut, lower = closer): cut 242.0 52.8→23.6, 242.5 42.3→23.6, 243.0 18.7→11.2, 243.5 11.6→11.7. PASS.
- V3 colours: grid/axes/arrows = scene.py values exactly in JSON. Region means at 255.97 vs cut 243.5: table Δ(3,7,2), tray Δ(6,8,10), window Δ(12,9,10) — window is unchanged from base (pre-existing grade), 2 px over band.
- V4 B035 frames 249.5–250.6 (6 frames) vs before: max pixel diff 0. PASS.
- V5 phone 390 px proxies saved; ink/tray contrast 7.2:1 (≥3:1). PASS.
- V6 identity: 22 frames rendered twice, max diff 0. PASS. Validator: 0 errors, 24 warnings (same as base).

## Not done / follow-ups
- Speed axis: cut shows the vertical axis from the origin at voice+4.5 (film ~255.2); ours grows from sbBase at film ~256.5–258.1 and pops fully grown (points tracks run on global time, opacity on local). Same global/local bug moves the sb lift (263.38–265.38 global). Needs a B036/B037 points-track re-time job.
- Cut shows boat tags; skipped per Hadi rule (no tags while boat images are on screen).
- Cut grid is 9×7; ours keeps the traced grid for continuity with the B035 tray marks.

## R2 (EXEC-B036-PARITY-R2, 2026-12-11 19:37 EST) — branch commit 20f0e19 (parent 2b27082), not live
- Blank sheet cells were not render failures: sheet asked for round(t*30) frames that were never rendered (7537 vs rendered 7538). sheet_r2.py now refuses missing frames; full 0.5 s set rendered (16 B036 + 5 B037 + before row from pipeline/wt = base d36ccde).
- Speed axis: originBase -> axTopO [0.33644,-1.10585,0.93] arrow rgb(28,80,68) w4 head, opacity film 254.633->255.133 (cut 242.38 faint -> 242.88 solid; tip 131 px above origin at cut 243.48). Old sbBase->axTop line removed (axTop point dropped). Speed label right of the tip.
- Boat geometry (real cause of item 4, camera already matched): hulls at pin -/+1.09*camera_right (glaze scene.py:179), keyed on the 21 camera key times; settled values equal the old sbBase/hbBase, so B037+ unchanged after 255.503. Vectors origin->pin (registration pins) + leader pin->hull 2 px.
- sb/sbChip lift keys +2.1333 -> film 265.515-267.515 (were authored node-local; chip swap 267.315 now lands on the lift end).
- Boat name tags NOT added: Hadi rule 2026-12-11 10:15 (no boat-name words while boat images are on screen; B036 STATE "tags -> none"). Needs Hadi's call if the cut's tags should win.
- Window Δ: whole-frame Δ at settle (3,2,-1); window region (+9,+7,+7) only — asset/blur level of photo.png, not the JSON grade (grade is global from 129.8; changing it would move approved B021–B035). No change.
- Remaining vs cut: B035->B036 [6,2] chip larger than cut's at 251.2–251.7 (asset c62 scale); cut plaques vs our P048 ink (decided); grid 9x7 vs traced grid (decided).
- Checks: V1 sheets r2/; V2 settle grey meanabs 23.6/12.5/11.5 (before 42.3/18.7/11.6); V4 B035 frames max diff 0; V5 phone proxies r2/phone_390w_*; V6 identity 0 over 21 frames; validator 0 errors / 24 warnings (= base).
