# C3 · speedboat-arrow shimmer on "perpendicular" (scene 3976 / output 3932)
- Same 24-ring + arrowhead sweep, same w(f) envelope and key frames 3965..3987 (LINEAR); only colour/strength re-keyed in place by `apply.py` (w recovered from W2b strength, stored as `c3_w`; rerun = 0 changes; 0 changes outside the 25 materials' window keys).
- Was: cream band at strength 1.48 → 252,230,165 = 1.01:1 on the cream table (a gap). Now: strength held at 0.36, Bounce colour → hot-orange glint (linear 1.040, 0.024, 0.000 at peak), i.e. light ON the arrow, R up, G/B down.
- Try 1 (target 228,72,12): band median 214,73,33 = 3.40:1, but brightest 10% 243,80,40 ≈ 2.8:1 → retuned once.
- Try 2 (final, target 219,66,12): band median 208,69,34 = **3.59:1** (rest arrow 190,74,35 = 3.91:1), brightest 10% 236,75,47 ≈ 3.0:1; ΔE76 vs rest = 9.6 (clearly visible as a brighter, hotter streak; try 1 was 11.4).
- Blue cannot go below rest: emission blue is clamped at 0 and the diffuse Body carries it.
- Edit 59 s + verify 38 s (under 5 min); renders 38.6 s (+38.7 s queue) and 40.3 s; total 4 min 40 s vs 10 min estimate.
