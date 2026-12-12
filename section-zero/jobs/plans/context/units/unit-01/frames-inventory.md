# Unit 1 (B001–B008 + B009 entry) — existing frames inventory

Date: 2026-12-12. Read-only inventory + extraction. No invented frames.

## Headline

**Every Unit 1 beat HAS existing full-frame stills.** Best source is not an mp4
(oned contains **0 mp4s** — it is a layered-webp HTML player: `index.html` +
`timeline.json`, 1280×720 @30fps, 120.467s, B001–B020) but the illustrated
beat PDF in the same package:

- Source: `~/workspace/section-zero/assets-intake/oned/beat-pdfs/Opening-Sentences-01-to-08.pdf`
  (83 pp). Each sentence's "Picture and transition" page (pp. 2, 12, 21, 31, 40, 50, 60, 72)
  embeds 3 full frames: Entry / Middle / Handoff, native **1152×648 JPEG**.
- Extracted losslessly-as-stored (pdfimages → PNG) to
  `~/workspace/section-zero/unit01-pdf/frames/` — 24 frames, all 1152×648, ~0.95 MB each.
- Plus B009 entry at native **1280×720** from
  `oned/beat-pdfs/Beat-09-One-Number.pdf` p.2 → `frames/b009-entry-35.30s-lets-try.png`.
- Clock: `oned/timeline.json` chapters sentence-01…08 = frames 0–1058 (0–35.30s);
  beat-09 starts frame 1059 / 35.30s ("Let's try the simplest thing…").
- All frames visually verified (contact sheets of all 8 picture pages + all 8 middles).

## Per beat (best 1–3; all in `~/workspace/section-zero/unit01-pdf/frames/`, 1152×648 unless noted)

### B001 — "Have you ever wondered how a language model turns words into numbers without losing their meaning?" (0.00–5.30s)
- `b001-entry-0.00s.png` — workshop wide: wooden table, book left, teal-screen CRT right, pottery shelves. Confidence: high.
- `b001-middle-2.63s.png` — book open left, green 3D **WORDS** risen above it, CRT teal right. High.
- `b001-handoff-5.27s.png` — WORDS + amber NUMBERS + MEANING settled on table front. High.
- Note vs brief: no "LLM" lettering visible on book in these stills; CRT wakes / lettering emerge per PDF p.1 notes.

### B002 — "Suppose I gave you every word in English and asked you to do one thing." (5.30–9.37s)
- `b002-entry-5.30s.png` — WORDS/NUMBERS/MEANING on table, open book, CRT. High.
- `b002-middle-7.33s.png` — green **ENGLISH** risen behind/above open book, WORDS foreground. High. (This is the "dictionary/English" element — it reads ENGLISH, not a dictionary object.)
- `b002-handoff-9.33s.png` — ENGLISH + WORDS settled. High.

### B003 — "Turn each word into numbers in such a way that a computer could understand what they mean." (9.37–14.57s)
- `b003-entry-9.37s.png` — ENGLISH/WORDS state inherited. High.
- `b003-middle-11.97s.png` — **words→numbers**: green WORDS front-left, amber extruded **1, 2, 3…** centre table, open book, CRT right. High — best single "assignment" frame.
- `b003-handoff-14.53s.png` — WORDS/MEANING foreground state before card. High.

### B004 — "Where would you begin?" (14.57–16.10s)
- `b004-entry-14.57s.png` — inherited table state. High.
- `b004-middle-15.33s.png` — blank white card + pencil now on table centre-right, WORDS + 1,2,3… + book + CRT. High.
- `b004-handoff-16.07s.png` — pencil tip at start of graphite stroke on card (PDF p.30). High.

### B005 — "At a few points, we will stop just where that idea runs into trouble." (16.10–19.60s)
- `b005-entry-16.10s.png` — card with single squiggle/path, pencil parked right. High.
- `b005-middle-17.83s.png` — squiggle + junction ring on card. High.
- `b005-handoff-19.57s.png` — **fork**: two dashed paths diverge on card. High — best fork frame.

### B006 — "See if you can find the next move before it appears on the screen." (19.60–23.33s)
- `b006-entry-19.60s.png` / `b006-middle-21.47s.png` — fork card held, WORDS/numbers/book/CRT unchanged. High.
- `b006-handoff-23.30s.png` — fork diagram resolving inside CRT glass (bright pip on upper route per PDF p.49). High.

