# W06 — U5-06 arrowhead accent on "direction." (F222)
- apply.py: u5lib.add_glow(P=222, peak **0.3**) on all 13 `Head | <boat>` colour curves (frames 217–235 change; render 216–236). Cutter is alpha 0 here, so 12 heads visibly glow.
- Proof render F222: mean head luma **+28.5** (min +25.3), 1/1757 px saturated; F215 pixel-identical. Peak 0.5 gave +41.9 but 166 px clipped and heads nearly matched the paper.
- Code: other objects' signature identical; two fresh copies identical; re-run refused by guard; full peak lands F222 (±0), holds to F228; alpha/transform untouched.
- Caveat: on cream paper the amber lightens heads toward the background (head−paper contrast −53 → −25); reads as a warm flash, not a brighter shape. Taste call for Hadi; W27 should check contrast, not only luma step.
