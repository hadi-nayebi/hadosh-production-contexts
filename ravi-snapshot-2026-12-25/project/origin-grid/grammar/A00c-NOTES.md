# A00c — Unit 5 v7 time map: one clock, synced to the voice (Dec 24, 2026, ~15:50–16:10 EST)

## Cause
1. **The curve sagged, not the clocks.** `u5_timemap.py` drew a Fritsch–Carlson cubic through sparse anchors. Its
   interior tangent is a harmonic mean of the neighbouring slopes. Beside the short steep G1 segment
   (f1593→1600 covers 43 old frames) the tangent at f1593 came out ≈4.6, not 1, so the 1,592-frame "unchanged"
   stretch f1–1593 sagged up to **296 frames (≈10 s) behind the voice** at f1062 (camera clock 214 f). The hold
   borders (tangent 0) did the same over f2113–3036 (**up to 132 f**). Each clock sagged by a different amount,
   which is where the "two curves" gaps came from: 51 f near f1593–1742 (A02) and 16–49 f at Memory 02 (A09) —
   that one is entirely the sag, since f1–1593 should be identity on both clocks.
2. **Prefix clocks.** J50 copied `ab/ab-timemap.json`, which put `Camera`, `Common` (common run) and `Distant`
   (hearth) on a clock that slides through the A/B/C line. Common run and hearth were lens-pinned
   (`stage.screen`), so they had to follow the camera to stay on their pixel. They belong to the bend beat, so
   once they're world objects (A01–A03) they have to run on the arcs' clock.
3. **Warps were spread across words.** G2 (+9) was spread across old 1647–1727, over "bend them at the local
   origin.". G6 (+10) was spread across old 2905–2995, over "origin." / "As". So words landed up to 4–5 f off.

## Fix (files)
- `timewarp.py` (new, shared by `u5_timemap.py` and `stability/atomic/u5_world.py`):
  - At each anchor the tangent is the slope of the longer neighbouring straight run, so long stretches play
    exactly linear.
  - Holds get a 4-frame quadratic ease taken out of the hold itself (worst offset 0.5 f, inside silence).
  - The F–C limiter keeps every segment monotone.
  - A prefix clock equals the default curve exactly outside its window and joins it C1.
- `u5-timemap-v7.json` (old copy kept as `timemap-backup/u5-timemap-v7.pre-A00c.json`):
  - Prefix clocks are now Camera only. The window is (1593, 1831): the camera slides during the line and has
    finished by new f1723, before "Or" at f1742.
  - Warps now happen only inside the voice pauses:
    - G2: old 1690–1713 → new 1785–1817.
    - G3: old 1757–1781 → new 1861–1893.
    - G6: old 2928–2954 → new 3059–3095.
  - G4 and G5 are holds that already sit inside their pauses, so they are unchanged.
  - The total is still 3236.
- `u5_timemap.py` asserts that only objects of type CAMERA may use a prefix clock, and logs which objects matched.
- `stability/atomic/a02_u5_joint_world.py` now runs when no `Common` prefix exists.
- Proof: `check_timemap_a00c.py` (pure Python) → `check_timemap_a00c.log` = **OVERALL PASS**.
  - All 289 word onsets show their v6 picture frame on the default clock, error 0.000 f.
  - The camera clock equals the default clock outside (1593, 1831), gap 0.
  - f1–1593 is identity, and f2115–3059, f3095–3236 and the other straight runs are exact.
  - Both maps are monotone, and w(3236) = 3095.
  - Slowest picture speed inside the pauses is 0.58×.

## Frame constants that change (content-equivalent frames on the fixed map)
| Item | Was | Now | Note |
|---|---|---|---|
| B_ARRIVE (joint reaches O, t 56.27 s) | 1789 | **1785** (exact 1784.1) | now lands on "origin." (1774–1785), restoring item 25 |
| Rest at O | 1789–1948 (A02) / 1789–1958 (brief) | **1785–1958** | A02/A03 compute this at runtime from `u5_world`; only comments are stale |
| Joint moves | 1575–1788, 1949–2090 | 1551–1784, 1958–2100 | runtime |
| A01 memory/joint split (t 33 s) | 990 | 991 | runtime |
| C1 open (after the 88° turn) | 1458 | turn really runs **1263–1354** → open ≥1355 (re-derive) | camera json was from the sagged base149 |
| C1 exit (slide start) | 1612–1650 | ≈1616–1652 (re-measure) | |
| C2 | 1989–2353 | same content = **1980–2225**, if C2 was picked from the base149 picture | re-derive from its words |
| A08 fleet window | 2177–2630 | **2122–2539** | |
| C3 / landed / G5 look-back | 2972–3123 / 3075 / 2972–3236 | content shift ≤3.9 f | re-check G5 hold pose at f2972 |
| A1/A2 (303–537, 694–880) | v6 frames | unchanged, now really on their content (the sag had moved the picture under them by up to ~200 f) | |
| u5-camera-existing.json, CAMERA-J57b checks | — | **re-dump from the fixed base and re-run `check_camera.py`** (A1/A2 slivers f423/f694, C1, C2, B were all measured on the sagged camera) | |

## Knock-on
- **J21 A/B/C clips** were rendered from `Direction-05-AB-base149.blend`, which was built with the sagged map.
  At the clip start (f1440) the picture is about 160 f (5 s) behind the narration, and objects and camera are
  out of step with each other. This closes to 0 by f1593. From f1593 to 2148 it is off by up to 12 f.
- **A00** has to build the v7 base with the fixed `u5_timemap.py` + map (output `Direction-05-Ravi-v7-base-3236.blend`).
  Any base built before this fix has to be rebuilt.
- `grammar/words-u5-v7.json` is stale (3330 version). `g3` rewrites it on each run. `ab/words-u5-v7.json` is the
  3236 one.
- Intentional fast passages, unchanged from J50 and inside the silence before "Or" (check in the R1 motion audit):
  - Default content old 1593–1636 plays in new 1593–1600, up to 8.9× speed.
  - Camera content old 1593–1646 plays in new 1593–1608, up to 5×.