### B007 — "Starting with what you already know about words and numbers, you can discover some of the reasoning behind the transformers that researchers at Google built." (23.33–30.67s)
- `b007-entry-23.33s.png` — fork card + CRT diagram. High.
- `b007-middle-27.00s.png` — white fork/path diagram clear on teal CRT, WORDS + 1,2,3… on table. High.
- `b007-handoff-30.63s.png` — **TRANSFORMER** title + **Google** on/above CRT, table props still present. High — best transformer-setup frame.

### B008 — "And the picture you develop here will be one of our tools throughout the rest of the series." (30.67–35.30s)
- `b008-entry-30.67s.png` — TRANSFORMER/Google state inherited. High.
- `b008-middle-32.97s.png` — **table cleared**: closed book left, CRT right, bare table centre. High — best "tool setup / cleared" frame.
- `b008-handoff-35.27s.png` — celadon tray settled centre table, closed book left, CRT right (hands into B009). High.

### B009 entry (Unit 1 endpoint phrase) — "Let's try the simplest thing." (35.30s–)
- `b009-entry-35.30s-lets-try.png` — **1280×720**, wide view, closed book, celadon tray, settled shadows (Beat-09 PDF p.2; text p.2 confirms entry composition). High.

## Layer assets in oned (for cut-outs/compositing, NOT full frames)
Base: `~/workspace/section-zero/assets-intake/oned/assets/`
- `room.webp` 1280×720 (workshop plate), `centered-workshop/wide.webp` 1280×720,
  `centered-workshop/contact.webp` 474×203, `direction/centered-workshop/Centered-Workshop-Comparison.jpg` 2608×845.
- CRT: `pc1.webp`/`pc29.webp` 297×211 (dark / woken), `crt-phosphor.webp`, `crt-bezel-spill.webp`,
  `crt-sweep-00…16.webp`, `crt-fork.webp` 106×44, `google-screen.webp` 117×49.
- Book: `book1.webp`, `book30…47.webp` 224×145 (opening poses); `tabletop-polish/book-rise-00…29.webp` (+shadows).
- Words/numbers: `words0…20.webp` 189×63, `numbers0…20.webp` 233×70, `meaning0/1/2/4/6/7/9/12/14…20.webp` 244×58,
  `english0…6.webp` 232×74, `amber-digits.webp` 1631×210, `tabletop-polish/words0…20.webp`, `tabletop-polish/numbers*.webp`.
- Card/pencil/fork: `card-poses.webp` 3080×74 (sprite strip), `pencil-poses.webp` 1656×53,
  `fork-upper.webp`/`fork-lower.webp` 63×36 (+sepia), `graphite-line.webp`, `junction-ring.webp`, `leaf-0…18.webp`.
- Transformer: `upright-transformer.webp` 988×104, `discovery-title-0…6.webp` 447×63,
  `direction/sentence-07-source/transformer0…6.png`.
- Tray: `celadon-tray-0…5.webp`, `stoneware-tray.webp`.
- Package totals: 1269 files (973 webp, 90 png, 92 json, 39 wav, 18 pdf, 8 blend, 0 mp4).
  Direction plans: `direction/beat-02…06/`, `direction/word-landings/`, `direction/tabletop-polish/`.

## Other local sources checked
- `~/workspace/imagine_media/` — 12 generated infographic webps (1920×1280 / 2240×1120 / 2048×1152).
  These are AI infographic drafts, **not video frames** — do not use as frame evidence.
  No `wide.webp`/`room.webp` there; those live in oned (above).
- `~/workspace/section-zero/assets-intake/glaze/{early,map}.mp4` (1280×720; 190.3s / 31.4s) —
  a different/later package (grid-map, Beats to 37); not needed, oned PDF frames are exact Unit 1.
  No ffmpeg extraction done (no mp4 in oned; PDF stills are the authoritative frames).
- `~/workspace/section-zero/unit1-0319/` etc. — HQ/arc/vision docs only, no frames.
- Shared `units/unit-01/` on GitHub: **skipped** per brief (>2-call budget; local evidence complete).

## Gaps (exact)
1. **No beat is missing a frame.** B001–B008 each have Entry/Middle/Handoff; B009 entry included.
2. Resolution cap: B001–B008 stills are 1152×648 (PDF-embedded JPEG), not native 1280×720.
   Native-res frames would require rendering the oned player (`export.py`, Chromium/Playwright) — not done.
3. No mid-motion instants in stills: words/numbers mid-drop, ENGLISH mid-flight in/out,
   book mid-open are represented only by layer-pose sprites (above), not full frames.
4. Brief-vs-film deltas to not invent: no visible "LLM" book lettering, no dictionary object
   (element is the word ENGLISH), numbers are amber 1,2,3… (not white) in oned frames.
