# REF-U05-ARROW-COUNTS row21715 · 2026-12-13 16:06 EST

Method: opened each panel image full-size and counted distinct cone heads; cross-checked
against the render projection files (named tips) and shot spec where heads overlap.
panels_v5/ holds only p01-p11; P12-P15 counted in v5work/ov/ (desc_v5 source
v5work/render/pNN.png + overlay), P24 in v5work/pv/pv24.png + out/lettered/p24.jpg.

| Panel | Beat | Counted | Evidence |
|---|---|---|---|
| P6 | B050 | 13 boat heads + 1 speed axis (labelled) | panels_v5/p06.jpg |
| P7 | B050 | 13 boat heads + 6 ghost arrows + 6 dashed links + 1 speed axis | panels_v5/p07.jpg; ghost_only=[houseboat,coracle,canoe,runabout,hovercraft,speedboat] in v4work/shots_u05_v4.json panel 7 = 3 slowest + 3 fastest, matches desc_v5 |
| P12 | B052.1 | 13 tips, all in frame (x 0.295-0.855, y 0.129-0.812) | v5work/ov/p12.jpg; v5work/render/p12.proj.json 13 named tips + far_origin |
| P13 | B052.1 | 13 tips, all in frame (x 0.263-0.749, y 0.165-0.846) | v5work/ov/p13.jpg; v5work/render/p13.proj.json |
| P14 | B052.1 | 13 tips, all in frame (x 0.250-0.910, y 0.231-0.599); visually ~10 distinct heads, canoe/coracle tips 0.002 apart overlap | v5work/ov/p14.jpg; v5work/render/p14.proj.json |
| P15 | B053 | 13 tips, all in frame (x 0.116-0.880, y 0.370-0.593); side view, several heads overlap visually | v5work/ov/p15.jpg; v5work/render/p15.proj.json |
| P24 | B055 | reframe: tips in frame 13/13 in preview; all 13 + white average heads inside frame in lettered panel (no runabout/coracle crop) | v5work/pv/pv24.png ("P24 tips in frame 13/13"), out/lettered/p24.jpg |

P24 caveat (why B055 arrow cell stays mismatch): desc_v5 names source
v5work/render/p24.png and occ panels_v5/p24.jpg, but neither file exists
(render/ stops at p23, panels_v5/ at p11, ov/ at p20). The reframe is proven
in preview + lettered panel only; the v5 panel itself is absent and a fresh
re-check is still owed. No count invented.

REF.md changes: B050/B052.1/B053 arrow missing->ok, B055 arrow mismatch kept
with new evidence. Header cells ok38->41, mismatch14, missing14->11 of 66;
arrow ok7/mismatch1/missing3 -> ok10/mismatch1/missing0; rows unchanged
ok0/missing1/mismatch10. gaps_closed=0 json_writes=0 plan_ready=no.
