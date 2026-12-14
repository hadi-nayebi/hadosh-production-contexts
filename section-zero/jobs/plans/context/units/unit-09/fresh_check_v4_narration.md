# Fresh check — Unit 9 visual narration v4 (row 28685, UPDF-NARR-U09)

Independent checker: Ravi subagent 139be2ff (not the author 5fd866b5). 2026-12-13 ~22:40 EST.
Sources: VISUAL_NARRATION_v4.md, panels_v3/p01–p15.jpg (all viewed full size), desc_v3.json (brief names desc_v3; no desc_v4), appendix_v3.json, TRANSCRIPT_LOCKED.md, unit-09-storyboard-v4.pdf (SHA af2eada3…a7c7 matches brief; your_files copy identical).
Times: all 15 windows match desc_v3 t0/t1 (rounded to 0.01 s). TARGET: header states audio-only film and every P block opens "TARGET." — OK.

## Panels

| P<n> | Verdict | note |
|---|---|---|
| P1 | OFF | Frame positions: the white origin sits at bottom centre-left (x≈41%), not "lower left"; the local cluster is right of centre (x≈64%), not "centre frame". Boat arrow up, "boat" tag + wireframe boat at tip, balloon top left — correct. |
| P2 | CONFIRMED | Cluster top right, origin lower left/centre, boat sliding down the gold shaft with beads behind. |
| P3 | CONFIRMED | Origin bottom centre, English up-left to small cluster, orange Spanish up-right, both tagged, boat near the Spanish tip. |
| P4 | CONFIRMED | Orange shaft from left to cluster centre right; yellow arrow up, "barco" tag, wireframe boat above; two balloons top left. |
| P5 | CONFIRMED | Origin bottom centre, gold English left "boat", orange Spanish right "barco", dotted arc across the top. |
| P6 | OFF | "The directions settle into loose families": the panel shows colours mixed all round the origin, no visible grouping. Tag placements (barco left, bateau right, fune lower left, boat top), sparks, averaged points, no balloon — correct. |
| P7 | CONFIRMED | Fan from bottom-centre origin; bateau teal right, Boot lilac + ghayegh green far left, fune pink, boat gold + barco orange middle; boats/tags at tips; two balloons. |
| P8 | OFF | "grouped loosely in families by colour": not visible — ~30 arrows with colours interleaved, no family clusters. Star, no tags, balloon correct. |
| P9 | CONFIRMED | Five-direction fan lilac, pink, gold, orange, teal; several bead arcs between tips. |
| P10 | CONFIRMED | Ghost copies beside shafts, blue direction added, grey thread web. Note: a green direction also joins (not mentioned). |
| P11 | CONFIRMED | Ghosts gone, crisp lines, white pins at tips. Note: "one pair visibly tightens several directions" is not distinguishable in the still (motion, under TARGET). |
| P12 | CONFIRMED | Faint blue chat bubble lower left, large orange calculator with top screen bar and lower-right keypad, gold English + orange Spanish, bead arc tip to tip. |
| P13 | OFF | The brief requires that no "transformer" word appears; the block contains it ("The word \"transformer\" is not shown."). Picture claims (bent paper slab, labels, gold/orange directions + dotted arc) correct. |
| P14 | CONFIRMED | Denser web, extra pins, two white non-translation directions. |
| P15 | CONFIRMED | Gold English shaft tagged, cluster upper centre, boat arrow + wireframe on top, other directions faded below. |

## Section paragraphs

| Section | Verdict | note |
|---|---|---|
| Header (sources, clock, colour key) | CONFIRMED | Film 676.0 + 78.8 ≈ 755 s consistent; colour key matches panels. |
| Beat intro lines | CONFIRMED | B083.1 "~2 s per half", B085.1 silent — match desc_v3. |
| WHY IT WORKS | OFF | "The viewer sees new languages arrive and cluster by family" — panels P6/P8 show no family clustering (see P6/P8). Also "the same wireframe boat from the very first units" is loose: wireframe boats first appear in Units 4–5 (unit-04/05 narration), not Unit 1. Arc motif P5→P12→P13, ghosts snapping crisp, chat bubble→calculator, push home — supported. |

