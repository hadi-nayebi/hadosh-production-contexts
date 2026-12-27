# G11 frame check: every hit vs the delivered videos (Dec 24, 2026)

Read-only. Method: every G11 pair in `checks-baseline/u{3,4,5,6}-g8-11.json`
(36 pairs; U5 has none) was checked at its worst frame in the delivered video
(U3 `Unit-03-Ravi-v6.mp4` 4084 f, U4 `Unit-04-Ravi-v5.mp4` 1962 f,
U6 `Unit-06-Ravi-v5b.mp4` 2346 f; Blender frame f = video index f−1), with the
cover rect (red) and point rect (cyan) from `checks-baseline/fd-uN.json` drawn
on the crop. Persistent pairs were also checked at a settled frame. No Blender
render, nothing changed.

Evidence sheets (same numbering as below):
`g11-frame-check/sheet-u3.png`, `sheet-u4.png`, `sheet-u6.png`,
`sheet-extra.png` (settled/context frames), `sheet-zoom.png` (corner cases).

## Verdict classes

- **A — real, settled/persistent defect:** pixels overlap while the layout is
  meant to be read. Fix in layout.
- **B — real pixel overlap, transient:** a card flying in/out, landing bounce,
  drum exit or camera move passes over the point. Not a box artefact; whether
  it is acceptable is a motion decision, not a layout fix.
- **C — box artefact / clearance only:** rects overlap or come within 8 px, but
  the pixels are clear (cone/pin bbox corner is empty, or gap is positive).
- **D — off-screen artefact:** the overlap region is (almost) entirely outside
  the frame; nothing visible overlaps.

**Counts: 12 A, 14 B, 8 C, 2 D, of 36.**

Two systematic findings about the check itself:

1. **The reported span mixes overlap with clearance.** `frames` lists every
   sampled frame with gap < 8 px, including positive gaps. Example U3#7
   "f2581-4084" is overlap on only 2 samples (f2581, f2585, the landing
   bounce); settled gap is **+6.9 px** to the end of the unit. Read the
   "neg samples" column below, not the span, for overlap duration.
   (Sampling is every 4th frame, so 1 sample ≈ up to ~7 frames of overlap.)
