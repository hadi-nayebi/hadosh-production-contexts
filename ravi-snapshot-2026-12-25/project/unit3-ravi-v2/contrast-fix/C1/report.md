# C1 — galleon-arrow glow contrast fix (Unit 3 v2, "direction.", scene 1518 / output 1508)
- Changed only the glow colour in `apply.py` (copy of W3_apply.py): AMBER (0.922,0.521,0.125) → deep ember (0.440,0.090,0.0), PEAK 1.0, same envelope keys 1514 / 1518 / 1520 / 1526, same fold into Bounce colour (strength 0.36).
- Why: target sRGB ~184,98,18 at peak; added linear = target − rest (0.479,0.122,0.006) − (0.061,0.032,0.011), blue clamped to 0, corrected 0.95/1.0. The arrow now lights up a warm burnt-orange instead of bleaching into the cream.
- Result (one-frame render, try 1): arrow median sRGB 183,100,41 = **3.49:1** on cream 246,228,193. Rest (v1) 70,50,28 = 9.67:1; old v2 248,196,111 = 1.28:1.
- Isolation: before/after dump of all 7,045 F-curves/material inputs/slots — only the three Bounce-colour curves of the W3 glow material differ; key frames unchanged. Pixels outside the arrow differ only at codec-noise level vs the delivered v2 frame (229 px >30 levels, edges).
- One try, no adjustment needed. Picture-03-Ravi-v2.blend untouched; edits in `work/project/opening/Picture-03-C1.blend`.