## Rendered PDF
20 pages; narration from p12. Rendered at 88 dpi and checked visually: P1–P15 each sit right of their own thumbnail, WHY IT WORKS on p20, no overflow. Pages are full-page rasters (no selectable text layer).

OFF: 5

## Fix round 1 — 2026-12-13 22:35 EST
Fixer: Ravi subagent a0feed2d (not the checker 139be2ff). Each item re-verified by viewing the panel image myself (full size + zoomed crops). Verdicts above unchanged; a fresh re-check is still needed for 0 OFF.
| Item | OFF → fix |
|---|---|
| P1 | origin "lower left" → bottom of frame, centre-left; cluster "centre frame" → right of centre, upper half. |
| P6 | "settle into loose families" → star right of centre, teal/blue/lilac/pink/green/orange/yellow directions interleaved all round, no colour grouped. |
| P8 | "grouped loosely in families by colour" → about thirty directions from one origin left of centre, colours interleaved, no grouping. |
| P13 | banned word removed entirely; sentence now: only the paper's title and "Google · 2017" are lettered on it (grep count of the word in md = 0). |
| WHY IT WORKS | "cluster by family" → "arrive all round the origin, many colours mixed together"; "from the very first units" → "first met in Units 4–5". |
Page 1 header now "Section Zero · Unit 9 · Language space · v4 · status" (was v3). Rebuilt unit-09-storyboard-v4.pdf, 20 pp, sha256 84f5c6cd3620f58b1fe078552b3204601cd2b79a9a081d482448c3f6b1997b99. visual_gate --narration 91 → exit 0, 15/15, VISUAL STORY 1198, WHY 249.

## Re-check round 2 — 2026-12-13 ~22:45 EST
Re-checker: Ravi subagent d7a045de (not the checker 139be2ff, not the fixer a0feed2d). Viewed panels_v3 p01, p06, p08, p13 at full size, plus p06 and p08 with quarter-grid overlays to place the origin. Rendered unit-09-storyboard-v4.pdf (sha256 84f5c6cd…7b99, matches fix log; 20 pp): page 1 header reads "Section Zero · Unit 9 · Language space · v4 · status" with the tag "v4 (fix 1): narration p12-20 corrected after fresh check · panels unchanged"; narration p4 (P5–P6) carries the md wording.

| Item | Verdict | note |
|---|---|---|
| P1 | CONFIRMED | Origin at the bottom edge, x≈41% (centre-left); cluster x≈64%, y≈49% (right of centre, just in the upper half); boat arrow near-vertical with "boat" tag and wireframe boat; balloon top left. |
| P6 | OFF | NEW position error from the fix: "The star sits right of centre". With a quarter-grid overlay the origin is at x≈50% / y≈52%, so the star is centred. The colours interleaved with no grouping, tag placements (barco orange left, bateau teal right, fune pink lower left, boat top), sparks and no balloon are all correct. Fix: "The star sits at the centre of the frame". |
| P8 | OFF | NEW position error from the fix: "one origin, left of centre". The origin is at x≈50% / y≈53%, i.e. at frame centre. About thirty directions with colours interleaved and no grouping, all tags gone: correct. Fix: "from one origin at the centre of the frame". |
| P13 | CONFIRMED | The banned word is gone (grep = 0). The panel shows only "Attention Is All You Need" and "Google · 2017" lettered on the bent gold slab; gold and orange directions plus the dotted arc behind. |
| WHY IT WORKS | CONFIRMED | "arrive all round the origin, many colours mixed together" matches P6/P8. Note only: the wireframe boats first appear in Unit 5 (unit-05 desc_v1–v3: "pale cyan wireframe boats"). Unit 4's wireframe is the floating grid, not a boat, so "Unit 5" would be more exact than "Units 4–5". |

OFF: 2

