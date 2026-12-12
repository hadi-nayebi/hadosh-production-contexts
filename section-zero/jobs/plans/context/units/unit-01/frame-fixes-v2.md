# Unit 1 comic PDF v1 — frame fixes for v2 (audit, no rebuild)

Scope: Hadi defects (a) MEANING prop in B001 panel, (b) WORDS→NUMBERS arrow
absent, (c) reviewer FAIL (`review.md`): LLM reveal + curl arrow not visible,
ENGLISH/pencil/fork weak at panel scale. Sources read: `build_pdf.py`,
`frame-comparison.md`, `review.md`, `frames-inventory.md`, all 25 frames in
`frames/` (contact sheet), oned intake `~/workspace/section-zero/assets-intake/oned/`
(beat-pdfs + assets listing). Frame coords below are in source-frame pixels,
1152×648 unless noted. Page coords are `build_pdf.py` page space, 2600×1463.
All crops are 16:9 so panels stay undistorted. Nothing here paints over a
frame; every fix is a frame swap, an honest crop edge, a disclosed comic
overlay, or a requested live-player render.

## Headline findings

1. **MEANING is baked into the only B001 settled frame.** It appears in
   `frames/b001-handoff-5.27s.png` (x480–645, y535–590, front-centre, right
   of WORDS x340–475), and also in `b002-entry-5.30s.png`,
   `b003-handoff-14.53s.png`, `b004-entry-14.57s.png` (none of those three is
   used in v1 — panel 1.3 is the only MEANING panel). No frame in `frames/`
   or oned shows WORDS+NUMBERS settled without MEANING: the oned package has
   only Entry/Middle/Handoff stills per beat, and B001-middle (2.63s) has
   WORDS only, NUMBERS not yet landed. So from existing frames the fix is a
   crop whose bottom edge sits above the WORDS/MEANING row (panel 1.3 below,
   visually verified). The clean fix is a live-player render at ~3.5s —
   `src/B001.md:124` records the settled hold at 3.5s as WORDS/NUMBERS/LLM/
   open book with no MEANING — which would fix MEANING **and** the missing
   LLM in one frame. Recommend requesting that render; ship the crop only
   as interim.
2. **No existing frame shows the WORDS→NUMBERS curl arrow.** It is transient
   in the film (~9.8–11.5s, full 10.2–11.2s; `src/B003.md:117-119`), and the
   nearest stills are `b003-entry-9.37s.png` (before) and
   `b003-middle-11.97s.png` (after fade). No arrow/curl asset exists in
   `oned/assets/` either (searched `*arrow*/*curl*/*loop*`: none; the live
   atlas is not in oned, `src/B003.md:140`). Two routes: live render at
   ~10.4s (arrow held full, count landed — `src/B003.md:118`), or the
   code-drawn comic overlay specified for panel 2.1 below, disclosed as an
   overlay in `frame-comparison.md`, never passed off as frame content.
3. **LLM reveal cannot be fixed from existing frames.** The CRT is blank
   teal in every B001–B005 still; no LLM lettering exists in any frame in
   `frames/` or as an oned asset. Do not code-draw "LLM" onto the CRT —
   that would fake a frame. Fix = live render at ~2.0s (CRT reads "LLM"
   full, book open; `src/B001.md:121`) for panel 1.2, or the 3.5s render
   above for 1.3. Until then, correct the description page, which currently
   claims "CRT reveals LLM" for a panel that shows a blank CRT.
4. **ENGLISH/pencil/fork weakness is fixable from existing frames** by one
   swap (B004 middle→handoff) plus 16:9 zoom crops (1.33× enlargement) on
   panels 1.2, 1.4, 2.1, 2.2, 2.3. Exact crops below.

## Panel-by-panel fix list

### Page 1

- **1.1 B001 entry — KEEP.** `frames/b001-entry-0.00s.png`, no crop, balloon
  unchanged. Reviewer CONFIRMED.
- **1.2 B001 middle — CROP (zoom) + live-render request.**
  Keep `frames/b001-middle-2.63s.png`, crop `(192,162,1056,648)` (864×486):
  book + risen WORDS + CRT fill more of the panel (1.33×). Retarget balloon
  tail from (1980,470) to ~(1850,560) so it points at WORDS, not the shelves.
  LLM still absent (blank CRT) — only a live render at ~2.0s fixes that;
  do not draw it in.
