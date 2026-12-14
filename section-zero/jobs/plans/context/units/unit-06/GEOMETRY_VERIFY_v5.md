# Unit 6 v5 geometry verify — independent, CTXREV-1713-1214 2026-12-14 17:21 EST
Non-producer (builder row 53008 dispatcher). Measured from desc_v5.json + panels_v5/spec_p01..p20.json + panels_v5/p*.jpg + blender_u06_v5.py/panels_v5.py, not from builder claims.
- View class (53609): desc_v5 20/20 panels view:local, 0 global.
- Straight/origin (53609): 20 specs, 315 arrows, 0 bend/curve/control keys; blender_u06_v5.py:89 draws every arrow straight from origin (marker_at where set, P15-P20); P01/P13 opened: arrows converge on ghosted origin marker, no bent shafts. 0 local panels curved/offset.
- Grid (53649): 20/20 specs carry grid radius3.4 step0.5 col[107,112,128] w0.0035 (=0.12r); blender_u06_v5.py:71-87 emission 0.55*f^2 monotonic falloff, no sharp edge; P01/P13 grid fades to void. House/boat return P15-P20 grid centre = marker_at.
- Palette (53689): panels_v5.py imports palette_v5.json (GRID/widths from PAL); check_v5.py ALL CHECKS PASS incl palette_check ratios 0.400/0.117, axis sat0.167 grid0.160 concept min0.474, min deltaE24.8; spec widths concept0.03 axis0.012 grid0.0035.
Verdicts: 53609 PASS, 53649 PASS, 53689 PASS (panel clauses measured on renders, L-823). PDF assembly/fresh-check of lettered pages remain builder row 53008/53129.
Critique (non-producer, P01/P13): clean dark void, saturated concept arrows read at phone size, cream tags legible, grid quiet. Weak: P01 vertical axis exits top edge beside hovercraft tag (axis head cropped) — curiosity in B057.md.