## Fix round 2 — 2026-12-13 ~22:55 EST
Fixer: Ravi subagent d5f313ac (not the checker 139be2ff, not the re-checker d7a045de). Verified on panels_v3 p06/p08 at full size with a 10×10 grid overlay (centre lines marked): both origins sit at x≈50%, y≈53%, i.e. frame centre. unit-05 desc_v1/v2 "pale cyan wireframe boats" vs unit-04 desc_v1–v4 "floating teal-blue wireframe" (the grid) confirm Unit 5 as first wireframe boats.
| Item | OFF → fix |
|---|---|
| P6 | "The star sits right of centre" → "The star sits at the centre of the frame". |
| P8 | "from one origin, left of centre" → "from one origin at the centre of the frame". |
| WHY IT WORKS (note) | "first met in Units 4–5" → "first met in Unit 5". |
Rebuilt with narr_pages.py rebuild (base unit-09-storyboard-v3.pdf, NARR_IMG panels_v3, NARR_P1_HEADER "Section Zero · Unit 9 · Language space · v4 · status", change line "v4 (fix 2): narration p12-20 corrected after re-check 2 · panels unchanged"). unit-09-storyboard-v4.pdf 20 pp, sha256 d80e2cd5619eafaa781a35ea17ff36dc0d24e727cfca708410e53cc3f33c0b08; your_files copy identical. visual_gate --narration 91 → exit 0, pass True, score_out 91, 15/15, VISUAL STORY 1204, WHY 249. A fresh re-check (round 3) is still needed for 0 OFF.

## Re-check round 3 — 2026-12-13 ~23:15 EST
Re-checker: Ravi subagent a1a4c49a. I am not the author (5fd866b5), not the checker (139be2ff), not re-checker 2 (d7a045de), and not either fixer (a0feed2d, d5f313ac). Method: every P-block and the WHY IT WORKS paragraph of VISUAL_NARRATION_v4.md read against panels_v3/p01–p15.jpg (2048×1152). Tools: p06/p08 at full size with a 10×10 grid overlay (centre lines in red); all other panels at 1400 px with a quarter-grid overlay. Positions below are fractions of frame width/height. unit-09-storyboard-v4.pdf sha256 d80e2cd5…0b08 matches fix round 2, and the your_files copy is identical. Narration pages p4, p5 and p9 were rendered at 70 dpi and carry the md wording for P5–P8 and WHY IT WORKS. Banned words: "transformer" and "road" grep = 0. "13" appears only inside timestamps (13.15 s); "thirteen" grep = 0.

| Item | Verdict | note |
|---|---|---|
| P6 (changed) | CONFIRMED | The origin sits at x≈50% / y≈53%, so "star sits at the centre of the frame" is right. Colours are interleaved with no grouping. Tags: barco orange at left, bateau teal at right, fune pink at lower left, boat at top. Sparks are present; no balloon. |
| P8 (changed) | CONFIRMED | The origin sits at x≈50% / y≈53%, at frame centre. I count about 29 tips, so "about thirty" holds. Colours are interleaved, there are no tags, and the "This is language space." balloon is present. |
| WHY "first met in Unit 5" (changed) | CONFIRMED | unit-05 desc_v2/v3 show wireframe boats at the arrow tips, and v6c still has "small wire boats" at the tips. unit-04 desc_v7's wireframe is the floating grid, and unit-01 to unit-03 latest desc have no wireframe. Note only: the Unit 5 boats are pale cyan while the Unit 9 boat is pale yellow; "same yellow arrow with the same wireframe boat" reads as the same motif, which is fine. |
| P1 | CONFIRMED | Origin at the bottom, x≈41% (centre-left). Cluster at x≈64%, y≈48%. Boat arrow up, with the "boat" tag and wireframe boat at the tip. Balloon top left. |
| P2 | OFF | "the origin at the lower left". The origin is at the bottom edge but at x≈43%, the same centre-left spot that was fixed in P1. The cluster is top right (x≈80%, y≈33%), which is correct. The boat sliding down with beads behind it is correct. Fix: "the origin at the bottom, left of centre". |
| P3 | OFF | "the origin sits at the bottom centre". The origin is at x≈39% / y≈92%, i.e. bottom, left of centre. English up-left, Spanish up-right, both tags, and the boat near the Spanish tip are all correct. Fix: "the origin sits at the bottom, left of centre". |
| P4 | CONFIRMED | The orange shaft runs from the origin (x≈24%) to the cluster at x≈60%, y≈62%. Barco tag, wireframe boat above, two balloons top left. |
| P5 | CONFIRMED | Origin at the bottom centre (x≈51%). Gold/"boat" on the left, orange/"barco" on the right, dotted arc across the top. |
| P7 | CONFIRMED | Fan from the bottom-centre origin. bateau teal at right; Boot lilac and ghayegh green at far left; fune pink; boat gold and barco orange in the middle. Two balloons. |
| P9 | CONFIRMED | Five-direction fan lilac/pink/gold/orange/teal from the bottom origin, with several bead arcs. |
| P10 | CONFIRMED | Ghost copies, a blue direction added (a green one too, not mentioned and not contradicted), grey thread web. |
| P11 | CONFIRMED | Ghosts gone, crisp lines, white pins at the tips. |
| P12 | CONFIRMED | Blue chat bubble at lower left. Orange calculator with the screen bar at top and the keypad at lower right. English and Spanish from one origin, bead arc between the tips. |
| P13 | OFF | "A brief card enters at the centre". The slab spans x≈50–79% (its middle is at x≈64%) and the gold/orange origin is at x≈65%, so the card is right of centre. The lettering ("Attention Is All You Need", "Google · 2017"), the directions and the dotted arc behind it are correct. Fix: "A brief card enters right of centre". |
| P14 | CONFIRMED | Denser web, more pins, two white non-translation directions. |
| P15 | CONFIRMED | Gold shaft tagged "English". Cluster at the upper centre (x≈49%, y≈42%). Boat arrow and wireframe on top, other directions faded below. |
| Header / beat lines | CONFIRMED | Unchanged since round 1. |
| WHY IT WORKS (rest) | CONFIRMED | Colours mixed round the origin (P6/P8), the arc motif P5→P12→P13, ghosts snapping crisp (P10→P11), bubble→calculator (P12), push home (P15). |

