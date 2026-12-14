# Fresh check — Unit 7 visual narration v4 (row 28645, UPDF-NARR-U07)

Independent checker: Ravi subagent 139be2ff (not the author 5fd866b5). 2026-12-13 ~22:40 EST.
Sources: VISUAL_NARRATION_v4.md, out/lettered/p01–p20.jpg (all viewed full size), desc_v3.json (no desc_v4 exists; brief names desc_v3), TRANSCRIPT_LOCKED.md, B034/B038/B042/B043/B051/B063/B064 beat files, unit-07-storyboard-v4.pdf (SHA 5659a9d6…34bb matches brief; your_files copy identical).
Times: all 20 panel windows match desc_v3 t0/t1. TARGET labelling: every block is TARGET except P6, which correctly splits FILM TODAY / TARGET; header limits FILM TODAY to the B066–B068 flat map — OK.

## Panels

| P<n> | Verdict | note |
|---|---|---|
| P1 | CONFIRMED | House bundle from left edge to halo just left of centre; 13 tube arrows counted; manor top left, cabin lower right, labels exact; no planes/axes. |
| P2 | OFF | Key "floor area: how far it leans / age: which way round" sits at the bottom LEFT, not "bottom centre". Rest correct. |
| P3 | CONFIRMED | Manor gone; stone cottage below cabin at lower right; shared label "both: 48 sq m, 75 yr"; glow correctly PROPOSED. |
| P4 | CONFIRMED | Framing shifted; "?" chip just left of the cottage. |
| P5 | CONFIRMED | Pale blue-white "material" arrow rising up-left from origin; homes and props hold. |
| P6 | OFF | Colour error: wood ink is amber/gold in the panel (key word "wood" amber; desc_v3 "wood amber"), not "cream". Key top right, props gone, nothing split yet — correct. "Striped mix" bundle: pink and blue-grey strands visible, amber not clearly visible. |
| P7 | OFF | Same colour error: "cream (wood) up and to the left" — the wood group is amber. Directions, cabin top / cottage bottom, stubs lower left — correct. |
| P8 | CONFIRMED | Props gone; wood upper left, brick upper right, stone bottom. |
| P9 | OFF | "each labelled at its tip": only "houseboat" and "boatness" are labelled; the blue, white and pink boat arrows carry no labels. Shared origin bottom left, house shafts converging upward — correct. |
| P10 | CONFIRMED | Material steps at house tip: wood left, brick up, stone down-right, labelled; boat bundle unchanged. |
| P11 | CONFIRMED | Tip steps thinner/dim; copies at origin wood left, brick up, stone down(-right). Slide correctly PROPOSED. |
| P12 | CONFIRMED | Orange "toward house" step up from houseboat tip; same framing. |
| P13 | CONFIRMED | Blue patrol up beside houseboat step, pink sport down, green transport past boatness tip to the right. |
| P14 | CONFIRMED | Closer framing; four purpose + material steps labelled, no haze. Note: material steps at the house tip show as small doubled sub-bundles, not single steps. |
| P15 | CONFIRMED | Both clusters; larger origin halo bottom left. |
| P16 | CONFIRMED | 13 straight labelled arrows from one origin, labels exact; size/age/speed lower left/bottom. |
| P17 | OFF | "The 13 arrows hold their positions" and "PROPOSED (not drawn in the panels): the arrows swing": versus P16, wood and stone HAVE moved (wood from upper-left-of-top to left, closer to stone). The swing is drawn. |
| P18 | OFF | "The arrows hold": versus P17, home (now straight up), brick (tilted right), house and boat all moved toward the top right. Family-word positions are correct ("things people make" top right, "how we describe" bottom). |
| P19 | CONFIRMED | Blue "things people do" lower right by patrol/sport/transport; four words on. Note: patrol, sport and transport moved vs P18; the block does not claim they hold, but does not mention the move. |
| P20 | CONFIRMED | Family words gone; 13 labelled arrows + many faint thin arrows; two balloons. |

## Section paragraphs

| Section | Verdict | note |
|---|---|---|
| Header (sources, FILM TODAY/TARGET) | CONFIRMED | Matches desc_v3 film_today notes and STRENGTHS_WEAKNESSES. |
| 13 beat intro lines | CONFIRMED | B067↔B042–B043, B068↔B038, B068.1 Hadi 00:42 (TRANSCRIPT_LOCKED.md:9), B073 "no second zoom" (P12–P13 same framing) all supported. |
| WHY IT WORKS | OFF | "The local map opens at the tip of a bigger arrow, as in B034": B034 is the houseboat/speedboat word map ("their arrows point almost the same way"), not a local map at an arrow tip (that is B049–B051, "each boat sits at the tip of its arrow"). Rest supported. |

## Rendered PDF
27 pages; narration pp17–27. Rendered at 88 dpi and checked visually: P1–P20 each sit right of their own thumbnail, beat headers in order, WHY IT WORKS on p27, no text overflow. Pages are full-page rasters (no selectable text layer).

OFF: 7

