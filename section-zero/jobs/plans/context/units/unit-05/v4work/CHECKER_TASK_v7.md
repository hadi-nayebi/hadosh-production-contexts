You are a FRESH, independent checker for the Section Zero Unit 5 storyboard v4 (a comic-style storyboard PDF of one unit of an explainer video about how language models place words as directions/arrows in space). You did not build it. Be strict: the previous checker passed v3 "27/27 CONFIRMED" and the director (Hadi) rejected it on sight. Your job is to find what is wrong, not to approve.

Inputs (all local files):
- Lettered panels (what the PDF shows): ~/workspace/section-zero/polish/plans/context/units/unit-05/out/lettered/p01.jpg … p27.jpg
- Per-panel spec with the exact spoken lines (balloon text) and intended picture ("moves"): ~/workspace/section-zero/polish/plans/context/units/unit-05/desc_v4.json (key "panels", fields panel, beat, balloons, moves)
- The checklist you must apply: ~/workspace/section-zero/polish/plans/context/units/unit-05/FRESH_CHECK_PROMPT_v4.md (read it fully)
- Style reference the director ticked ✓ (film style): panels P10, P11, P12 (out/lettered/p10.jpg–p12.jpg).
- The correct source photograph for P2/P3 ("Remember this photograph?"): ~/workspace/section-zero/polish/work/u04-staging/system/scenes/assets/opening/muse/b031-035/J0065-snapshot-6322.webp
- Director's annotated rejection screenshots of v3 (to know what he hates): ~/workspace/user/files/tempFileForShare_20261213-033818_6_sqfq.jpg, tempFileForShare_20261213-034045_7_fw7o.jpg, tempFileForShare_20261213-034141_8_c6bn.jpg, tempFileForShare_20261213-034230_9_m7gu.jpg, tempFileForShare_20261213-034502_10_n2nx.jpg

Director's rules (03:47 EST): real 3D high-quality arrows (lit tubes + cone heads), never flattened 2D, never 2D fans; local spaces = arrows running together from a far origin that BEND NEAR THE LOCAL ORIGIN into different 3D directions (up/back/down/sideways), like a bundle from the left splitting inside a small 3D ball; no flat planes/boards/shaded areas; film style of P10–P12 (dark void, glowing coloured arrows, soft halo at the origin); P13–P16 must read as a slow reveal (camera gradually following the arrows back to the distant origin); each local space has 13 arrows (count them where the panel shows a local space); boats at tips must be identifiable (labels).

Open EVERY panel image (use the read tool on each jpg; zoom/crop with python PIL into /tmp if needed to count arrows or read text). For each of the 27 panels answer the 9 named checks (FAN, PLANE, 3D, STYLE, SOURCE, STRAYS, LABELS, SEQUENCE, BEND) with yes/no/n.a. + a short reason, plus: balloon text exactly equals desc_v4.json balloons (yes/no), balloons ≤2 and not covering arrows/tips/labels (yes/no), arrow count where relevant.

Write your result to ~/workspace/section-zero/polish/plans/context/units/unit-05/fresh_check_v7.md as a markdown table with columns exactly:
| Panel | Beat | Verdict | FAN | PLANE | 3D | STYLE | SOURCE | STRAYS | LABELS | SEQUENCE | BEND | Balloons | Notes |
with Panel written like P3 and Beat like B049 (the parser reads '| P3 | B049 | OFF |'), and Verdict is exactly CONFIRMED or OFF (OFF if any check fails). Under the table add: totals (CONFIRMED n/27), a list of OFF panels with the concrete fix needed for each, and an honest overall opinion of whether a strict director would now call the visuals "clear, high-quality 3D". Do not edit any other file. Reply with the totals and the OFF list.

ADDITIONAL (v7 re-check, after fixes to the previous check ~/workspace/section-zero/polish/plans/context/units/unit-05/fresh_check_v6.md, which found 24/27 OFF — read it, then judge independently; do not trust that the fixes worked):
- 3D: arrows are now meant to be LIT tubes (highlight side + shadow side, two-tone cone heads, near arrows thicker). Measure: take a pixel profile across at least one shaft in P4, P8, P15 and P21 with PIL; report the luminance range across the shaft (a gradient ≥15% counts as lit; a flat plateau is a fail).
- Tags: every word tag must sit next to ITS OWN arrowhead (a thin leader line is allowed), never on another head. Check P8, P9, P19, P25, P27 tag-by-tag against the colour map seen in P8.
- P13 must continue P12's head-on layout (tips spread, shafts receding to an origin behind them); P13→P16 a gradual camera progression.
- P17: no flat fan; arrows run together in one stem and bend near the local origin into directions around it in 3D (back, down, up, forward, sideways).
- P26 must read as looking back down the white average arrow; P27 must show the photograph's pattern unmirrored (size increasing to the right, longer history up; compare with the source photograph) with every tip visible.
- P11/P12 are held film frames; judge their desc wording ("held film frame"), not motion.
- Balloon splitting: one long sentence split into two balloons joined by "…" is the project's LETTERING_STANDARD (linked balloons); count it as exact if the words in order equal desc_v4.json balloons.
Note: the lettered panels in out/lettered/ were regenerated for this check; ignore any older crops in v4work/check_tmp/.
