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
