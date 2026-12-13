# Unit 2 storyboard v1: fresh-worker panel check

Checked 2026-12-12 ~19:30 EST by a fresh worker that did not build the PDF. I compared each frame and its comic panel side by side at 800 px (made with PIL, kept in /tmp only). I checked numeral colour by pixel sampling. I rendered the PDF at 60/130/200 dpi to check balloons.
Inputs: groundtruth/v1/p01–p25.jpg, panels_v1/p01–p25.jpg, unit-02-storyboard-v1.pdf (14 pages, 27 storyboard panels), desc_v1.json, TRANSCRIPT_v1.md.
Frames p06 and p07 are confirmed pixel-identical (same md5). Comic panels p06 and p07 are also identical, as intended.

## Comic panel vs frame

| panel | verdict | issues |
|---|---|---|
| p01 | CONFIRMED | Look note only: the frame's warm light and the book's cast shadow are flattened. Objects, positions, camera and the keyboard/monitor corner all match. |
| p02 | OFF (look) | The tray rim is redrawn as 3–4 concentric bands. The frame has one green rim and one inner lip. The "canoe" label is in heavy bold; the frame uses regular weight. |
| p03 | OFF (look) | Numerals 2 and 4 read near-black, measured RGB ≈ (38,38,27) against the frame's teal-green ≈ (29,75,54). The tray surface is speckled and grungy, with a sketched inner border. Labels are heavy bold. |
| p04 | OFF (look) | The lookup arrow from 4 to the yacht is dark/black; in the frame it is a thin brass/gold arrow. The tray has a dark stippled edge vignette the frame lacks. Numerals are desaturated (G≈52 vs 75). |
| p05 | CONFIRMED | Numerals are slightly desaturated but still read green. |
| p06 | OFF (look + content) | Numerals 2/4/8 are black-outlined and near-black (≈36,44,32), not teal-green. The book's bottom corner is redrawn with an invented folded/bracketed corner. The tray rim has multiple bands. |
| p07 | OFF (look + content) | Same image as p06, so the same issues (frame is pixel-identical to p06). |
| p08 | OFF (content + look) | The brass rule's second arm is about twice as steep. Frame: its tip rises about 47 px over the line (800-px scale) and ends near x≈610. Panel: it rises about 85 px and ends near x≈600. Numerals are near-black (≈36,42,30). |
| p09 | OFF (look) | Hatching along the tray's inner rim (top and bottom) reads like scribbled handwriting, i.e. invented pseudo-text that is not in the frame. |
| p10 | CONFIRMED | Positions of the mid-trade canoe/yacht overlap and the lifted galleon match. |
| p11 | OFF (look) | Label weights are inconsistent: "galleon" and "canoe" are heavy bold serif-like and "yacht" is medium. The frame uses one regular sans for all three. The book is drawn as a thick multi-layer stack. |
| p12 | CONFIRMED | Halftone-dot tray texture is style only. The setting tool, "anything" label and positions match. |
| p13 | OFF (look) | Numerals are near-black (≈37,45,29), not teal-green. |
| p14 | CONFIRMED | — |
| p15 | OFF (look) | The tray's dark-green inner rim stroke is replaced by brown/beige concentric rings. |
| p16 | OFF (look) | The size guide is a darker mid-brown with heavy grain; the frame's guide is pale honey oak. The guide line is near-black, not dark teal. |
| p17 | OFF (look) | The "c. 1600" text and compass rose are black, not dark green. The guide is darker brown. Labels are bold. |
| p18 | OFF (look) | "c. 1600" is heavy bold black, not regular dark green. The guide is darker brown. |
| p19 | OFF (content) | The carriage marker is drawn at the canoe stop (far left, x≈270/800). In the frame it sits between the yacht and galleon stops (x≈535/800), so the size of the move is misdrawn. The galleon sticker correctly stays at the right and only its label slides left. |
| p20 | CONFIRMED | — |
| p21 | OFF (look) | Doubled/stray tick strokes at the canoe stop. The marker ring is larger than in the frame. The guide is darker. |
| p22 | CONFIRMED | The register's inner frame is slightly lighter (minor). |
| p23 | OFF (content) | The key card's bow is a filled flower/quatrefoil. In the frame it is an open trefoil ring with three holes. |
| p24 | OFF (content) | Key bow drift as in p23. The red ribbon is longer and hangs lower beside the mast than the frame's short ribbon. |
| p25 | OFF (content + look) | The "c. 1600" tag has invented torn/ragged paper edges; the frame's tag is a clean rectangle. The yacht is filled solid teal; the frame's is a white hull with teal stripes. Key bow drift. The book is drawn larger. |