## Fix round 1 — 2026-12-13 22:35 EST
Fixer: Ravi subagent a0feed2d (not the checker 139be2ff). Each item re-verified by viewing the panel image myself (full size + zoomed crops). Verdicts above unchanged; a fresh re-check is still needed for 0 OFF.
| Item | OFF → fix |
|---|---|
| P2 | key "bottom centre" → "bottom left". |
| P6 | wood ink "cream" → "amber/gold" (key too: wood amber / brick rose / stone blue-grey); striped bundle: pink and blue-grey strands clear, amber strand hard to see. |
| P7 | "cream (wood)" → "amber (wood)". |
| P9 | "each labelled at its tip" → only house, houseboat and boatness carry labels; blue, white, pink boat arrows unlabelled. |
| P17 | "arrows hold" + "PROPOSED swing (not drawn)" → the wood arrow swings from just left of brick near the top to the left beside stone, stone settles slightly lower, other eleven keep P16 places; swing is drawn; only dashed ghosts stay PROPOSED. |
| P18 | "arrows hold" → home swings to straight up, brick tilts right of it, house leans further right toward boat, boat rises a little; four fan under "things people make". |
| P19 note | added: patrol, sport, transport swing downward on the right, closer together. |
| WHY IT WORKS | "as in B034" → "as each boat sat at the tip of its arrow in B049–B051". |
narr_pages.py gained optional env NARR_P1_HEADER (repaints page-1 top-left header) — page 1 now reads "Section Zero · Unit 7 · v4 · status" (was v3). Rebuilt unit-07-storyboard-v4.pdf, 27 pp, sha256 0cccabf36050ab7d63bc95f0a3adb672eaa71f25835d79416af763de70105988. visual_gate --narration 79 → exit 0, 20/20, VISUAL STORY 1738, WHY 330.

## Re-check round 2 — 2026-12-13 ~22:45 EST
Re-checker: Ravi subagent d7a045de (not the checker 139be2ff, not the fixer a0feed2d). Viewed out/lettered p02, p06, p07, p09, p16, p17, p18, p19 at full size (P16→P17→P18→P19 compared arrow by arrow). Rendered unit-07-storyboard-v4.pdf (sha256 0cccabf3…5988, matches fix log; 27 pp): page 1 header reads "Section Zero · Unit 7 · v4 · status" with the tag "v4 (fix 1): narration p17-27 corrected after fresh check · panels unchanged"; narration p9 (P17–P19) carries the fixed wording exactly as in VISUAL_NARRATION_v4.md.

| Item | Verdict | note |
|---|---|---|
| P2 | CONFIRMED | Key "floor area: how far it leans / age: which way round" sits bottom left. |
| P6 | CONFIRMED | Wood ink amber/gold (key word too), brick rose, stone pale blue-grey; incoming bundle shows pink and blue strands, amber hard to see; key top right; props gone; nothing split yet. |
| P7 | CONFIRMED | Amber group up-left, rose right, blue-grey down; cabin at top, cottage at bottom; multicolour stubs lower left. |
| P9 | CONFIRMED | Only "house", "houseboat", "boatness" (plus "the shared origin") are lettered; blue, white, pink boat arrows unlabelled. Origin lower left. |
| P17 | CONFIRMED | Wood has swung from just left of brick near the top to the left beside stone; stone a little lower; the other eleven unchanged vs P16; green "nature" at left above the pair. |
| P18 | CONFIRMED | Home now straight up, brick tilted right of it, house leaning further right toward boat, boat slightly higher; "things people make" top right; "how we describe" at the bottom; "nature" stays left. |
| P19 note | CONFIRMED | Patrol, sport, transport sit lower on the right and closer together; blue "things people do" lower right; four family words on. |
| WHY IT WORKS | CONFIRMED | "as each boat sat at the tip of its arrow in B049–B051" is backed by the locked B051 line "Here, each boat sits at the tip of its arrow." (B051.md:16). |

OFF: 0

Extra observation (outside the re-check scope, not counted above): P16 opens "Thirteen straight 3D arrows…". The Unit 7 brief does not ban the word, but this re-check's banned-word list does ("thirteen"), and every other mention in the file uses the digits "13". To clear it, write "13 straight 3D arrows".

## Fix round 2 — 2026-12-13 ~22:55 EST
Fixer: Ravi subagent d5f313ac. Applied the re-check's extra observation: P16 "Thirteen straight 3D arrows" → "13 straight 3D arrows" (md grep -i thirteen = 0). One-word, no picture claim changed; round-2 verdict 0 OFF stands. Rebuilt narr_pages.py rebuild (base unit-07-storyboard-v3.pdf, NARR_IMG out/lettered, NARR_P1_HEADER "Section Zero · Unit 7 · v4 · status", change line "v4 (fix 2) …"), 27 pp, sha256 3d6576e472cd6060dcff38520311b75f390352aed0e31eb98266d03cd0832f7a; your_files copy identical. visual_gate --narration 79 → exit 0, 20/20, VISUAL STORY 1738, WHY 330.
