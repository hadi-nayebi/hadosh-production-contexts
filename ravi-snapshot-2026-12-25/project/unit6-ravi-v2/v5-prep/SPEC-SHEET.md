# Unit 6 v5: builder's spec sheet for each grid event (REVIEW-BRIEF-PER-GRID format)

Job J07, scene prep only, no render. Base: `Direction-06-Ravi-v4b.blend` (delivered v4b, not modified).
Output scene: `unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5.blend`. Bake script: `bake_u6v5.py`, log: `bake-u6v5-log.json`.
Frames are Unit 6 frames (2,346 frames, length unchanged). Word frames come from `origin-grid/timing/words-u6.json`.
The measured values are filled in from the bake log, in the MEASURED section below.

## #14 · G-MAP · boat-map local grid, continuing from Unit 5
**Construction superseded by J57c below (world-fixed); timing/exit/axes-leave unchanged.**
- **Space:** local (the boat map's local origin), from f1 until the camera leaves the map after "a different three." (f669). The camera is static over f1–547 (origin on screen at 640,360 on every probed frame).
- **Origin role:** local. The origin is where the scene's three dashed axes meet (screen centre, the hub where the mean arrow is seen end-on). It is pushed ×1.12 along the camera ray so it sits behind the star; screen position and size are unchanged.
- **Orientation:** XY = the scene's Axis 0 / Axis 1 lines (the same plane the axes show at f505–594). No kit Z axis, because the scene's own Axis 2 is the Z here, and it matches the Unit 5 landed-map spec, which also has no kit Z axis.
- **Size:** L = median pin distance on screen (196 px at f547) ×1.12 depth. This is the same rule as delivered D2.
- **Timing:**
  - **appear** = 1 − (U5_END − U5_LM_APPEAR) = −179 in phase; baked as **appear −60**. Every kit state channel (lagged line growth ≤ appear+54, rest colour at appear+60) is at rest by then, so the f1 state is identical and the bake is 120 frames shorter. The grid is already full and held at f1, in the same phase as Unit 5's landed-map grid on its last frame. Unit 5 v7 is 3,330 frames and its landed-map grid appears at f3150, per `g3_build_u5v7.py`.
  - **Pulse:** one pulse on "dimensions", declared word f555 (from the brief), peak f559. Word timings put "dimensions" at f558–568; see flag F3.
  - **Exit:** starts **f630**, in the silence after "once." (f583) and before "So" (f634). It is gone at **f672**, just after "three." ends (f669). The grid stays while the narration is still about this map ("…picture three dimensions at once.") and leaves as "So let's choose a different three." moves on.
- **Axes leave with the grid:** the alpha keys of the 60 dashed-axis pieces after f560 are rewritten (alpha only, nothing else). They hold their f560 value until f630, then ease (auto-clamped Bézier) to 0 at f672, together with the grid exit. This replaces v4b's axis fade at f560–594, which only existed to match the old D2 exit.
- **Contrast:** `cap='event'`, one luminance cap for the whole event. The cap is one constant for the continuous Unit 5 → Unit 6 event; see the cap section.
- **Why:** the view is in the boat map's local space from Unit 5's landing until Unit 6 chooses new axes, so the grid holds there without restarting. The "dimensions" pulse is the moment the narration names the three directions of this map.

## #15 · no grid (TASTE, per plan)
f700–1300: price, capacity and time aboard. The cards and labels fill the frame. Nothing is baked.

## #16 · no grid (TASTE, per plan)
f1380–2079: the houseboat step and the copy back to the common origin. The arrows and labels carry it. Nothing is baked.

## #17 · G-LANDING · house local grid
**Size/brightness superseded by J57c below (world L, fixed floor, never shrunk); origin/axes/timing unchanged.**
- **Space:** shared → local. The camera lands on the house map as "The direction we followed was its average." is spoken (f2220–2300), and the view stays in house-local space to the last frame. The House mean point is at screen centre at f2290 and f2346.
- **Origin role:** local, at the House mean point (the house map's local origin, where the average arrow is seen end-on).
- **Orientation:** the floor-area (screen-right) × age (up) plane of the house map. It is fitted by least squares from the 12 home pins against the placements `build.py` uses (`end + endq@(dx, −dy, 0)`). The fit error is in the log. No kit Z axis: Unit 7's B068 raises this grid's Z axis later.
- **Size:** L = median distance from the house mean point to the home pins (world units).
- **Timing:** appear **f2220** (on "direction"), built centre-outward and full about f2256. No pulse, because Unit 7 pulses it on "local map again" (B066). There is no exit inside Unit 6: leave is declared at frame_end + 45 (exit starts at frame_end + 3), so the grid is held at full on f2346, the frame Unit 7 starts from.
- **Contrast:** `cap='event'`, measured from the dimmest on-screen house shaft over the held frames.
- **Why:** the plan says a grid shows only once the view is in its origin's space. The landing is that moment, and the grid then carries into Unit 7.

## Music
There is no audio in the scene. The Unit 6 music in-point is a single parameter in `music-inpoint.json`. It currently reads +7.8333 s, which is provisional until pacing-v2 sets Unit 5's final length.

## MEASURED (bake 13:26–13:59 EST, Direction-06-Ravi-v5.blend, bake-u6v5-log.json)
| probe | grid max /255 | p99 | lit px >2 | edge band max (outer 3 px) | verdict |
|---|---|---|---|---|---|
| f1 (join) | 49.6 | 29.9 | 20,660 | 0.0 | PASS |
| f555 ("dimensions", pre-peak f559) | 49.6 | 29.7 | 19,736 | 0.0 | PASS |
| f640 (exit, starts f630) | 43.0 | 25.3 | 15,056 | 0.0 | PASS |
| f2290 (house, full) | 148.5 | 125.5 | 32,704 | **79.9** | **FAIL edges** |
| f2346 (last frame = U7 start) | 148.5 | 125.5 | 32,703 | **79.9** | **FAIL edges** |

- #14: one constant cap, floor 0.10796 (U6 f70–397 dimmed shafts) → grid visible but faint (max 49.6/255), steady f1→f630. Pulse peak f559 (word 555; measured "dimensions" 558–568), ring 551–605. Exit 630→672. Edge-on min 90° (flat-on plane, not slanted).
- #17: house frame fit error 1.0e-5 rel, X⊥Y 90.0002°, X/Y length 1.000002 (frame is normal, not slanted; edge-on min 71°). L = 0.03409. Event floor 0.356 (house shafts) → grid max 148.5/255, far brighter than #14, and its lines run to all four frame edges.
- Existing animation: only the 60 axis alpha curves changed (key_changes 60); 10,766 old D2 grid objects removed.
- U6 #14 frame expressed in U5 world at U5 f3330: u6-frame-in-u5.json (screen origin 640.0,360.0; same lens/sensor).

## FLAGS
- F1 (blocks join): U5 LM grid frame ≠ U6 #14 frame on screen (~37 px off the hub, different orientation/size). Fix in U5: use u6-frame-in-u5.json and floor 0.10796.
- F2: #14 cap 0.108 is faint (49.6/255). Alternative 0.49073 = brighter than the dimmed shafts f70–397. U5 LM must use the same value either way.
- F6 (fails brief): #17 edges 79.9/255 (limit 3) and brightness 148/255. Needs a re-bake of #17 only: L about ×0.5 (lit area inside frame, dissolve before edges) and a cap matched to the dimmest house shaft as rendered. Not done: rerun waits on J39 kit speed-up / parent's go.

## J47 (Dec 24, 2026): #17 re-bake script prepared, not run
`rebake_u6_17.py` (compile-checked; `--estimate` pure-python). J40 runs it in the slot after J42.
- Shared-object constraint: the kit keys one object set per prefix and clears its animation, so
  `bake_objects([s17])` alone would wipe #14. The script re-keys #14 with its spec frozen from
  `bake-u6v5-log.json` and asserts its probes are unchanged (49.6/49.6/43.0, edge 0); only #17's
  spec changes, axis keys untouched, non-grid curve changes asserted 0.
- Size: scale computed from the projected fade ellipse at f2290/f2346 (ellipse inside frame, 8 px
  margin, capped at 0.5; expected ~0.42). Exactly x0.5 would still cross the top/bottom edge at
  rho~0.81 (~20% brightness) because EY=1.82L and L~460 px on screen. Env `L17_SCALE` overrides.
- Brightness: floor set from the dimmest house shaft AS RENDERED (grid-off renders f2290/f2346,
  shaft patch delta over local background), floor17 = dimmest_delta/440 (calibration measured:
  #14 459, old #17 417 delta-per-floor). Env `FLOOR17`/`CAL17` override. Probes assert
  edge <= 3/255 and grid_max <= dimmest shaft delta x1.15 at f2290/f2346.
- Fast bake with progress; timeout from measured rate: state_change #14=99 + #17=61, x1.6
  camera/label allowance = 256 frames, 1.9 s/frame (J33), x1.5 + 180 s save/probes = 909 s.
  Runner: backup v5, run to `Direction-06-Ravi-v5-rebake17.blend`, promote only on REBAKE17 PASS.

## J52 — Unit 6 v5 render+mix prep (Dec 24, 2026; no slot taken)
- Runner: `run_u6_v5.sh` (J08 runs it after J40 REBAKE17 PASS). One bounded
  `flock -w 3600` on render-slot/blender.lock, Blender `-t 2`, scene
  `Direction-06-Ravi-v5-rebake17.blend` (or promoted `Direction-06-Ravi-v5.blend`
  only if rebake17-log.json says PASS), unit's own light renderer
  (`work/project/unit-06/export.py`, SLOTS 1-2346), timeout 1200 s
  (v2 full render measured 270 s). Picture verified 1280x720/30fps/2346f
  before mux; video stream-copy, AAC 256k/48k like v4b.
- Mix: `build_u6_v5_mix.py` (audioenv python). Voice bit-identical
  (`music/qa/u6-voice-moved.wav`). Music: one continuous clean run, in-point
  shifted +4.7 s for Unit 5 v7's 3236 frames (P6=8027464, was 7801864);
  only volume changes (existing u6 envelope unchanged, starts -24.84 dB floor,
  ends exact silence). Recording margin after unit end 16.59 s.
  Loudness: ebur128 measured, single gain to v4b's -14.76 LUFS only if off
  by >0.5 LU, true-peak cap -1 dBTP. QA -> u6-v5-mix-QA.json.
- Deliverable `deliver/Unit-06-Ravi-v5.mp4`; runner refuses overwrite, v4b untouched.
- Verified J52: bash -n + py_compile clean; mix --dry-run inputs valid
  (bed peak 0.096, mix peak 0.808). Not proven: real render/mux (J08).

## J57c (Dec 24, 2026 15:02/15:04 Hadi; FIX-SPEC.md): world-fixed grids, scripts only, no bake
J56 cause: #14 was a screen frame (origin = on-screen axis crossing pushed x1.12 toward
camera, 0.156 u off Unit 5's O; L from pin pixels; axes skewed 41 deg). #17 axes were a
good world fit (90.00 deg) but size/brightness were screen-derived (J47 ellipse shrink,
rendered-shaft floor). All screen-derived placement/size/brightness inputs removed from
`bake_u6v5.py` and `rebake_u6_17.py`; frames now come from new `u6_grid_frames.py`.
- #14 rebuilt at Unit 5's local origin O = W(0,0,0) = (3.792702, 2.224241, 1.026972),
  axes g.AX, L = Unit 5 landed L = 0.040438 world units (was 0.006022, x6.72), carried
  into Unit 6 coordinates through the existing join map T (u6frame_in_u5.py
  T = M5 @ M6.inverted()). T recovered from u6-frame-in-u5.json vs the old bake log is
  identity to 8.4e-8 (shared world coordinates, join cameras coincide); the measured T
  constants stay explicit in u6_grid_frames.py. Asserts in code: origin diff vs Unit 5
  <= 1e-4, axes <= 0.1 deg, pairwise 90 +- 0.1 deg, spec origin/axes constant (not
  callable). Timing unchanged: appear -60 (phase vs U5 3236/LM 3075), pulse 555, exit
  630-672, dashed axes leave with it.
- #17 keeps world-fit origin (House mean point) and axes; L = 0.034088 world units
  (median pin distance), NOT shrunk. Brightness = fixed world constant GRID_FLOOR
  0.10796 for both events (same value as #14's agreed continuous-event cap, grid max
  ~49.6/255; one grid vocabulary, no rendered measurement). cap='event' both.
- Frame-edge clearance is a framing question, never a shrink: rebake probes log
  edge_band_max as `edge_flag`; PASS gates on world-spec asserts, untouched non-grid
  curves, grid presence. Expect #17 edge still > 3/255 at f2290/f2346 (was 79.9 at the
  old brighter floor; dimmer now) until a framing decision. F6 is thereby reclassified
  from re-bake-shrink to framing; F1/F2 are closed by construction (one shared world
  transform, one floor), subject to J40 bake + review.
- Screen consequence to judge on the joined film (measurement only): at f1 the #14
  origin sits where Unit 5's last frame put O, ~(615,388) px, i.e. ~38 px off Unit 6's
  miniature hub at (640,360), and L spans ~259 px along x. That is the world-fixed
  result; if it reads wrong against Unit 6's arrows it is a framing/scale decision for
  Hadi, not a screen re-pin.
- J40 runs `rebake_u6_17.py` (both specs, fast bake, timeout from 2.11 s/frame measured
  J42: `--estimate` prints it); promote only on REBAKE17 PASS. No bake in J57c.
