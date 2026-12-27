# Review brief — Unit 5 v5 (grid build)

Film: `unit5-ravi-v2/deliver/Unit-05-Ravi-v5.mp4` — **3095 frames**, 1280×720, 30 fps.
Reference: v3 encode (same length/audio). Numbers: `REFERENCE-NUMBERS.md`.
Run first: `python3 review_check.py 5` (this folder; one decode pass,
ffmpeg -threads 1; writes `out-u5/` frames, phone 400px, 4× crops, results.json).
Then judge the pictures below. Verdict per check: PASS / FAIL / FLAG + evidence.
Do not render, do not touch scenes. One ffmpeg at a time beside any render.

## Hard checks (script)
1. Format exactly 3095 / 1280×720 / 30 fps.
2. Audio identical to v3 encode (decoded PCM hash) and `u5-v2-mix.wav`
   unchanged (sha `ae21e127…`); loudness −14.77 ±0.3 LUFS, TP ≤ −1.
3. Unchanged frames vs v3 (encode noise only, mean ≤2.5): f1, f100, f303,
   f2995, f3050, f3095. Any real change here = FAIL (grid must not leak into
   photo01 or the end hold).
4. End hold f2995–3095 static; 5→6 join unchanged (mean ≈0.283, luma ≈0.026
   vs U6 f1; recheck against U6 v4 f1 when it lands).
5. f1962 glitch gone: lit-pixel step <5% across f1960–1964
   (v3 known-bad: −10.65% at f1962). Also eyeball phone-f1962.
6. Event C edges: no changed pixels >3 in the outer 4 px at f2927
   (85% shrink; lines dissolve inside frame).

## Picture checks (phone 400px first, then full frame)
7. A1 f486 "plane": restyled datum grid + pulse peak; faint is approved
   (plane ~8° edge-on) — FAIL only if a hard line end / oval boundary shows,
   or the old grille is still there under the new grid (double grid).
   Compare `origin-grid/prep/proofs/u5-A1-f0486-400.png`.
8. A2 f717 "next": same, pulse before the "boats?" question; check f880
   (grid gone / exit clean, no double-fade with photo02 fade-out 679–706).
9. B f1680 "local": new grid behind bend arrows, reads at 400px, arrows and
   labels on top, pulse on "local", clear of the "identical" sweep (~f1725;
   check f1706 crop too).
10. C f2927 "origin": grid fan + dashed Z ruler read at 400px at 85%,
    ring visible in motion if still is faint; gone by f2990 (phone-f2990),
    end hold and join untouched (checks 3–4).
11. Mask-boundary spots, 4× crops `crop4x-f0345/f0744/f1706.png`: look for a
    visible brightness step along the grid line where the label mask cuts it.
    Paper values ~2.2 / 1.8 / 1.9 per 255, limit 2. Visible at 4× only = FLAG
    with crop for Hadi; visible at phone size = FAIL.
12. Photo windows: photo01 f9–303 (phone-f0100/f0200: print only, no grid,
    no live-arrow ghost beyond the approved ~16% tint), photo02 f538–706
    (phone-f0620: B040 v3 print — faded grid, lowercase cards matching live
    Unit 4, underlines on the five example cards; FLAG the known faint grid
    lines at the photo's right edge, already reported). f538/f706 boundaries
    match v3 (script extra frames; diff vs ref in results by eye).
13. Arrowheads: no flicker. Scene-side proof already 0 jumps >8%
    (qa-kit.json v4; v5 bake key-time changes 0 — confirm in bake log).
    Spot-check houseboat/cutter heads f950–1140 stay equal/steady in encode
    (extract 3 frames if in doubt; heads small 17.5/19.5px = known FLAG,
    not a fail).
14. Join 4→5: U4 v4 last vs v5 f1, mean ≈1.491 / luma ≈1.254 (planned music
    restart; brightness step is Hadi's joined-film call = FLAG, not FAIL).

## Flags to carry to Hadi (not fails)
- A1/A2 faintness (approved), A1 mask step if visible at 4×, B040 right-edge
  lines, houseboat/cutter head size, end-on average arrow at C, bend speed,
  4→5 join step. Full context per delivery checklist; do not re-ask A–G.
