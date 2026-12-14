# Fresh check — Unit 2 visual narration appendix v5 (row 28605 UPDF-NARR-U02)

Checker: a separate fresh subagent (bfbb29b5), not the author. Date 2026-12-13 ~22:00 EST.
Checked: VISUAL_NARRATION_v5.md (26 `## P<n>` blocks, with P7 using the same image as P6, plus intro, 13 VISUAL STORY and 5 WHY IT WORKS paragraphs). I compared them with panels_v5/*.jpg, using the panel→img mapping in desc_v5.json: P20=p20a, P21=p20, P22=p21a, P23=p22, P24=p23, P25=p24, P26=p25. I also used groundtruth/v1 frames, desc_v5.json moves and times, and the B009–B021 beat-file camera rows.
PDF: your_files/section-zero/unit-02-APPROVED-v5-narration-appendix.pdf. Its SHA-256 is 259e3ab6…bf88d, which matches the brief and the plans/context/units copy. It has 13 pages, rendered with pdftoppm at 100 dpi.

Times: every panel header t0–t1 and every "frame beat +x s" matches desc_v5.json to 0.01 s, checked by script. Every VISUAL STORY beat window matches desc_v5 beats[].beat_start/end.
Camera: the push/crane happens in B009 only. Every panel from P2 to P26 is the same locked overhead framing, and the beat files agree ("no camera move" rows B010–B021).
TARGET labels: the twice token appears in P8–P14 and is labelled TARGET in every block and in the B013/B014/B015 story paragraphs. The B016 guide entry is labelled TARGET timing in P15 and in the B016 story paragraph. WHY #3 is headed TARGET.

## Panel blocks

| P<n> | VERDICT | note |
|---|---|---|
| P1 | CONFIRMED | Push/crane 0.16–2.52 s beat-local (38.74–41.10) matches desc. Book top-left, keyboard corner top-right, empty pale-green tray, no stickers: all visible in p01. |
| P2 | CONFIRMED | Overhead and locked. Dark-green ticked line across the lower tray. Canoe with a cream "canoe" label above the left part. No numerals. |
| P3 | CONFIRMED | Yacht and galleon with labels. 2 and 4 printed. 8 is visibly fainter (still fading in). |
| P4 | CONFIRMED | Round dark-green "4" counter below the printed 4. A thin brass arrow-stroke runs up from 4 toward the yacht label. |
| P5 | OFF | The yacht label is green and the counter sits on the line right of 4 (between the 5th and 6th ticks), both correct. But it says "tied to the yacht label like a tag on a string": p05 (52.8 s) shows no string, loop or clasp. The counter stands free with only a brass eyelet. A real tie/clasp only appears in B019 (P22, p21a). Fix: drop "tied … string", or say "eyelet, not yet tied". |
| P6 | CONFIRMED | Bare line with 2, 4, 8 and empty felt. p06 and p07 are identical (md5 equal). |
| P7 | CONFIRMED | Same image as P6 (pixel-identical files). Shown once in the storyboard. |
| P8 | CONFIRMED | Folding rule hinged at 4: left leg flat from 0 to 4, right leg swung up toward 8. Token with glow and ticks between 4 and 8, labelled TARGET. |
| P9 | CONFIRMED | Rule straight 0→8. Yacht over 4 and galleon over 8 with labels. No canoe. Token unpulsed, labelled TARGET. |
| P10 | CONFIRMED | Canoe back. Galleon lifted high toward the centre. Canoe and yacht overlapping near 4. Rule and numerals unmoved. Token labelled TARGET. |
| P11 | CONFIRMED | Galleon/2, yacht/4, canoe/8. Token glowing (pulse), labelled TARGET. |
| P12 | CONFIRMED | Brass setting tool at top right holding a cream "anything" label at the 8 column. Galleon and yacht left over 2 and 4. Token labelled TARGET. |
| P13 | CONFIRMED | "anything" rests over 8. Token pulse, curved 4→8 link under the numerals, cards dimmed: all visible and labelled TARGET. |
| P14 | CONFIRMED | Only rule, line, 2/4/8, link and token, labelled TARGET. Frame 82.6 s is 0.42 s before t0 83.017, as stated. |
| P15 | CONFIRMED | Tray is completely empty felt in p15. Guide entry on cue is labelled TARGET timing (ALLOC-1840). |
| P16 | CONFIRMED | Wooden plank with green track and 3 stops. Canoe, yacht and galleon from small to large with labels. Brass arrow at the right end. |
| P17 | CONFIRMED | "c. 1600" cream tag with brass clip and compass mark, top of tray. Arrow at right. Caveat (not counted): the tag sits top-centre, up and to the left of the galleon (tag x≈650–880, galleon x≈855–1045), not directly over it. desc says the same. |
| P18 | CONFIRMED | Carriage marker with left/right arrowheads under the galleon on the track. Tag held (same position caveat as P17). |
| P19 | OFF | The label slides left toward the yacht, the sticker stays right, and the marker sits between the yacht and galleon stops: all correct. But "leaving a stamped impression" is not visible. A zoom of p19 at the label's old position (x≈880–1040) shows plain felt, the same as p18. The claim comes only from desc_v5 and the panel does not support it. Fix: remove it, or cite a frame that shows it. |
| P20 | CONFIRMED | p20a: label pushed back right past the galleon stop. Marker beyond the stop with a short dark-green/teal arrow pointing right. Tag unmoved. |
| P21 | CONFIRMED | p20: galleon, label and marker back at the right stop. Tag unchanged. |
| P22 | CONFIRMED | p21a: yacht label green, "4" counter tied by a clasp on its left. The counter→tag move is confirmed by groundtruth/v1/p21.jpg, where the 4 sits beside "c. 1600". |
| P23 | OFF | The register (3 teal keys in brass wells, track and stops staying) is correct. But "A brass keeper latches onto the galleon's key" is wrong for this beat. In p22 (120.0 s, B019) and p23 (125.3 s) the galleon key has only the cream knob/reader, with no keeper box. The brass keeper box first appears in p24 (129.8 s, B020). B020.md agrees: "keeper box closes around galleon size marker" and "layer why: leaf/key cards fold open, keeper latches over galleon size key, ribbon drops from date tag" (b016-020.json). desc_v5 P23 has the same error. |
| P24 | CONFIRMED | Leaf card and key card open on the bare wood at the left edge, outside the tray. Register, boats and tag hold. No keeper yet, which is correct. |
| P25 | OFF | The red ribbon hanging from the "c. 1600" tag clip is correct. But "everything else holds still" is wrong: the brass keeper box closes around the galleon's key in this beat. It is absent in P24 (p23, 125.3 s) and present in P25 (p24, 129.8 s). The keeper needs to be described here (B020), with its timing. |
| P26 | CONFIRMED | "[8]" chip at lower right under the register (under the galleon key). Frame +1.42 s. The Unit 3 camera move is excluded. The beat file B021 P3 says "tilts down from top-down to the low tray view". "Lifting off overhead" is loose wording for the same move and is not counted. |

## Section paragraphs

| Section | VERDICT | note |
|---|---|---|
| Intro (approval/sources/TARGET/caveat) | CONFIRMED | Matches APPROVED.md (21:48 EST, v5). TARGET scope (P8–P14 token/pulses/link and the B016 guide entry) is stated correctly. |
| PANEL BY PANEL intro | CONFIRMED | Generic method statement. |
| VS B009 | OFF | "The tray now fills the frame slightly left of centre" is wrong. In p02–p25 the tray spans x≈265–1130 of 1280, so its centre is ≈697, which is right of centre. The rest is confirmed: push/crane settles by 41.1, book cropped top-left, keyboard leaves frame, line, canoe, 2/4 printed, 8 fading at 45.3 s. |
| VS B010 | CONFIRMED | Counter "4" below the printed 4. Brass stroke up toward the yacht label. |
| VS B011 | OFF | Same defect as P5: "tied to the yacht label like a tag on a string". No tie is visible in p05. |
| VS B012 | CONFIRMED | Bare line with 2, 4, 8 held still through both questions. |
| VS B013 | CONFIRMED | Rule hinged at 4, then straight 0→8. Yacht/4, galleon/8. Both token sentences labelled TARGET. |
| VS B014 | CONFIRMED | Trade motion and settled positions match p10/p11. Token labelled TARGET. |
| VS B015 | CONFIRMED | Setting tool from top right, "anything" over 8, cleared tray with rule and numerals. Token/link labelled TARGET. Ravi voice matches desc beats.B015 voice=ravi. |
| VS B016 | CONFIRMED | Empty felt at 92.0 s, then guide with stops and boats by size, arrow travels right. Guide-entry timing labelled TARGET. |
| VS B017 | CONFIRMED | Tag drop and carriage marker. Same tag-position caveat as P17 (not counted). |
| VS B018 | OFF | "an impression stamped where it was" is not visible in p19 (see P19). Moves, marker and fixed tag are otherwise confirmed. |
| VS B019 | OFF | (1) "an exact echo of B011" is wrong. In B019 the counter sits left of the yacht label, attached by a clasp. In B011 it sits on the number line right of 4, untied. It is a recall, not an exact echo. (2) "A brass keeper latches onto the galleon's key" is the wrong beat. There is no keeper in p22 (120.0 s). It appears in B020 (see P23/P25). |
| VS B020 | OFF | Cards and red ribbon are correct. But "the whole tray holds still through the question" leaves out the keeper box that closes around the galleon key in B020 (absent at 125.3 s, present at 129.8 s; B020.md layer row). |
| VS B021 s1 | CONFIRMED | "[8]" chip lower right under the register. The Unit 3 move is excluded (wording caveat as in P26). |
| WHY 1 The picture argues… | OFF | "the green label and the tied 4 counter show it" refers to B011, where the counter is not tied (p05). Same root as P5. The boats-away answer is confirmed. |
| WHY 2 Arithmetic before words | CONFIRMED | Rule measures 4/8 with no boats (p08). Rule and numerals still during the trade (p10/p11). "anything" over 8 (p12/p13). |
| WHY 3 TARGET: the token… | CONFIRMED | Labelled TARGET. The token stays put while the words move, matching p10–p13. |
| WHY 4 Setups and payoffs | OFF | (1) "The single straight line set up in B009 becomes the size guide" is wrong. The panels show the line, rule and numerals cleared to an empty tray (p15) and then a new plank arriving (p16). It is replaced, not transformed. Use "is echoed by" instead. (2) "B019 repeats B011's … tied 4": B011's 4 is not tied (same root as P5). Tag, carriage, register, ribbon and [8] are confirmed. |
| WHY 5 One camera, one surface | CONFIRMED | Camera is locked overhead from P2 to P26. The move is saved for Unit 3. |

## Rendered PDF check

- 13 pages: cover (p1), 9 panel pages (p2–p10, 3 panels per page, P26 alone on p10), VISUAL STORY (p11–p12), WHY IT WORKS (p13).
- Every block sits to the right of its own panel. I checked all 26, including the off-by-one image mapping P20–P26 (p20a/p20/p21a/p22/p23/p24/p25). P7 is shown with the P6 image as stated.
- No text overflows or is clipped. Text is readable at 100 dpi. P8–P14 headers carry "NEW VISUAL (TARGET)". The P15 header has no TARGET tag, but its body labels the TARGET timing. That is acceptable.
- Note: the PDF has no text layer (pdftotext is empty, so the pages are images). This does not affect readability, but the text cannot be searched or copied.

OFF: 11  (panels P5, P19, P23, P25; VISUAL STORY B009, B011, B018, B019, B020; WHY IT WORKS 1, 4)

Root causes (4): untied counter in B011 described as tied (P5, VS B011, WHY 1, WHY 4b); stamped impression not visible (P19, VS B018); keeper latch placed in B019 instead of B020 (P23, P25, VS B019b, VS B020), with desc_v5 P23 sharing the error; plus single wording errors (VS B009 tray left of centre, VS B019a "exact echo", WHY 4a "becomes the size guide").
Result: not a pass (pass = 0 OFF). Per the brief, the fix is: edit the md, rebuild with build_appendix_u02_v5.py and re-run visual_gate.py --narration. This checker made no edits (task scope). desc_v5.json P23 "moves" should be corrected for the keeper too.

## Fix round 1 (author Ravi subagent, 2026-12-13 ~22:10 EST; checker verdicts above left unchanged)

Each OFF was re-verified on panels_v5 images (p05, p19, p21a, p22, p23, p24, p02 tray bounds) before editing VISUAL_NARRATION_v5.md. A recheck by a different fresh worker is still owed for pass = 0 OFF.

| OFF | fix in VISUAL_NARRATION_v5.md | verified on |
|---|---|---|
| P5 | "tied to the yacht label like a tag on a string" → counter "stands free with a small brass eyelet, not yet tied", between 5th and 6th ticks | p05: eyelet only, no string |
| P19 | "leaving a stamped impression" → "leaving plain felt behind" | p19: plain felt at old label position |
| P23 | keeper sentence removed → "galleon's key shows only its cream reader knob; the brass keeper does not arrive until B020" | p22 (120.0 s): no keeper |
| P25 | "everything else holds still" → adds "a small brass keeper box closes around the galleon's key in the register (absent in P24's frame at 125.3 s, in place here at 129.8 s). After that the tray holds" | p23 vs p24; B020.md:56/64 |
| VS B009 | "slightly left of centre" → "slightly right of centre (its centre near x 697 of 1280)" | p02–p25 tray x≈265–1130 |
| VS B011 | same as P5: free counter, brass eyelet, "not yet tied to anything" | p05 |
| VS B018 | "an impression stamped where it was" → "leaving plain felt where it was" | p19 |
| VS B019 | (a) "an exact echo of B011" → counter "now sits just left of the label, tied to it by a brass clasp: a recall of B011's green label and 4, not an exact repeat (in B011 the counter stood free on the number line right of the 4, with only an eyelet)"; (b) keeper removed → "galleon's key carries only its small cream reader knob (no keeper yet)" | p21a, p05, p22 |
| VS B020 | adds keeper box closing around the galleon key (absent 125.3 s, in by 129.8 s; B020 beat file layer row) before the ribbon; "then the tray holds still to the end of the question" | p23/p24; B020.md:56 |
| WHY 1 | "the tied 4 counter" → "the 4 counter beside it" | p05 |
| WHY 4 | (a) "becomes the size guide" → "is echoed by the size guide: the line, rule and numerals clear to an empty tray (P15) and a new wooden plank arrives with the same left-to-right track (P16)"; (b) "repeats B011's … tied 4" → "recalls B011's green label and 4 counter on purpose, now tied by a clasp" | p15, p16, p21a |

Non-counted caveats also corrected: P17, P18 and VS B017 now place the "c. 1600" tag "top centre, up and to the left of the galleon". P22 now says the counter is "tied to it by a brass clasp on its left" (it was confirmed before; this makes the wording consistent).
desc_v5.json was not edited. Its errors (P5 tied, P17/P18 tag position, P19 impression, P23 keeper, P25 missing keeper) are listed in unit-02/DESC_V5_ERRATA.md for APPLY rows 29372/29412/29452/29492.
Rebuild: build_appendix_u02_v5.py → unit-02-APPROVED-v5-narration-appendix.pdf (13 pages, 8,758,380 bytes, SHA-256 89ff7418a6842005ac64a118f5f725e5828867454143b85ea86ee85f6f149091). P25/P26 page and story/why pages rendered at 75–90 dpi: no overflow.
Gate: visual_gate.py --narration unit-02-APPROVED-v5.pdf 100 → pass True, score_out 100, visual_story_words 1490, why_words 387, panels_described 25/25, fails [], exit 0 (same on the appendix PDF).

## Re-check round 2 (independent fresh checker 9835e336, not the author or the round-1 checker; 2026-12-14 01:43 EST)

Inputs: VISUAL_NARRATION_v5.md (125 lines), panels_v5/*.jpg viewed directly (2x2 contact sheets at 640x360 plus 2–3x crops of p05, p18/p19, p21a, p22/p23/p24/p25), desc_v5.json, context/B020.md, and the appendix PDF your_files/section-zero/unit-02-APPROVED-v5-narration-appendix.pdf (SHA-256 89ff7418a6842005…, same as plans/context/units copy; 13 pages, A4 landscape, rendered with pdftoppm at 80 dpi and every page viewed). Approved PDF unit-02-APPROVED-v5.pdf is untouched (SHA-256 b07e4a918420…, matching APPROVED.md).
Scripted: all 25 `## P<n>` headers (beat, t0, t1) and every "frame beat +x s" match desc_v5.json panels to 0.01 s (P20–P26 mapped to p20a/p20/p21a/p22/p23/p24/p25). All 13 VISUAL STORY beat windows match desc_v5 beats beat_start/end (B021 s1 ends at 133.3 = sentence 1 only). Banned words ("thirteen", "transformer", "road"): 0 hits in the md.

### Fix round 1 items

| item | VERDICT | image evidence |
|---|---|---|
| P5 free counter + brass eyelet | CONFIRMED | p05 crop: dark-green "4" counter on the line between the ticks for 5 and 6 (x≈750–812; ticks at 740/822, 4-tick at 658), small brass eyelet on its upper-left rim, no string, loop or clasp. Yacht label dark green. |
| VS B011 same | CONFIRMED | same p05 evidence; "not yet tied to anything", "free counter". |
| P19 plain felt left behind | CONFIRMED | p18 vs p19 crops: label slid left next to the yacht label; its old spot (right of x≈880) is plain felt, no impression. Marker between yacht and galleon stops. Tag unmoved. |
| VS B018 plain felt | CONFIRMED | same p19 evidence. |
| P23 no keeper yet | CONFIRMED | p22 (120.0 s) crop: galleon key has the cream reader knob over a plain brass well like the other two keys; no keeper box. Same in p23 (125.3 s). |
| P25 keeper closes between 125.3 s and 129.8 s, then tray holds | CONFIRMED | p23 (P24 frame, 125.3 s) no keeper; p24 (P25 frame, 129.8 s) D-shaped brass keeper box around the galleon key, and red ribbon hanging from the "c. 1600" tag clip; p25 (P26) keeper still in place, nothing else moved except the [8] chip. Matches B020.md row "NEW: keeper box closes around galleon size marker" and layer row "keeper latches over galleon size key". |
| VS B009 tray slightly right of centre | CONFIRMED | tray spans x≈270–1130 of 1280 in p02–p25, centre ≈700. |
| VS B019 recall not exact repeat + clasp + no keeper | CONFIRMED | p21a crop: "4" counter just left of the green yacht label, attached by a brass clasp on the label's left edge; in p05 it stood free on the line. p21 shows the counter later beside the tag. p22: no keeper. |
| VS B020 keeper then ribbon then hold | CONFIRMED | p23 vs p24 as above; leaf and key cards open on the bare wood at the left edge outside the tray (p23). |
| WHY 1 "the 4 counter beside it" | CONFIRMED | no tie claimed; p05. |
| WHY 4 "echoed by", line cleared → new plank; "now tied by a clasp" | CONFIRMED | p14 (line, rule, numerals), p15 empty felt, p16 new wooden plank with green track and stops; p21a clasp. |
| P17 / P18 / VS B017 tag top centre, up-left of galleon | CONFIRMED | p17/p18: tag x≈650–880 (tray centre ≈700), galleon x≈860–1050, tag at the top. |
| P22 clasp on its left | CONFIRMED | p21a: clasp between counter and the left edge of the yacht label. |

### Spot-check of all other blocks and paragraphs

CONFIRMED against the images: P1 (book top-left, keyboard top-right, empty tray, angled), P2, P3 (8 fainter), P4 (counter below 4, brass stroke up to the yacht label), P6/P7 (bare line, identical frames), P8 (rule hinged at 4, right leg raised, token glow between 4 and 8), P9 (straight rule, yacht/4, galleon/8, no canoe), P10 (galleon high centre, canoe and yacht overlapping near 4), P11 (galleon/2, yacht/4, canoe/8, token glow), P12 (brass setting tool top right holding "anything" over 8), P13 (token glow, curved 4→8 link, cards dimmed), P14 (only rule, line, numerals, link, token), P15 (empty felt), P16 (plank, three stops, boats small→large, brass arrow at right), P20 (p20a label right past the stop, marker with short arrow pointing right), P21 (p20 settled at right stop), P24 (cards outside tray), P26 ([8] chip lower right under the galleon key). Intro, VS B010, B012–B017, B021 s1, WHY 2, WHY 3 (TARGET), WHY 5: CONFIRMED.

### Rendered PDF

Every page viewed at 80 dpi: cover; panel pages 1/9–9/9 with each block beside its own image (P7 on page 3/9 with the P6 image, P26 alone with P25 on 9/9); VISUAL STORY on 2 pages; WHY IT WORKS on 1 page. The round-1 wording appears in the PDF: P5 "stands free with a small brass eyelet, not yet tied", P17/P18 tag "top centre", P19 "leaving plain felt behind", P22 "brass clasp on its left", P23 "brass keeper does not arrive until B020", P25 keeper box "absent in P24's frame at 125.3 s, in place here at 129.8 s", VS B009 "right of centre", VS B011/B018/B019/B020 and WHY 1/WHY 4 as in the md. No text overflows, is clipped, or runs into an image. P8–P14 headers carry "NEW VISUAL (TARGET)".

### Caveats (not counted)

- Line-number pointers drifted: the Fix round 1 table and DESC_V5_ERRATA.md cite B020.md:56/:64, but those rows are now at B020.md:63 (keeper box closes) and :71 (layer why). The quoted text still exists, so the evidence holds. A future errata touch should cite the text, not the line number.
- "between the fifth and sixth ticks" (P5, VS B011) counts tick values with 0 as the first tick; the counter sits between the 5 and 6 marks. This is correct under that reading.
- The PDF still has no text layer (image pages). It is readable, but the text cannot be searched.

OFF: 0. CONFIRMED: 45 (26 panel blocks P1–P26 incl. P7, 13 VISUAL STORY paragraphs, 5 WHY IT WORKS paragraphs, intro). All 11 round-1 OFFs and the 4 caveat corrections are fixed. Result: PASS (pass = 0 OFF). This checker made no edits to the narration, the PDF, desc_v5.json or the approved PDF.