OFF: 3 (P2, P3, P13). None of them is in the passages fix 2 changed; all three are position wording that earlier rounds passed. A fix round plus a round-4 re-check of P2, P3 and P13 is needed for 0 OFF.

## Fix round 3 — 2026-12-13 23:14 EST
Fixer: Ravi subagent 40ab1592 (not the checker 139be2ff, not re-checkers d7a045de/a1a4c49a, not fixers a0feed2d/d5f313ac). Viewed panels_v3 p02, p03, p13 at full size (2048×1152): P2 origin dot at x≈876 px (≈43%), bottom edge; P3 origin at x≈797 px (≈39%), y≈1065 px (≈92%); P13 slab spans x≈1030–1610 px (≈50–79%). All three re-check findings confirmed. No beat/story paragraph repeats those positions (beat lines for B083.1 and B086.5 carry no position wording; grep checked).
| Item | OFF → fix |
|---|---|
| P2 | "the origin at the lower left" → "the origin at the bottom, left of centre". |
| P3 | "the origin sits at the bottom centre" → "the origin sits at the bottom, left of centre". |
| P13 | "A brief card enters at the centre" → "A brief card enters right of centre". |
Rebuilt with narr_pages.py rebuild (base unit-09-storyboard-v3.pdf, NARR_IMG panels_v3, NARR_P1_HEADER "Section Zero · Unit 9 · Language space · v4 · status", change line "v4 (fix 3): narration p12-20 corrected after re-check 3 · panels unchanged"). unit-09-storyboard-v4.pdf 20 pp, sha256 a46f5d65bec209109a3062554a6edff129052d0867b4b48b765104d07ab912ab; your_files copy identical. Page 1 header + change line and narration p2 (P1–P2) viewed after render. visual_gate --narration 91 → exit 0, pass True, score_out 91, 15/15, VISUAL STORY 1208, WHY 249. A fresh re-check (round 4) of P2, P3, P13 is still needed for 0 OFF.

