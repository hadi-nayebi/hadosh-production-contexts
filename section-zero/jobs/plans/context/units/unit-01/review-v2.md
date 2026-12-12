# Unit 1 comic PDF v2 — different-worker review (Worker V, 2026-12-12)

Reviewed: `~/workspace/your_files/unit-01-comic-collage-v2-20261212.pdf`
(7 pages, 4,500,590 bytes, raster — `pdftotext` empty, so text checks are
visual + `build_pdf.py` panel data), previews `preview-v2/page-1..7.png`
(all read visually), evidence: `v2-measurements.md`,
`frame-comparison.md`, `dyslexic-typography-spec.md`,
`cloud-measurements-v1.md`, `frame-fixes-v2.md`, `transcript-beats.md`,
`review.md` (v1). Reviewer did not build v2. No rebuild/commit/HQ.

## Verdict: PASS (interim v2; OPEN items below remain owed, not waived)

All four v1 FAIL causes are addressed as far as existing frames allow:
MEANING gone from collage, arrow present (disclosed overlay), LLM honestly
absent + flagged (not faked), B009-hinge description CRT error fixed.
SFX sanction and live renders stay OPEN by design.

## Checks

### 1. MEANING absent — CONFIRMED 15/15 panels
No MEANING prop visible on collage pages 1–4 (read all 15 panels);
panel 1.3 crop (107,0,1045,528) shows book + NUMBERS + blank CRT, bottom
edge above the WORDS/MEANING row, no sliver. Panel text data in
`build_pdf.py` contains no MEANING balloon text (word appears only in
comments/description pages, where it is disclosed as excluded-by-crop,
source still containing it). Spoken "meaning?" in 1.3 balloon is transcript,
correct.

### 2. Words→numbers arrow — CONFIRMED present, direction correct
Panel 2.1: green curl arrow with black underlay, tail at open book,
head pointing up-right into "1, 2, 3…". Clearly visible at preview scale.
Minor OFF: tail sits on the book, not on the WORDS prop (bottom-left), so
origin reads book→numbers rather than WORDS→numbers; head slightly covers
the "1,". Disclosed code-drawn overlay in frame-comparison + description
p.5 + OPEN p.7; retire on t~10.4s live render. Not passed off as frame.

### 3. Clouds smaller / alpha — CONFIRMED, measurements plausible
Spot-recomputed table arithmetic (1.1 18.8%, 1.4 29.4%, 2.3 11.9%,
4.3 16.2%) — exact. Median 18.9% / max 29.4% vs v1 37.2% / 53.1% matches
previews: picture now dominant, tabletop props visible in every panel.
Alpha 0.90: code `CLOUD_ALPHA=230`, cream #FFF8E7, outline/text opaque.
Visually transparency is subtle (faint shelving through some clouds) —
exactly "a little shows through"; words fully legible, background never
competes. Note deviation: typography spec §7/QA asked alpha ≥0.96;
0.90 follows Hadi's transparency ask + STANDARDS alpha≥0.9 floor and is
disclosed on p.6. Acceptable, but spec and build now disagree on paper.

### 4. Dyslexic typography vs spec — CONFIRMED with minor OFFs
- Handwriting fonts: Patrick Hand / Kalam / Comic Neue visibly mixed per
  word; repeated letters differ (hand-switch + per-glyph jitter ±2.5°,
  size 0.94–1.06×, baseline clamp in code). Variation reads as handwriting,
  **not chaotic, not uniform** — word shapes intact in all 15 clouds.
- Keywords bigger/bold: Kalam Bold 1.28–1.38×B, 1–3/cloud, instantly
  scannable (words, English, numbers, computer, trouble, Google…).
  Minor OFF: 3.3 has 3 keywords/11 words = 27% > spec ≤25%.
- Small italic parts: Comic Neue Italic function words, floor 46px,
  runs ≤4 — visible hierarchy without illegibility.
- Spacing/line height/alignment: tracking 0.03–0.05em, word spacing
  0.32–0.38em, line height 1.5, left-ragged, no justified/centred lines
  in previews. A few word gaps look wide ("wondered  how") but inside spec.
- Limits: words/cloud 4–15 (hard max 15 met; 1.4=15 and 2.4=14 exceed
  6–12 target; short split clouds 4–5 below target — both justified by
  exact-transcript splits); lines 2–3 ≤4; B 54–56px; smallest word ≥46px.

### 5. Transcript exactness — CONFIRMED 15/15
Balloon wording read off previews + panel data vs `transcript-beats.md`:
B001 split 1.1–1.3, B003 split 2.1–2.2, B007 split 3.2–3.4, B008 split
4.1–4.2 all concatenate exactly, order preserved, punctuation exact
(incl. "English," comma, "meaning?", "begin?"). B006/B007 use final/live
wording, variants flagged OPEN. No labels/page/unit/beat text on collage
pages. SFX minimal: DRAW! (2.3), FORK! (2.4), CLEAR! (4.2) only;
DROP!/FLY! removed. Minor OFF: B008 split "…will be one / of our tools…"
breaks mid-phrase awkwardly across panels.

### 6. Panels vs source frames — CONFIRMED, no deception
Crops/swaps disclosed per panel in frame-comparison v2 table and match
previews (1.2 WORDS legible, 1.4 ENGLISH front-row legible settled not
flying, 2.3 squiggle+pencil visible, 3.4 TRANSFORMER+Google visible).
No paint-over; only drawn element is the disclosed 2.1 arrow. LLM not
faked: CRT blank in 1.1–1.4/2.1–2.4, honestly flagged. Minor OFF: 2.4
fork diagram on card is small/faint at panel scale (FORK! burst carries
it); 4.1 pre-clearing tableau still shows full props under "picture/tools"
text before 4.2 cleared table — sequence readable but not literal.

### 7. Description pages (5–7) — CONFIRMED honest
OPEN items all present p.7: Ravi live renders t~2.0/3.5/10.4s, MEANING
clean frame, arrow retire, boundary (B009 hinge, tray in B008), SFX
sanction, chapter-span times, B006/B007 variants/no clean B007 take.
None silently resolved. Measurements + research cites on p.6 (BDA 2018,
WCAG 1.4.3/1.4.6, STANDARDS alpha/cap/clutter, comic-lettering norm,
dyslexia-font evidence); per-beat source cites p.5–6; hinge row now
correctly "no CRT in frame".

## Counts
- Panels transcript-exact: 15/15 CONFIRMED, 0 OFF
- Panels MEANING-free: 15/15 CONFIRMED, 0 OFF
- Clouds ≤30% hard max: 15/15; ≤25% typical: 11/15 (1.4 29.4%, 2.4 27.0%,
  3.2 26.6%, 3.3 26.0% over typical, under hard max)
- Arrow: 1/1 present, direction correct (origin minor OFF)
- SFX: 3 total, ≤1/panel; labels on collage: 0

## Defects ranked
Must-fix: **none** for interim v2.
Minor (fix opportunistically): 2.1 arrow tail → WORDS prop + un-cover "1,";
B008 split point ("one of our tools" together); 3.3 keyword share;
2.4 fork legibility; reconcile spec §7 alpha ≥0.96 vs built 0.90 in spec.
Open-owed (already flagged in PDF): Ravi live renders (LLM t~2.0s, clean
B001 t~3.5s, real arrow t~10.4s), boundary ruling, SFX sanction ruling,
speech-anchored times, B006/B007 variant ruling.

PASS requires no re-review unless panels change; live-render swaps should
be re-checked panel-by-panel when they land.
