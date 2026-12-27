# C4 · Unit 4 · Ravi v1 · photo moment on "keep" (U4-28)

## What changed (original Unit 4 local frames)
- All photo-moment keys shifted **+7 f as one block**, Unit 3 v2 W5 pattern:
  - B040 viewfinder (+ "02" tag/corners via parent): 684/699/704/705 → **691/706/711/712**
  - Flash: 698/699/710/711 → **705/706/717/718** — flash plateau F706–717, snap off **F718 = "keep"** (was F711 = "Let's")
  - Shutter blades (both): 700/704/709 → **707/711/716** — blades fully closed F711
  - B040 | Photograph ON: 710/722 → **717/729**
- Photograph exit → kit 14 f: **781 → 795**. As in W5 the OFF end key stays at F795 (inset still clears on the original frame, render range F684–800 stays valid); only the exit start moved 783 → 781. Measured original exit span was 12 f (783→795), inventory said 11 f. Hold at full size F729–781.
- Material `B040 | Photograph`: `capture_frame` 700 → **707** only; packed texture untouched.
- Note on "flash peak": the flash is a plateau (scale 1, F706–717) ending on "keep" F718; the blades-close instant is F711. Landing blades-close itself on F718 would need +14, not the specified +7.
- Shutter sound not touched (C5/coordinator).

## exposure.py / verify_print.py (hardcoded frames — equivalent check in code, shared scripts NOT edited)
- `exposure.py` hardcodes Unit 4 `peak=704`, `frame=peak-4=700`, photo on `peak+6`, off `peak+79` (12 f). New equivalents: peak **711**, capture **707** (= peak−4), on 717 (= peak+6 ✓), off start 781 (= peak+70, 14 f — deliberately not peak+79/12 f). Do not re-run exposure.py as-is: it would re-pack at F700 and reset `capture_frame` to 700. If it is ever re-run, its peak must first become 711.
- `verify_print.py` hardcodes `frame=700, hold=724`, tile checks at 722/724/783. New equivalents: frame **707**, hold **731**, tile checks **729/731/781** (photo scale = 1.0 at all three, verified in code). Its pixel render was not run (no-render rule); the code proof below covers why the packed photo is still correct, and the coordinator's batch render F684–800 covers the pixels.
- Packed photo is still the last clear frame before the shutter: at new capture F707 the blades are at their open key (y = ∓2.21), viewfinder and flash are full — exactly the relative state of original capture F700 (peak−4 both times), and **0 of the non-photo channels differ between F700 and F707, with 0 keys in (700, 707]** (all 1658 fcurves checked, incl. camera/materials), so the scene behind the exposure is identical. Packed image 1280×720, sha256 `6814e372…ada57` unchanged and matches `capture_sha256`.

## Code verification (no render, `-t 1`)
- Before/after fcurve dump (`dump.py`): 1658 curves both sides, **15 changed, all on the 5 keyed photo objects**, none added/removed; sampled values of every shifted channel are exact +7 copies (max error 0.0), photograph ON likewise.
- `curve_scans.py` F680–810 before and after: 0 blinks, 0 effective blinks, 0 overshoot, 0 exit drift. Touched scales stay within [1e-5, 1.0]; exit F781–795 monotonic decreasing to 1e-5 and stays there past the end (checked to F810); no stale/leftover keys (key lists asserted exactly in apply.py).
- apply.py idempotent: second run delta 0, curves identical. It asserts the exact original (or already-shifted) key state and fails loudly otherwise; touches only the objects/material above.
- Test blend: `work/project/opening/Picture-04-C4.blend`. Render range for coordinator: **F684–800**.