## Re-check round 4 — 2026-12-13 ~23:18 EST
Re-checker: Ravi subagent c4423c53. I am not the author (5fd866b5), not the checker (139be2ff), not re-checkers d7a045de or a1a4c49a, and not fixers a0feed2d, d5f313ac or 40ab1592. Method: all 15 panels_v3/p01–p15.jpg (2048×1152) viewed at 1280 px with a 10×10 grid overlay (centre lines in red). Every P-block, beat line and WHY IT WORKS paragraph of VISUAL_NARRATION_v4.md was read against them. PDF: ~/workspace/your_files/section-zero/unit-09-storyboard-v4.pdf, sha256 a46f5d65bec209109a3062554a6edff129052d0867b4b48b765104d07ab912ab, 20 pp; cmp shows it identical to the plans copy. The PDF has no text layer (pdftotext output is empty), so pages 12–20 were rendered at 90 dpi and viewed. Page 14 (narration p3) reads "the origin sits at the bottom, left of centre" for P3. Page 18 (narration p7) reads "A brief card enters right of centre" for P13. Page 13 (narration p2) reads "the origin at the bottom, left of centre" for P2. Pages 15–17 and 20 match the md wording for P5–P11 and WHY IT WORKS. Banned words in the md: "thirteen", "transformer" and "road(s)" grep = 0.

| Item | Verdict | note |
|---|---|---|
| P2 (changed) | CONFIRMED | Origin at x≈43%, y≈90%, so bottom, left of centre is right. Cluster top right (x≈80%, y≈33%). The boat arrow sits mid-shaft heading down, with beads behind it toward the cluster. |
| P3 (changed) | CONFIRMED | Origin at x≈39%, y≈92%: bottom, left of centre. English rises up-left to its cluster (x≈18%, y≈40%) and orange Spanish up-right (cluster x≈73%, y≈52%). Both tags are present, and the boat sits near the Spanish tip. |
| P13 (changed) | CONFIRMED | The slab spans x≈50–79%, so it is right of centre. It is bent, with thickness, and lettered "Attention Is All You Need" and "Google · 2017". The gold and orange directions and the dotted arc show around and behind it. |
| P1 | CONFIRMED | Origin at the bottom, x≈41% (centre-left). Cluster at x≈64%, y≈48%. The boat arrow points up with the "boat" tag and wireframe boat at its tip. Balloon top left. |
| P4 | CONFIRMED | Orange shaft from the left (x≈24%) to the cluster at x≈60%, y≈62%. Yellow arrow up, "barco" tag, wireframe boat above, two balloons top left. |
| P5 | CONFIRMED | Origin at the bottom centre. Gold/boat on the left, orange/barco on the right, dotted arc across the top. |
| P6 | CONFIRMED | Star at frame centre (x≈50%, y≈53%). Colours interleaved. barco orange at left, bateau teal at right, fune pink at lower left, boat at top. Sparks present; no balloon. |
| P7 | CONFIRMED | Fan from the bottom-centre origin. bateau teal at right; Boot lilac and ghayegh green at far left; fune pink; boat gold and barco orange in the middle. Small arrows, boats and tags; two balloons. |
| P8 | CONFIRMED | About 30 directions from the centre origin, colours interleaved, no tags, "This is language space." balloon. |
| P9 | CONFIRMED | Five directions (lilac, pink, gold, orange, teal) from the bottom origin; several bead arcs. |
| P10 | CONFIRMED | Ghost copies beside the shafts, a blue direction added, grey thread web. |
| P11 | CONFIRMED | Ghosts gone, crisp lines, white pins at the tips. |
| P12 | CONFIRMED | Blue chat bubble lower left. Orange calculator with the screen bar at top and the keypad lower right. English and Spanish from one origin, bead arc tip to tip. |
| P14 | CONFIRMED | Denser web, more pins, two white non-translation directions. |
| P15 | CONFIRMED | Gold shaft tagged "English" to the cluster at the upper centre (x≈49%, y≈42%). Boat arrow and wireframe on top; other directions faded below. |
| Header / beat lines | CONFIRMED | Times and beat titles are consistent with the P-blocks. B085.1 is marked silent, and P6 has no balloon. |
| WHY IT WORKS | CONFIRMED | Colours mixed round the origin (P6/P8), arc motif P5→P12→P13, ghosts snapping crisp (P10→P11), bubble→calculator (P12), push home (P15), wireframe boat first in Unit 5 (settled round 3). |

Note only (not narration): on PDF pages 14 and 18, the beat heading for the next panel sits alone at the bottom of the page (B085, B086.6), and its panel starts on the next page. This is a layout nit, not OFF.

OFF: 0