## Totals

- **CONFIRMED: 7/25** (p01, p05, p10, p12, p14, p20, p22). **OFF: 18/25.** **MISSING: 0/25.** Every frame object and text is present, and all on-screen words are spelled correctly ("canoe", "yacht", "galleon", "anything", "c. 1600", "[8]", 2/4/8, the "4" counter).
- **Content issues: 9.**
  - p06 and p07: invented book corner.
  - p08: rule arm angle.
  - p19: marker position.
  - p23, p24 and p25: key bow shape.
  - p24: ribbon length/position.
  - p25: torn tag edges.
- **Look issues: 20.**
  - Numerals near-black instead of teal-green: p03, p06, p07, p08, p13.
  - Tray rim/surface restyled, and inconsistent from panel to panel: p02, p03, p04, p06, p07, p15.
  - p04: lookup arrow black instead of brass.
  - p09: pseudo-handwriting hatching.
  - Label weight bold or inconsistent: p02, p11.
  - Guide colour darker: p16, p17, p18 (each also has a tag or line colour drift).
  - p21: stray ticks and a larger ring.
  - p25: yacht solid teal.
- **Transcript issues: 0 word errors.** All B009 s2 → B021 s1 sentences appear in order, exactly once. B019 s2 is split across P23/P24, which is fine. One punctuation note: P23 and P24 add "--" continuation marks that are not in TRANSCRIPT_v1.md. P1 letters the Unit 1 hinge line "Let's try the simplest thing.", which is declared as hinge-in in the transcript header, so it is not a duplicate.
- **Balloon-cover issues: 2.**
  - P11 and P13: the balloon's bottom scallop touches/clips the galleon's mast tip.
  - Near-miss, not counted: P10 abuts the galleon's bowsprit with about 0 gap. P18 and P26 come within a few px of the "c. 1600" tag, and P22 within a few px of the "4" counter, without overlapping.

## (a) Transcript check

The lettered balloons were read off 130/200 dpi renders; the PDF has no text layer for balloons. Every balloon matches desc_v1.json `balloon_text`. A programmatic join of balloon_text for P2–P27 (with the "--" marks removed) equals the joined B009–B021s1 lines of TRANSCRIPT_v1.md exactly.

## (c) desc_v1.json "moves" vs frames

| PDF panel (img) | issue |
|---|---|
| P5 (p05) | "4 counter slides up beside the line": it sits on the line right of 4, between the 5th and 6th ticks, not beside the 4. Minor. |
| P10 (p10) | "canoe and yacht overlap at 4": the canoe is left of 4 (about 3) and overlaps the yacht, which is at 4. Minor. |
| **P19 (p19)** | **Wrong.** "The galleon and its label slid left next to the yacht": in the frame only the galleon LABEL slid left; the galleon sticker stays at the right end. The marker moved left only to between the yacht and galleon stops. |
| **P22 (p21)** | **Unsupported.** "4 counter … reappears top-left, tagging the yacht again": the counter sits at the top of the tray, immediately left of the "c. 1600" tag, with its cord/key pointing toward that tag. Nothing on screen links it to the yacht. |
| P23 (p22) | "The guide is replaced by an order register": the wooden guide stays (its line and stops are still visible). A register rail with three teal keys is inset into it. |
| All others | Agree with their frames. |

Timing caveat (not a frame mismatch): some frames are taken after the line's spoken window ends. P2 (spoken to 41.7, frame 42.5), P20 (to 104.3, frame 105.8), P22 (to 109.1, frame 110.0) and P23 (to 111.7, frame 114.0) show end states. The desc admits this for P20. This is part of the open one-clock item (≈2.13 s camera offset).

## Fix list for v2 (smallest set to reach CONFIRMED)

1. p19: move the marker to between the yacht and galleon stops. Fix the P19 desc: label only, sticker stays.
2. p08: flatten the rule arm to the frame's angle.
3. p23, p24, p25: redraw the key bow as an open trefoil ring.
4. p25: clean rectangular tag, white-and-teal yacht. p24: shorter ribbon.
5. p03, p06, p07, p08, p13: recolour numerals to teal-green ≈ (29,75,54).
6. p17, p18: "c. 1600" and compass in dark green, regular weight.
7. One consistent tray rim/surface across all panels (frame: single green rim + dark-green inner lip, plain surface). Lighter honey guide (p16–p21). Brass lookup arrow (p04). Remove p09 rim pseudo-text and the p06/p07 book corner. Uniform regular label weight.
8. P11 and P13: lift the balloon or move it a few px so it clears the galleon's mast tip.
9. Fix the P22 and P23 desc wording. Drop the "--" marks or note them as layout-only.