- **1.3 B001 handoff — CROP OUT MEANING (Hadi defect a).**
  Keep `frames/b001-handoff-5.27s.png` but crop `(107,0,1045,528)`
  (938×528). Bottom edge y528 sits above the WORDS/MEANING tops (~y535), so
  both front-row props are excluded by the crop edge — verified by rendering
  this exact crop: open book + NUMBERS (x500–680, y470–525, fully inside) +
  CRT, **no MEANING, no sliver**. WORDS is also cropped out; acceptable
  because WORDS is shown in 1.2 and this panel's job is "numbers landed".
  No rectangle can keep WORDS+NUMBERS and exclude MEANING (MEANING sits
  between them in the front row), so do not attempt a tighter crop.
  Move balloon to box (300,90,760) over the shelves, tail to ~(560,1240)
  pointing at NUMBERS; **remove the DROP! burst** (it celebrated the drop
  Hadi objected to and labels motion the still doesn't show).
  Disclose in `frame-comparison.md`: "MEANING excluded by crop; source still
  contains it." Preferred replacement when available: live render ~3.5s
  full frame (WORDS+NUMBERS+LLM, no MEANING), no crop.
- **1.4 B002 — SWAP + CROP (ENGLISH legibility).**
  Swap `frames/b002-middle-7.33s.png` → `frames/b002-handoff-9.33s.png`,
  crop `(192,162,1056,648)`. In the handoff still ENGLISH is front-row
  (x335–500, y535–580) beside WORDS, roughly twice the glyph height of the
  middle still's raised-but-small ENGLISH (x340–475, y425–455); with the
  crop it reads clearly at panel scale. Trade-off: ENGLISH reads settled,
  not flying — so **remove the FLY! burst**. (Alternative if the raised pose
  must stay: keep middle + same crop; ENGLISH gains 1.33× but stays the
  smallest text prop on the page. Not recommended.)
  Balloon box/tail unchanged; tail (2050,1150) still lands near WORDS.

### Page 2

- **2.1 B003 middle — CROP + CODE-DRAWN CURL ARROW (Hadi defect b).**
  Keep `frames/b003-middle-11.97s.png`, crop `(144,108,1104,648)`
  (960×540): WORDS (frame x340–475, y535–585) and "1, 2, 3…"
  (x515–730, y475–525) enlarge 1.2×; book and CRT stay in frame.
  No real frame has the arrow (finding 2), so draw it as a comic overlay
  **inside this panel**, between WORDS and the count — this is where the
  film's arrow lives (B003), not in the page-1 gutter. Exact placement in
  page coords (panel layout x45, y45, w1280; crop scale 1280/960 = 1.333;
  WORDS centre maps to page ~(408,660), count centre to ~(694,580)):
  - Path: cubic Bézier from **(450,618)** (just above/right of WORDS),
    control points **(520,540)** and **(600,640)** — the second control
    pulled down makes the visible curl/loop — ending **(648,562)**, just
    left/below the "1,".
  - Arrowhead at (648,562): filled triangle, tip at (672,548) pointing
    up-right into the count, base corners (622,540) and (634,586).
  - Stroke: green (46,160,80) width 15, round caps, over a black underlay
    stroke width 23 (same path) so it reads as inked comic overlay against
    the brown table. Draw after panels, before balloons; balloon
    (80,50,1020) bottom edge is ~y330, so no collision.
  - Disclose in `frame-comparison.md` as code-drawn overlay standing in for
    the transient 10.2–11.4s film arrow; replace with live render ~10.4s
    when available and delete the overlay.
  - Optional, only if Hadi wants the arrow on page 1 as well: gutter arrow
    from panel 1.2's right edge (2560,430) curving down-left to panel 1.3's
    NUMBERS (560,1240) would cross panel 1.4 — do not do this; one arrow,
    in 2.1, is the film's placement.
- **2.2 B004 — SWAP + CROP (pencil/squiggle).**
  Swap `frames/b004-middle-15.33s.png` → `frames/b004-handoff-16.07s.png`
  (squiggle complete on card, pencil tip at stroke end; middle still's card
  is blank) and crop `(288,162,1152,648)` (864×486): card (x500–730,
  y545–585) + pencil (x690–850) + count + CRT fill the panel; card grows
  from ~20% to ~27% of panel width. **Remove DRAW!** or keep only if SFX
  are ruled sanctioned — the drawn squiggle now shows the action itself.
  Balloon tail retarget (2050,480) → ~(1980,600) toward the card.
- **2.3 B005 handoff — CROP (fork legibility).**
  Keep `frames/b005-handoff-19.57s.png`, crop `(288,162,1152,648)` (same as
  2.2, so the card sits in the same place across the page turn): fork card
  and dashed branches (x560–720 on the card) enlarge 1.33×. Tighter crops
  were rejected: `(384,189,1152,621)` clips WORDS to "ORDS". Keep FORK!
  only under the same SFX ruling as 2.2.
- **2.4 B006 handoff — KEEP.** `frames/b006-handoff-23.30s.png`, no crop.
  Reviewer CONFIRMED (CRT fork visible).

### Page 3

- **3.1 B007 handoff — KEEP.** Reviewer CONFIRMED; balloon already crowds
  but does not cover TRANSFORMER — do not crop (would worsen crowding).
- **3.2 B008 middle — KEEP.** Reviewer CONFIRMED. CLEAR! subject to SFX
  ruling.
- **3.3 B009 hinge — KEEP panel, FIX description.** Panel CONFIRMED, but
  `build_pdf.py` ROWS B009 text says "closed book left, celadon tray
  centre" while `review.md` found the description page claiming "CRT
  right" — the frame has no CRT. Ensure v2 description reads exactly:
  "closed book left, celadon tray centre, static wide; no CRT in frame."

## Builder changes needed (for whoever rebuilds; not done here)

1. `build_pdf.py`: add optional `crop=(x0,y0,x1,y1)` per PANELS entry;
   `paste_panel` crops before resize. Crops: 1.2 `(192,162,1056,648)`,
   1.3 `(107,0,1045,528)`, 1.4 `(192,162,1056,648)`, 2.1 `(144,108,1104,648)`,
   2.2/2.3 `(288,162,1152,648)`. Frame swaps: 1.4 → `b002-handoff-9.33s.png`,
   2.2 → `b004-handoff-16.07s.png`.
2. Add `curl_arrow(page)` overlay per 2.1 spec; remove SFX DROP! (1.3) and
   FLY! (1.4) unconditionally; DRAW!/FORK!/CLEAR! pending Hadi/Ravi SFX
   ruling (`review.md` defect 6).
3. Balloon/tail moves: 1.2 tail ~(1850,560); 1.3 box (300,90,760), tail
   ~(560,1240); 2.2 tail ~(1980,600).
4. Description pages: B001 row must not claim LLM visible in panels until a
   live render lands (say "CRT blank in stills; LLM reveal pending live
   render"); delete the MEANING OPEN item once 1.3 crop ships, replaced by
   the crop disclosure; B009 row per 3.3; label times as chapter spans.
5. `frame-comparison.md`: update 1.3/1.4/2.1/2.2 rows (new frames, crops,
   arrow overlay disclosure).

## Still needs live-player renders (cannot be fixed from existing frames)

- **t≈3.5s** full frame → replaces 1.3 crop (WORDS+NUMBERS+LLM, no MEANING).
- **t≈2.0s** full frame → panel 1.2 (LLM reveal on CRT).
- **t≈10.4s** full frame → panel 2.1 (real curl arrow held, count landed),
  retiring the code-drawn overlay.
Until these land, v2 with the crops + disclosed overlay above removes the
MEANING prop, shows a WORDS→NUMBERS arrow, and makes ENGLISH/pencil/fork
legible; the LLM reveal remains honestly absent and flagged, not faked.

Panels changed: 1.2, 1.3, 1.4, 2.1, 2.2, 2.3 (6 of 11). Panels kept: 1.1,
2.4, 3.1, 3.2, 3.3. No PDF rebuilt, nothing committed, HQ untouched.
