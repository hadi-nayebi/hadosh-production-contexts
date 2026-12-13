You are a FRESH, independent checker for the Section Zero Unit 5 storyboard v5 (a comic-style storyboard PDF of one unit of an explainer video about how language models place words as directions/arrows in space). You did not build it. Be strict: the previous checker passed v3 "27/27 CONFIRMED" and the director (Hadi) rejected it on sight. Your job is to find what is wrong, not to approve.

Inputs (all local files):
- Lettered panels (what the PDF shows): ~/workspace/section-zero/polish/plans/context/units/unit-05/out/lettered/p01.jpg … p27.jpg
- Per-panel spec with the exact spoken lines (balloon text) and intended picture ("moves"): ~/workspace/section-zero/polish/plans/context/units/unit-05/desc_v5.json (key "panels", fields panel, beat, balloons, moves)
- The checklist you must apply: ~/workspace/section-zero/polish/plans/context/units/unit-05/FRESH_CHECK_PROMPT_v4.md (read it fully)
- Style reference the director ticked ✓ (film style): panels P10, P11, P12 (out/lettered/p10.jpg–p12.jpg).
- The correct source photograph for P2/P3 ("Remember this photograph?"): ~/workspace/section-zero/polish/work/u04-staging/system/scenes/assets/opening/muse/b031-035/J0065-snapshot-6322.webp
- Director's annotated rejection screenshots of v3 (to know what he hates): ~/workspace/user/files/tempFileForShare_20261213-033818_6_sqfq.jpg, tempFileForShare_20261213-034045_7_fw7o.jpg, tempFileForShare_20261213-034141_8_c6bn.jpg, tempFileForShare_20261213-034230_9_m7gu.jpg, tempFileForShare_20261213-034502_10_n2nx.jpg

Director's rules (03:47 EST): real 3D high-quality arrows (lit tubes + cone heads), never flattened 2D, never 2D fans; local spaces = arrows running together from a far origin that BEND NEAR THE LOCAL ORIGIN into different 3D directions (up/back/down/sideways), like a bundle from the left splitting inside a small 3D ball; no flat planes/boards/shaded areas; film style of P10–P12 (dark void, glowing coloured arrows, soft halo at the origin); P13–P16 must read as a slow reveal (camera gradually following the arrows back to the distant origin); each local space has 13 arrows (count them where the panel shows a local space); boats at tips must be identifiable (labels).

Open EVERY panel image (use the read tool on each jpg; zoom/crop with python PIL into /tmp if needed to count arrows or read text). For each of the 27 panels answer the 9 named checks (FAN, PLANE, 3D, STYLE, SOURCE, STRAYS, LABELS, SEQUENCE, BEND) with yes/no/n.a. + a short reason, plus: balloon text exactly equals desc_v5.json balloons (yes/no), balloons ≤2 and not covering arrows/tips/labels (yes/no), arrow count where relevant.

Write your result to ~/workspace/section-zero/polish/plans/context/units/unit-05/fresh_check_v10.md as a markdown table with columns exactly:
| Panel | Beat | Verdict | FAN | PLANE | 3D | STYLE | SOURCE | STRAYS | LABELS | SEQUENCE | BEND | Balloons | Notes |
with Panel written like P3 and Beat like B049 (the parser reads '| P3 | B049 | OFF |'), and Verdict is exactly CONFIRMED or OFF (OFF if any check fails). Under the table add: totals (CONFIRMED n/27), a list of OFF panels with the concrete fix needed for each, and an honest overall opinion of whether a strict director would now call the visuals "clear, high-quality 3D". Do not edit any other file. Reply with the totals and the OFF list.

ADDITIONAL (v9 check of v5). Earlier independent checks: fresh_check_v7.md (19/27) and fresh_check_v8.md (23/27, OFF P8 P9 P12 P24). Judge ALL 27 panels independently; do not trust that fixes worked.
- WHAT CHANGED IN v5: P12–P27 were re-rendered so the 13 arrows follow the SAME arrangement as the film's held frame P10/P11 (decision: ground truth = the current film). P1–P11 are unchanged images from v4, but P8 (camera refit), P9 (axis labels moved to their own axis heads with leaders) and P24 (reframed) were fixed after v8 and NEVER re-checked — check them strictly.
- P10/P11 → P12 CONTINUITY (the main question): put p10.jpg/p11.jpg next to p12.jpg. P12 must read as a pure push-in ("Look closer") on the same picture: each colour's tip in the same direction from the origin and the same relative pattern (pink upper-left, teal up, white up-right, lavender short lower-left, blue+lilac right, orange+yellow lower-right, green+salmon down). Report any colour that jumps. Then P12 → P13 (same tips, camera just off axis) and P27 (back on axis) → same pattern as P10 again.
- Colour note: in P4–P9 the runabout tag sits on an orange arrow; from P12 on runabout is lime (the film's arrangement has no second orange). Tags in P19/P25/P27 must each sit at their own arrowhead; judge consistency among P19/P25/P27 (not against P8 for runabout only) and note the runabout colour change as a weakness, not an automatic OFF.
- 3D: measure a pixel profile across one shaft in P4, P13, P17 and P26 (≥15% luminance gradient = lit). Arrow thickness was deliberately NOT changed (director's call) — note it, don't fail on thickness alone.
- P13→P16 gradual reveal, no step back; P16 low view from behind/below the far origin.
- P17: count 13 visible arrowheads, no flat fan, bend near the local origin in 3D; "local origin" label clear of shafts with a leader to the knot.
- P20: one bundle (not a V of two sub-bundles). P22–P24: coloured arrows visibly dimmer than the white average arrow.
- P23/P24 handwriting must not cross shafts; balloons ≥6 px from drawn content.
- Linked balloons ("…" split of one sentence) = LETTERING_STANDARD; count exact if words in order match.
ADDITIONAL (v10 re-check). The previous checker (fresh_check_v9.md, 21/27) marked P8, P9, P11, P22, P23 and P25 OFF. Fixes since then:
- P8: camera raised so every cone is side-on.
- P9: re-shot as a real 3/4 view from the other side, with thin grey axes.
- P11: now the end-of-recede film frame (340.8 s) plus faint comic recede rings, no longer a copy of P10.
- P22: balloon moved clear of the cutter tip.
- P23: the "a made-up word" note moved beside the boatness tag.
- P25: camera re-fit so no tag leaders cross.
Read v9's notes, but judge ALL 27 panels independently again; do not trust that the fixes worked. out/lettered/ was regenerated.
