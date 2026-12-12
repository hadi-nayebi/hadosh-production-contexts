# Unit 1 comic-collage — frame comparison (evidence table)

Built 2026-12-12 by `build_pdf.py` (PIL; reportlab not installed) →
`unit-01-comic-collage.pdf`, 5 pages (3 collage + 2 written-description),
16:9 landscape (936 × 526.68 pt), 3,506,985 bytes.
Panels are real oned beat-PDF stills only, undistorted (16:9), thick ink
borders, slight rotations (±0.7°). Collage text = transcript wording only,
in white cloud balloons; SFX words DROP/FLY/DRAW/FORK/CLEAR are the only
other collage text. No titles, unit/page/beat labels, or captions on
collage pages. Transcript/effects/cites per `transcript-beats.md`;
frame provenance per `frames-inventory.md`.

| panel (page.position) | beat | source frame path | source time | transcript line (balloon) | effect shown | match notes |
|---|---|---|---|---|---|---|
| 1.1 top-left | B001 entry | `frames/b001-entry-0.00s.png` | 0.00s | "Have you ever wondered how a language model" (B001 line, part 1 of 3) | workshop before reveal: closed book left, blank teal CRT right | Matches entry state; no text props yet. Balloon covers upper shelves only. |
| 1.2 top-right | B001 middle | `frames/b001-middle-2.63s.png` | 2.63s | "turns words into numbers" (part 2 of 3) | book open, green WORDS risen above it | WORDS visible small behind book; NUMBERS not yet landed in this still — landing shown next panel. |
| 1.3 bottom-left | B001 handoff | `frames/b001-handoff-5.27s.png` | 5.27s | "without losing their meaning?" (part 3 of 3) + SFX DROP! | WORDS + NUMBERS settled on table front | ⚠ Still also shows a MEANING prop settled on table, contradicting beat-file "no MEANING prop in B001" note — kept as real frame, flagged OPEN in PDF. |
| 1.4 bottom-right | B002 middle | `frames/b002-middle-7.33s.png` | 7.33s | "Suppose I gave you every word in English, and asked you to do one thing." + SFX FLY! | ENGLISH risen behind/above open book, WORDS foreground | ENGLISH legible above book; mid-flight/rebound not in stills (Entry/Middle/Handoff instants only). |
| 2.1 top-left | B003 middle | `frames/b003-middle-11.97s.png` | 11.97s | "Turn each word into numbers in such a way that a computer could understand what they mean." | WORDS front-left → amber "1, 2, 3…" centre table, open book, CRT right | Best words→numbers frame; transient curl arrow already faded by this instant (not visible). |
| 2.2 top-right | B004 middle | `frames/b004-middle-15.33s.png` | 15.33s | "Where would you begin?" + SFX DRAW! | blank card + pencil on table centre-right | Card/pencil visible but small at panel scale; squiggle completes by handoff still (not used). |
| 2.3 bottom-left | B005 handoff | `frames/b005-handoff-19.57s.png` | 19.57s | "At a few points, we will stop just where that idea runs into trouble." + SFX FORK! | two dashed fork paths diverge on card | Fork legible on card at full PDF resolution; small in thumbnail. |
| 2.4 bottom-right | B006 handoff | `frames/b006-handoff-23.30s.png` | 23.30s | "Before the answer appears, try to find the next move." (final/live wording) | fork diagram resolving inside CRT glass; tabletop fork still visible | ⚠ Wording variant: oned package line differs — flagged OPEN in PDF. CRT fork visible. |
| 3.1 top-left | B007 handoff | `frames/b007-handoff-30.63s.png` | 30.63s | "Starting with what you already know about words and numbers, you can discover some of the reasoning behind the language model that researchers at Google built." (final wording) | TRANSFORMER sign on back table + Google on CRT, WORDS/1,2,3…/card on table | Sign + Google both visible below balloon. ⚠ oned/voice says "transformers" — flagged OPEN in PDF. Longest line, smallest balloon type (42px on 2600px page). |
| 3.2 top-right | B008 middle | `frames/b008-middle-32.97s.png` | 32.97s | "And the picture you develop here will be one of our tools throughout the rest of the series." + SFX CLEAR! | table cleared: closed book left, CRT right, bare centre | Clear contrast vs 3.1. Tray landing (35.43–35.75s) shown in hinge panel instead. |
| 3.3 bottom-centre | B009 entry (hinge) | `frames/b009-entry-35.30s-lets-try.png` | 35.30s | "Let's try the simplest thing." | closed book + celadon tray centre table, static wide before camera push | Hinge only: B009's opening sentence, not part of B008 — boundary flagged OPEN in PDF. 1280×720 source (others 1152×648). |