2. **Cone bounding boxes false-positive at corners** (U3#10–12, U4#11):
   the cone's bbox corner is empty, so a card corner inside the bbox need not
   touch cone pixels. U4#11 reports 312 negative samples and the pixels are
   clear the whole time.

## Unit 3 (17 pairs) — card entry over the tray, f2553–2593

All 17 are the boat-name cards flying in and landing. No settled defect;
the one long span (#7) is clearance-only once landed.

| # | Pair | Worst | Neg samples | Pixel evidence | Verdict |
|---|---|---|---|---|---|
| 0 | Rim speedboat / Head longship | −52.2 f2573 | 1 | Head rect 40×50, 100% inside card, centre in card; no head pixels visible — card fully occludes it mid-flight | B |
| 1 | Rim speedboat / Head kayak | −28.8 f2573 | 1 | 65% of head rect in card; cone visible left/below card edge, rest behind card | B |
| 2 | Rim houseboat / Head coracle | −28.2 f2565 | 1 | 66% in card; cone tip visible below card bottom edge | B |
| 3 | Rim speedboat / Map pin longship | −19.4 f2573 | 1 | Pin 100% inside card, occluded | B |
| 4 | Rim speedboat / Head trireme | −17.7 f2573 | 1 | 39% in card; cone visible right of card, left part behind it | B |
| 5 | Rim houseboat / Map pin coracle | −17.3 f2565 | 1 | Pin 100% in card rect, at bottom edge | B |
| 6 | Rim hovercraft / Head yacht | −14.3 f2557 | 1 | Cone base rests on card top edge, pin ring half behind card (zoom sheet) | B, minor |
| 7 | Rim speedboat / Head hovercraft | −14.3 f2585 | 2 (f2581–2585) | Landing bounce: card top edge covers cone bottom 52×14 px. Settled f2601–4084 gap **+6.9 px**, cone fully clear (extra sheet f2701) | B; settled = C |
| 8 | Rim speedboat / Map pin kayak | −11.8 f2573 | 1 | 72% of pin in card left edge | B |
| 9 | Rim speedboat / Map pin hovercraft | −8.7 f2585 | 2 (f2581–2585) | Pin at card top-right corner during bounce, clear after f2593 | B |
| 10 | Rim speedboat / Head canoe | −8.4 f2573 | 1 | Cone fully visible below-left of card with clear gap; bbox corner empty | C |
| 11 | Rim hovercraft / Map pin yacht | −7.4 f2557 | 1 | Pin ring sits just above card top edge, clear | C |
| 12 | Rim houseboat / Head canoe | −7.1 f2565 | 1 | Cone fully visible above card, clear gap | C |
| 13 | Rim speedboat / Map pin trireme | +0.9 f2573 | 0 | No overlap; 0.9 px clearance only | C |
| 14 | Rim hovercraft / Head longship | +1.3 f2553 | 0 | No overlap; 1.3 px clearance | C |
| 15 | Rim speedboat / Head yacht | +3.2 f2577 | 0 | No overlap; 3.2 px clearance | C |
| 16 | Rim speedboat / Map pin canoe | +7.2 f2573 | 0 | No overlap; 7.2 px clearance | C |

## Unit 4 (13 pairs)

| # | Pair | Worst | Neg samples | Pixel evidence | Verdict |
|---|---|---|---|---|---|
| 0 | Rim cutter / Head houseboat | −46.1 f1889 | 2 (f1885–1889) | Head 100% inside cutter card, occluded. End sequence: at f1851 head/pin are clear left of the card; camera/card move brings card over them | B |
| 1 | Rim cutter / Map pin houseboat | −34.5 f1889 | 2 (f1885–1889) | Same moment as #0, pin 100% in card | B |
| 2 | Rim speedboat / Head yacht | −23.2 f153 | 35 (f57–61, f89–217) | 89% of head rect in card, centre in card; head behind card left edge through the early camera move | **A** |
| 3 | B043 Patrol course / Head houseboat | −21.3 f1021 | 74 (f989–1281) | Cutter model hull sits on houseboat head; head 100% in model rect, occluded under hull, settled f1101 same. This is Hadi's #10 | **A** |
| 4 | Rim speedboat / Head hovercraft | −20.5 f57 | 31 (f21–217, intermittent) | Cone partially behind card top-left during early camera move; clear at some frames (f101 gap +6.0) but overlapping most of f137–217 | **A** |
| 5 | Rim speedboat / Map pin yacht | −15.2 f153 | 22 | Pin 98% in card | **A** (same layout as #2) |
| 6 | Rim speedboat / Map pin hovercraft | −12.8 f57 | 21 | Pin 81% in card | **A** (same layout as #4) |
| 7 | Rim galleon / Head carrack | −10.6 f1901 | 1 | Overlap region x −69…5: only a 5×11 px sliver on screen; carrack head is off-screen left, galleon card partly off-screen. Nothing visible overlaps | D |
| 8 | Rim trireme / Head cutter | −9.3 f1893 | 1 | Overlap x −45…9, on-screen 9×9 px sliver at left edge; cutter head off-screen, no visible overlap | D |
| 9 | B043 Patrol course / Map pin houseboat | −9.2 f1021 | 74 (f989–1281) | Pin under cutter hull with #3 | **A** |
| 10 | Rim speedboat / Map pin galleon | −8.6 f221 | 12 (f177–221) | Pin at card left edge, 66% in card rect, hidden behind edge | **A**, minor |
| 11 | Rim trireme / Head hovercraft | −7.0 f1851 | 312 (f629–1869) | Rect overlap 13×7 px at trireme card top-right corner, but cone pixels are clear of the card corner at f1001/f1851 (zoom sheet): cone bbox bottom-left corner is empty | C |
| 12 | Rim speedboat / Head galleon | −6.4 f221 | 14 (f169–221) | Cone tip touches/goes behind card left edge | **A**, minor |

## Unit 5 (0 pairs)

G11 passes (2 covers × 26 points). Nothing to frame-check.

## Unit 6 (6 pairs) — drum cards over arrow balls

| # | Pair | Worst | Neg samples | Pixel evidence | Verdict |
|---|---|---|---|---|---|
| 0 | Drum 2 rim / Head speedboat | −32.3 f113 | 167 (f113–777) | Speedboat ball inside AGE drum lower area, 93% of head rect in drum; still there settled f401, ball drawn on the drum face. Hadi's #26 | **A** |
| 1 | Drum 2 rim / Pin speedboat | −25.0 f113 | 166 | Pin 100% in drum with #0 | **A** |
| 2 | Drum 2 rim / Head longship | −21.5 f113 | 165 (f113–769) | Longship ball inside AGE drum left edge, 100% in rect, settled f401 same | **A** |
| 3 | Drum 2 rim / Pin longship | −19.6 f113 | 164 | Pin 100% in drum with #2 | **A** |
| 4 | Drum 1 rim / Head longship | −18.0 f773 | 2 (f773–777) | As drums exit, longship line/ball meets PRICE drum bottom-right corner; ball hidden behind corner | B, minor |
| 5 | Drum 1 rim / Pin longship | −17.8 f773 | 2 (f773–777) | Same corner as #4 | B, minor |

## What this means for the fix list

- **Layout fixes needed (A, 12 pairs but 4 layouts):**
  1. U4 early speedboat card vs yacht + hovercraft heads/pins (#2, #4, #5, #6)
     and galleon head/pin at its left edge (#10, #12) — one card placement.
  2. U4 patrol-course cutter model on houseboat head/pin (#3, #9) — Hadi #10.
  3. U6 AGE drum (Drum 2) over speedboat and longship balls (#0–#3) — Hadi #26.
- **Motion decision, not layout (B, 14):** U3 card entry crosses heads/pins for
  ~1 sample each (cards occlude points mid-flight, then land clear); U4 end
  sequence cutter card over houseboat head/pin f1885–1889; U6 drum-exit corner
  f773–777. If entry/exit crossings are acceptable motion, these need no fix;
  G11 should not count a moving cover the same as a settled one.
- **No fix (C/D, 10):** clearance-only, cone-bbox corners, off-screen rects.

## Suggested G11 refinements (for the checks job, not done here)

1. Report overlap frames (gap < 0) and clearance frames (0 ≤ gap < 8)
   separately; the current merged span overstates persistence (U3#7).
2. Clip rects to the frame before the gap test, or require the overlap region
   to be on screen (U4#7, #8).
3. Use a tighter point shape for cones (tip/pin centre + radius, or the cone
   silhouette) to kill bbox-corner false positives (U3#10–12, U4#11).
4. Tag hits where the cover is moving fast (entry/exit) separately from
   settled hits, so B-class crossings don't read as layout defects.
