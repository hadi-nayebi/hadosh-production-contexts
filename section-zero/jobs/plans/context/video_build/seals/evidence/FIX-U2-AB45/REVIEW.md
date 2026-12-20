# REVIEW — FIX-U2-AB45 (B020→B021 seam #4, era-tag strip #5)

VERDICT: PASS

- reviewer: independent non-maker worker (FIX-U2-AB45 review)
- reviewed: 2026-12-19 ~23:15 EST, read-only (no JSON/assets/git touched)
- method: recomputed luminance (Rec.601 Y, 0.299/0.587/0.114) from the PNGs with PIL+numpy; corner patches 160×90 each corner; centre = x480–800, y270–450; pixel diffs before vs after; visual crops/zooms in /tmp/rv.

## 1. Seam #4 — PASS

Recomputed (after fix). cornAvg = mean of four corner patches. Δ = change from previous listed frame.

| frame | TL | TR | BL | BR | cornAvg | Δcorn | centre | Δcen | mean | Δmean |
|---|---|---|---|---|---|---|---|---|---|---|
| 03978 | 76.49 | 58.39 | 71.07 | 59.16 | 66.28 | −3.31 | 147.66 | −7.03 | 111.98 | −5.86 |
| 03981 | 75.43 | 57.56 | 70.08 | 58.31 | 65.34 | −0.93 | 145.94 | −1.72 | 110.54 | −1.45 |
| **03982 (cut)** | 75.19 | 57.42 | 69.85 | 58.15 | 65.15 | **−0.19** | 142.27 | −3.67 | 109.48 | **−1.06** |
| 03985 | 76.83 | 58.71 | 71.32 | 59.40 | 66.56 | +1.41 | 144.64 | +2.37 | 111.35 | +1.88 |
| 03988 | 79.70 | 61.09 | 74.03 | 61.80 | 69.15 | +2.59 | 149.80 | +5.16 | 115.21 | +3.86 |
| 03991 | 82.38 | 63.43 | 76.53 | 64.14 | 71.62 | +2.47 | 154.35 | +4.55 | 118.70 | +3.49 |
| 04000 | 82.70 | 64.17 | 76.70 | 64.60 | 72.04 | +0.42 | 155.12 | +0.77 | 119.63 | +0.93 |

Before fix, at the cut: cornAvg +3.26 (TL +3.65, TR +2.98, BL +3.41, BR +2.97), whole-frame mean +4.39, every 160×180 block +0.5…+6.5 — a uniform brightening pop.