## Compromises / pending

- Panels pending Ravi live-player renders per r-107 A/B: v1 uses oned
  beat-PDF stills (1152×648; B009 1280×720), Entry/Middle/Handoff
  instants only — no mid-motion frames (drops/flights are shown by
  before/after panels + SFX words, not motion stills).
- B001 line split across its three panels (exact wording, concatenated);
  every other beat's line is one balloon.
- Balloons necessarily cover the upper shelves of each frame; tabletop
  props/effects were kept visible in every panel (checked in
  `preview/page-1.png` … `page-5.png`, rendered via pdftoppm -r 60).
- PDF pages are raster (PIL-rendered, JPEG q90 in PDF): text is not
  selectable. Source script `build_pdf.py` regenerates it deterministically.

## V2 (2026-12-12, Hadi 12:50 defects)

Built by `build_pdf.py` v2 → `unit-01-comic-collage.pdf` +
`~/workspace/your_files/unit-01-comic-collage-v2-20261212.pdf`, 7 pages
(4 collage + 3 written-description), 15 panels / 15 clouds. Previews in
`preview-v2/page-1.png` … `page-7.png`. Measurements: `v2-measurements.md`
(cloud median 18.9% of panel vs v1 37.2%, max 29.4% vs 53.1%; cream
#FFF8E7 alpha 0.90, outline/text opaque). Fonts vendored OFL in `fonts/`:
Patrick Hand, Kalam + Bold, Comic Neue + Bold/Italic.

| panel | frame / crop | cloud text | v2 notes |
|---|---|---|---|
| 1.1 B001a | `b001-entry-0.00s.png`, no crop | "Have you ever wondered how a language model" | keep |
| 1.2 B001b | `b001-middle-2.63s.png`, crop (192,162,1056,648) | "turns words into numbers" | zoom; WORDS legible; LLM still absent (blank CRT, OPEN live render t~2.0s, not drawn in) |
| 1.3 B001c | `b001-handoff-5.27s.png`, crop (107,0,1045,528) | "without losing their meaning?" | **MEANING absent** — excluded by crop edge above WORDS/MEANING row (source still contains it, disclosed); NUMBERS + book visible; DROP! removed |
| 1.4 B002 | `b002-handoff-9.33s.png` (swap), crop (192,162,1056,648) | full B002 line | ENGLISH front-row legible, reads settled; FLY! removed |
| 2.1 B003a | `b003-middle-11.97s.png`, crop (144,108,1104,648) | "Turn each word into numbers in such a way" | **words→numbers curl arrow present** as disclosed code-drawn overlay (green, WORDS/book → "1, 2, 3…", per frame-fixes-v2.md coords); no existing still shows the transient film arrow; retire on t~10.4s live render |
| 2.2 B003b | `b003-middle-11.97s.png`, no crop (same still reused, wider) | "that a computer could understand what they mean." | B003 split into 2 clouds/panels |
| 2.3 B004 | `b004-handoff-16.07s.png` (swap), crop (288,162,1152,648) | "Where would you begin?" + DRAW! | squiggle complete on card, pencil legible |
| 2.4 B005 | `b005-handoff-19.57s.png`, crop (288,162,1152,648) | full B005 line + FORK! | fork card enlarged |
| 3.1 B006 | `b006-handoff-23.30s.png`, no crop | full B006 line | keep; CRT fork visible |
| 3.2 B007a | `b007-entry-23.33s.png` | "Starting with what you already know about words and numbers," | B007 split 1/3 |
| 3.3 B007b | `b007-middle-27.00s.png` | "you can discover some of the reasoning behind the language model" | B007 split 2/3 |
| 3.4 B007c | `b007-handoff-30.63s.png` | "that researchers at Google built." | B007 split 3/3; TRANSFORMER + Google visible |
| 4.1 B008a | `b008-entry-30.67s.png` | "And the picture you develop here will be one" | B008 split 1/2; pre-clearing tableau |
| 4.2 B008b | `b008-middle-32.97s.png` | "of our tools throughout the rest of the series." + CLEAR! | B008 split 2/2; cleared table |
| 4.3 B009 hinge | `b009-entry-35.30s-lets-try.png` | "Let's try the simplest thing." | closed book left, celadon tray centre, static wide; no CRT in frame (description corrected) |

- Collage text = exact transcript (concatenation verified in builder data)
  + minimal SFX DRAW!/FORK!/CLEAR! only (sanction OPEN); no labels.
- OPEN: Ravi live renders t~2.0/3.5/10.4s, MEANING clean frame, arrow
  retire, boundary, SFX sanction, chapter-span times, wording variants —
  listed on description pages.