- Corner step at the cut, after fix: TL −0.24, TR −0.14, BL −0.23, BR −0.16 (all < 0.5 levels). Criterion met.
- Whole-frame step 03981→03982: −1.06 (was +4.39). Felt/wood blocks change −0.0…−0.8; median centre-patch felt −1.11.
- The centre-patch −3.67 at the cut is not a fade: it is concentrated in 34,961 px (|Δ|>12) on the vessel/label row (y≈300–420) — the canoe/yacht/galleon labels and vessels are slightly softer in 03981 and crisp in 03982. That softness exists identically in the BEFORE frames (before/after 03981 differ only uniformly, meanabs 2.73, no structural change), so it is pre-existing B020-end content, not introduced by this fix. Visually (stacked 03981/03982) no pop is perceptible.
- Post-cut recovery is a smooth ramp: corners +1.41 (3 fr), +2.59 (3 fr), +2.47 (3 fr), +0.42 (9 fr) → ≈0.5–0.9 levels/frame, monotonic, settling to the before-fix level by 04000 (identical to before: 72.04).
- Pre-cut deeper darkening: corners at 03981 are 5.07 levels below the before-fix value (65.34 vs 70.41), whole frame −2.8. It ramps in smoothly from 03968 (identical to before) through 03973 (−1.2), 03978 (−3.9), 03981 (−5.1) and is mirrored after the cut. Reads as a deliberate, symmetric handover dip, not a problem. (Note: luminance.txt's "centre" column used a different patch than mine; corner and mean columns match my numbers to ±0.03.)

## 2. Strip #5 — PASS

- after/03973 and after/04101: the pale green rounded strip (x≈640–785, y≈175–190) and the vertical stub (x≈848, y 163–190) are gone. Cleaned area mean Y 162.79 (sd 3.82) vs felt just below 162.52 (sd 3.62) and to the left 160.90 (sd 3.67) at 03973; 158.51/3.51 vs 158.28/3.31 at 04101 — same level and grain. Before, the strip area averaged 155.80 / 151.79 (darker band).
- Row profile under the tag (x645–780, y160–200): tag edge 179→129→104 (shadow) → smooth rise 114,131,145,153,158,161,164 then flat felt 162–164. No hard edge, no halo, shadow kept.
- 6×6 block scan x800–866, y166–236 (stub area): 145–164, no column feature at x≈848.
- Tag, its drop shadow, brass keeper and red ribbon intact (zoom 4×, before vs after identical apart from the removed strip/stub). The small step in the tag's bottom outline near the ribbon is part of the tag art and present before too.
- era008 vs era008_clean (composited on magenta): area below the tag and left of the ribbon cleared; ribbon/keeper untouched; tag and its shadow band kept.
- Matches approved PDF P24–P26 (panels_v5 p23/p24/p25 opened): plain felt below "c. 1600", only the red ribbon hanging from the brass keeper.

## 3. Regressions — none found

Before vs after pixel diff (|Δ|>6 in any channel):

| frame | max | meanabs | px>6 | where | explained by |
|---|---|---|---|---|---|
| 03854 | 0 | 0.00 | 0 | — | identical |
| 03968 | 45 | 0.04 | 2912 | x640–861 y163–191 only | #5 |
| 03973 | 43 | 0.79 | 2904 | strip box only (+ uniform sub-6 vignette) | #5 + #4 |
| 03978 | 39 | 2.18 | 187,804 | full frame, uniform darkening, strip box 2730 | #4 + #5 |
| 03981 | 39 | 2.73 | 277,325 | full frame uniform | #4 + #5 |
| 03982 | 36 | 7.98 | 763,377 | full frame uniform | #4 (fade now 0.1168, vignette 0.12, carry 0.03) + #5 |
| 03985 | 35 | 6.06 | 550,574 | full frame uniform | #4 + #5 |
| 03991 | 41 | 1.73 | 2,934 | strip box 2659; 275 px on bright edges y≈600–680 | #5; residual fade-in darkening on bright edges (#4) |
| 04000 | 43 | 0.04 | 2834 | strip box only | #5 |
| 04101 | 41 | 0.04 | 2773 | strip box only | #5 |

Tag, ribbon, canoe/yacht/galleon, labels, slider rail and handle, [8] counter, leaf/key cards and the book all present and unchanged in shape/position (checked on 03981/03982 full frames and crops).

Gate captures: B020/03854 = after/03854 and B020/03973 = after/03973 (same sha256); B021/04101 = after/04101 (same sha). B021/03991 has a different sha from after/03991 but differs by meanabs 0.020 (strip region max diff 0) — equivalent re-capture. gate.json: B020 pass true G1–G7 true; B021 pass true G1–G7 true.

## Observations (not fix items)

- Pre-existing: vessel/label row slightly softer at B020 end (03981) than at B021 start (03982). Present before this fix; out of scope; could be checked by the U2 A/B worker if it reads as a sharpness pop at full speed.

## Files inspected (sha256)

```
a5690784345f7cd7fd64859dc441fe8ee2c99fba4ff55bf4d62161b2fec39b59  before/03854.png
cccff9b6a223905ea367fe0ea59ba02df84fec9d7fe717ccdc17625dd4532d5c  before/03968.png
37ac0b281746a54262e901288ee52be925836894752d139b6f10f6db0034b0c0  before/03973.png
345a03bc144d6c22957ac601da1a1a7c2eb928c0554425c218907a2d82a95037  before/03978.png
67aa1acc9c2297997ea990052cb285cd5efd55bee8d94228feacf6cb07c5b7a2  before/03981.png
ea997285571dbeb5ab9c55b9d336e10025b1feaca875a17619e1fba15f7c8e0c  before/03982.png
45e0874c4a78dec2d31c2bc0fedf98d04dd9e0c531a95c73298a63de3856e86b  before/03985.png
5322fbeb1606dbe6a05e5d5bc938866f584cb05860450cf5f6faa21eb57290ea  before/03991.png
bd5be5ead25a34c06d173f6a63083ac3067b7b4c0f5c382252d8e6ed73e426a1  before/04000.png
641d3f10ef49ae694ba9d8d0bf1182f81703fe6b0d8c5e6babc0d21bb07d8c5e  before/04101.png
a5690784345f7cd7fd64859dc441fe8ee2c99fba4ff55bf4d62161b2fec39b59  after/03854.png
311e791088ea6dc20d4fbdac74ef0dad2453d3a18b62e16f569c9e58ce546403  after/03968.png
6d7549bd192687022f5d044d76d45b9970000734b2ba7c0c0fec3d200aa6d077  after/03973.png
2e805290c967045128823f9c300f93bb818515524065ab9deabe69bb688751ab  after/03978.png
715f2336488b98dff8fda5423c06944fa76e02881647595e6d4b327885113516  after/03981.png
a9951aeb43d383be4ea58902f7b0ff7289dd9e7c29450fb09ae200eb59409446  after/03982.png
378d84b7f1ac709e39b5222e28614d5d873bfa950595920de99f8a4e570a8955  after/03985.png
0a58d4ebbd9f788cf8ccb7d04fdbd15cf0bf02fba1ea957173acd3a6a049d375  after/03988.png
a4779917bc3cd99eb20e6d2c6f08275f31d1297759654125ca2fa8777cc89b98  after/03991.png
fbb614e652fc2a7aa8148138d9e8edf62bfee2d7de93362e2df13642fe5d79b2  after/04000.png
227bda957c9d44e7e45bc29d834b0d8acd75d61d55945e3ed2d9095d233894c7  after/04101.png
c33e45703ddafe602800612b31f68e1b19088b7844b8cfd2fd05a443c29eb1d8  era008.png
1ab0ff7cd806a7e9ce8d54df814b64e52688bd3cb217f5e4e3e812203340cf8e  era008_clean.png
cc39ea70bf944bb0de468282fd980cd4c5ad682f5b0a39e2654fa9ec554fdc96  pdf_p24_26.jpg
4ff32b125c3ee5bc78c9928f01ed80b29b9377c62bf5a9ec1cc98315b3aeaae9  strip_ba.jpg
541c6e8c8a1d07deab917b1a70bf93e5437a283d17e65752fdd9f2cc1391bae2  luminance.txt
c5cd988b691c0bed3570077cdf6c510f554deb5c7f220168da3cb1c5c4fb04d1  section-zero/polish/plans/context/units/unit-02/panels_v5/p23.jpg
af4fbe0832b89426799f7c98912c7e7cd5893584f35a9f528d07e68cefeacd89  section-zero/polish/plans/context/units/unit-02/panels_v5/p24.jpg
d0cc53824245afd5de353c4695599f7f0ffa1a8758bda443205891d6de81d591  section-zero/polish/plans/context/units/unit-02/panels_v5/p25.jpg
4f037fe609d157194215f3d63e6ec7df595c7489899a6a7c36e07722fda62dcf  evidence/B020/03736.png
a5690784345f7cd7fd64859dc441fe8ee2c99fba4ff55bf4d62161b2fec39b59  evidence/B020/03854.png
6d7549bd192687022f5d044d76d45b9970000734b2ba7c0c0fec3d200aa6d077  evidence/B020/03973.png
27542c9bb62e2081c86528aadae8dfaef4a14d1ca56c8fa8e482ec617492861e  evidence/B020/gate.json
070fc3d7a620a316dfa04f38672df0fbf1e1978b1b7b255b539fb66e7968a8f1  evidence/B021/03991.png
227bda957c9d44e7e45bc29d834b0d8acd75d61d55945e3ed2d9095d233894c7  evidence/B021/04101.png
aab755021660e9ef8176dbac0ceeb918deec928285885fa76172dc36d014d290  evidence/B021/04211.png
e14f6cfc4e385e98c5bf18a0b5820be853cef876952beb028f179059baf8372e  evidence/B021/gate.json
```

Fix list: none.
