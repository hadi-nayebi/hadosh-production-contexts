# Dyslexic-friendly typography spec — Unit 1 comic speech clouds (PDF v2)

Worker R research, 2026-12-12. For the builder of `build_pdf.py` v2. This file
changes no PDF and no build script.

## 0. Authority order (read first)

1. **Hadi's criteria (2026-12-12 12:50 EST) win**: handwriting look; letters in
   multiple versions; word size/font not uniform; alphabet/letters and word
   sizes not repetitive; keywords bigger or bolded; other parts
   italic/thinner/smaller.
2. Research/BDA guidance sets the **guardrails inside which that variation
   happens** (spacing, contrast, floors, caps on jitter) so variation reads as
   handwriting, not noise.
3. Where research conflicts with Hadi, the conflict is flagged (§8) and Hadi's
   instruction is implemented with mitigations, not silently dropped.

Current v1 state being replaced (from `build_pdf.py`): DejaVu Sans Bold only,
one uniform size per cloud (fs 42–72 on a 2600×1463 page), centred lines,
line height 1.22×fs, pure-white cloud, near-black ink. Every one of those
except the ink darkness changes below.

## 1. Font candidates

### 1.1 What is actually on this system (checked `fc-list`, 2026-12-12)

**No handwriting/comic/dyslexia font is installed.** None of Comic Neue,
Patrick Hand, Caveat, Kalam, Architects Daughter, OpenDyslexic, Lexend, or
Atkinson Hyperlegible is present. Installed Latin families are essentially
DejaVu Sans/Serif/Mono, Liberation Sans/Serif/Mono, and a large Noto set
(1,527 families total, overwhelmingly Noto scripts). Workspace fonts:
only `section-zero/assets-intake/glaze/fonts/NotoSans-{Regular,Bold}.ttf`.
**reportlab is not installed**; PIL is the rendering path (as in v1).

So v2 must vendor OFL font files into `unit01-pdf/fonts/` (with licence
files kept beside them) or fall back to §1.3. Do not assume a system font.

### 1.2 Recommended download set (all SIL OFL 1.1, commercial use allowed)

| Role | Font | Why | Weights needed | Caution |
|---|---|---|---|---|
| **Primary hand** (most words) | **Patrick Hand** | Upright printed handwriting (not joined script), even spacing, full sentence stays effortless; based on designer's own hand | Regular only → fake bold via PIL `stroke_width` | Single weight; no true italic (shear it, §4) |
| **Keyword / second hand** | **Kalam** | Marker-like hand, leans slightly, has a real **Bold** for keywords; visibly different letterforms from Patrick Hand → repeated letters/words can switch hand | Regular + Bold | Slightly informal; use for keywords + alternate-version letters, not whole clouds |
| **Third hand / italic source** | **Comic Neue** | Cleaned-up Comic Sans personality; BDA explicitly lists Comic Sans as acceptable sans; family includes Bold and Italic cuts → real italic for the smaller parts | Regular, Bold, Italic | Most "comic", least "handwriting"; keep share low |
| Accent only, optional | Caveat | True contextual alternates (repeated letters genuinely differ), loose pen hand | Bold only if used | **Script/joined feel + thin strokes: hardest to decode, avoid for transcript body.** At most 1–2 SFX/annotation words |
| Not recommended here | Architects Daughter | Pencil hand, all-caps flavour | — | Caps-heavy look fights sentence case (§5) |
| Not recommended as default | OpenDyslexic | Specialist dyslexia font | — | Controlled studies/meta-analysis find no reliable reading-speed/accuracy benefit over ordinary fonts; spacing helps more than letter shapes. Also not a handwriting look, so it fails Hadi's brief anyway |
| Fallback sans (non-cloud text only) | Lexend / Atkinson Hyperlegible | Designed for fluency / unambiguous letterforms (I/l/1, b/d distinct) | Regular + Bold | Not handwriting; reserve for description-table pages, not clouds |

Licence/character evidence for Patrick Hand, Kalam, Caveat, Comic Neue
(OFL 1.1) and Caveat's alternate-letter behaviour:
https://www.weirdfonts.com/handwritten-font-generator/ ·
https://creativeaspirant.com/tools/doodle-font-generator ·
https://dafontonline.com/best-handwriting-font-you-can-download-free/
Comic-Sans-alternative comparison (Patrick Hand = genuine handwriting,
Caveat = sketchy/tiring at small sizes, Atkinson = legibility-first):
https://thatpainter.com/comic-sans-alternatives-fonts-you-should-try/

**Mixing rule (implements "multiple versions of letters"):** each cloud draws
~70% of words in Patrick Hand, ~20% in Kalam, ~10% in Comic Neue, assigned
per word by deterministic seed (§4.3). A word never mixes hands mid-word
except the alternate-letter rule in §4.2. Keywords are Kalam Bold (or Patrick
Hand + stroke) regardless of the word's assigned hand.

### 1.3 If downloading is impossible (fallback, degraded)

DejaVu Sans + Liberation Sans are the only local options with bold+italic.
Use Liberation Sans Italic for the small parts, DejaVu Sans Bold for
keywords, and apply the full jitter system (§4) — jitter carries the
handwriting feel when the letterforms cannot. Flag the PDF as fallback-font
in its review note; do not present it as meeting Hadi's handwriting criterion.

## 2. Size system (2600×1463 page, PIL pixels)

Base size `B` per cloud, chosen by word count (§6), then per-word multipliers.
Variation is **per word first, per letter second** — words visibly differ,
letters only breathe.

| Token class | Size multiplier | Weight/style | Share of cloud |
|---|---|---|---|
| Keyword | **1.28–1.45 × B** | Bold (Kalam Bold, or stroke_width 2) | 1–3 words, ≤25% of words |
| Normal word | **0.94–1.10 × B** (seeded, no two adjacent words within 0.02 of each other) | Regular hand | remainder |
| Small part (function/connective words: *a, the, of, to, and, that, it, you* in unstressed position) | **0.82–0.90 × B** | Italic (Comic Neue Italic or sheared hand), no stroke, same ink colour | runs of ≤4 words, never a whole line |
| SFX word | 1.1–1.3 × B | Bold hand, colour allowed | ≤1 per panel |

Hard floors/caps, whatever the multipliers say:

- `B` between **54 and 64 px**; B007-class long text splits into more clouds
  (§6) instead of shrinking B. **Never B = 42 again.**
- Smallest rendered word ≥ **46 px**; smallest single glyph ≥ 44 px.
- Largest keyword ≤ **88 px** (keeps cloud height sane).
- Sentence case exactly as transcript. **No all-caps transcript** (BDA:
  avoid continuous capitals; word shape is lost). SFX words are the only caps.

Why these numbers: BDA floor is 12–14 pt print / 16–19 px screen as a
*minimum*, with larger on request; screen research suggests 18–22 pt optimal.
A zoomable PDF page shown on a phone is closer to the screen case, and Hadi
reads it as the primary reader, so v2 sits well above the BDA floor and
protects the small parts with an absolute floor instead of a ratio alone.

## 3. Spacing, alignment, line height

| Property | Spec | Source / note |
|---|---|---|
| Letter tracking | **+0.03 to +0.06 em** added advance per glyph (seeded per word, constant within word) | BDA: larger inter-letter spacing improves readability, "ideally around 35% of the average letter width", excessive spacing hurts. 0.03–0.06 em is the practical, non-word-breaking end of that guidance for hand fonts whose sidebearings are already loose; WCAG 1.4.12 requires surviving 0.12 em letter spacing, so this is safely inside |
| Word spacing | **0.32–0.40 em** (of B), seeded ±0.03 em per gap | BDA: inter-word ≥ 3.5× inter-letter spacing. 0.35 em word vs ~0.05 em letter = 7×, compliant with margin |
| Line height | **1.45–1.55 × largest fs on the line** (use 1.5 default) | BDA: 1.5/150% preferable. Replaces v1's 1.22, which is the single most dyslexia-hostile number in v1 |
| Alignment | **Left-aligned, ragged right**, common left edge per cloud (+0–8 px seeded indent per line for hand feel) | BDA: left align, no justification. ⚠ Conflicts with comic convention (centred diamond text in balloons) — dyslexia guidance + Hadi-as-reader wins; the cloud shape still centres on the panel |
| Line length | **28–38 characters, 4–6 words per line** | BDA 60–70 chars is for full-page text; caption practice (local LEGIBILITY L5) caps 42 chars/line. Clouds are narrower than both: 28–38 keeps return-sweep short |
| Lines per cloud | **≤4** (target 2–3) | §6 |
| Hyphenation | Never split a word across lines | Comic lettering + readability agree |

## 4. Per-letter variation technique (PIL-implementable)

Render **each glyph to its own transparent tile**, transform, composite.
Two-pass layout: (1) tokenise → assign class/hand/size per word → wrap by
measured widths; (2) place glyphs with jitter inside the wrapped lines.

### 4.1 Jitter caps (variation yes, illegibility no)

| Transform | Range | Notes |
|---|---|---|
| Glyph rotation | **±2.5°** | Seeded per glyph; keywords ±1.5° (stability = importance) |
| Baseline offset | **±0.045 em** (≈ ±2.5 px at B=56) | Per glyph; adjacent glyphs must not both hit opposite extremes (clamp delta ≤0.06 em) |
| Glyph size jitter | **0.94–1.06 ×** word size | Integer px sizes via `ImageFont.truetype(path, size)` per glyph |
| Horizontal scale | **0.96–1.04** | Tile resize; keeps letters from looking stamped |
| Word-level rotation | **±1.2°** additional, whole word | Applied as a slope across the word's glyphs, not a second tile rotation |
| Italic shear (small parts, if no true italic cut) | **−8° to −12°** affine shear | PIL `Image.transform(..., AFFINE, ...)` on the word tile |

Advance width per glyph = `font.getlength(ch)` at that glyph's size +
tracking (§3). Never let jitter reduce the gap between adjacent glyph ink
below **2 px**; if it would, drop that glyph's rotation to 0.

### 4.2 Multiple versions of the same letter

PIL/FreeType does **not** apply OpenType contextual alternates (`calt`)
automatically, so Caveat-style built-in alternates will not fire on their
own. Implement alternates manually:

1. **Hand-switching:** track letters already seen in the cloud. When a letter
   repeats, with probability ~0.5 render that one glyph in the *other* hand
   (Patrick ↔ Kalam) at the same nominal size. Cap: ≤2 hand-switched glyphs
   per word, never the first letter of a keyword.
2. **Jitter uniqueness:** seeded jitter (§4.3) already guarantees no two
   instances of a letter share size+rotation+baseline. Verify in QA (§9):
   pick a repeated letter (e.g. the *o*s in "words into numbers") and confirm
   visibly different instances.
3. Do not use fake alternates that change letter identity (no mirrored or
   case-swapped glyphs; b/d, p/q, I/l/1 must stay unambiguous — check the
   chosen hands render them distinctly at 46 px before building).

### 4.3 Determinism

Seed = `hash((cloud_id, word_index, glyph_index))` via `random.Random(seed)`.
Same input → same PDF, diffable across builds. No global RNG.

### 4.4 Fake bold / thinner

- Patrick Hand keyword: `stroke_width=2, stroke_fill=ink` at keyword size
  (stroke 1 if B < 56). Kalam Bold preferred where available — real bold
  beats stroked regular.
- "Thinner" small parts: regular weight, no stroke, italic — **same ink
  colour**. Thinness comes from weight+size+slant, never from greying the
  ink (contrast, §7). Research also warns against light weights; the 46 px
  floor + full-strength ink is the mitigation.

## 5. Keyword emphasis rules

- **1–3 keywords per cloud**, ≤25% of its words. Choose concept-carrying
  nouns/verbs (*language model, words, numbers, meaning, computer, trouble,
  tools*…), marked in the panel data as explicit markup (e.g. `**words**` in
  the text string, parsed by the builder) — never auto-guessed by word length.
- Emphasis = **size + weight together** (§2). Not colour alone, not caps,
  not underline (BDA: bold for emphasis; avoid underlining/italics as the
  emphasis device — here italics are demoted to the *small* parts per Hadi).
- A keyword is never italic, never small, never hand-switched on its first
  letter, and gets the reduced jitter caps (§4.1).
- If a cloud needs >3 keywords to make sense, it is two clouds (§6).

## 6. Cloud size / word-count limits

Comic-lettering convention: ~25 words/balloon, ~50/panel (Dark Horse script
guide). Dyslexia guidance pulls well below that; Hadi's clouds are transcript
for one reader, not dialogue for print. Spec:

| Limit | Value |
|---|---|
| Words per cloud | **Target 6–12, hard max 15** |
| Lines per cloud | ≤4, target 2–3 |
| Chars per line | 28–38 |
| Cloud width | ≤ 1,180 px (≤45% of page width); text inset ≥36 px sides, ≥28 px top/bottom |
| Cloud height | lines × 1.5 × max-fs + 56 px padding; if > 520 px, split the cloud |
| Clouds per panel | ≤2, reading order top-left → bottom-right, tails never cross |

Consequences for current Unit 1 text (builder action, not done here):
B007 (31 words, v1 fs=42) → **3 clouds**; B003 (18 words) → 2 clouds;
B002 (14 words) → 1 cloud only if B ≥ 56 fits 4 lines, else 2; B001 already
split across 3 panels — keep. Split at clause boundaries, keep exact
transcript wording and order.

## 7. Background, ink, contrast

| Property | Spec |
|---|---|
| Cloud fill | Cream **#FFF8E7**, alpha **0.96–1.00** (effectively solid) |
| Ink | Warm near-black **#1A1712**, alpha 1.0, all classes incl. small parts |
| Contrast target | **≥7:1** (WCAG AAA 1.4.6); hard floor 4.5:1 (AA 1.4.3). #1A1712 on #FFF8E7 is 16.9:1 (computed, WCAG luminance formula) — passes with wide margin even if alpha 0.96 lets a dark frame bleed through |
| Cloud edge | Ink outline ≥5 px; edge vs underlying frame ≥3:1 (WCAG 1.4.11 non-text) — the dark outline on any frame satisfies this |
| Padding | ≥36 px horizontal, ≥28 px vertical between text and cloud edge (≈0.5 em / 0.35 cap local rule, scaled) |

Rationale: BDA — dark (not black) text on light (not white) background,
cream/soft pastel preferred, pure white "can appear too dazzling". Local
STANDARDS §6 / LEGIBILITY L2 — solid backing alpha ≥0.9, contrast floor
4.5:1, target 7:1, plaque edge ≥3:1. WCAG 1.4.3: 4.5:1 normal text, 3:1
large text (≥18 pt, or 14 pt bold) — v2 treats 4.5:1 as floor for *all*
cloud text including keywords, 7:1 as target, and never rounds a ratio up.

## 8. Research conflicts with Hadi's criteria (flagged, Hadi wins)

| Hadi criterion | Research position | Resolution in this spec |
|---|---|---|
| Some parts **italic** | BDA: "Avoid underlining and italics", use bold. Rello & Baeza-Yates eye-tracking: italic worsened dyslexic reading performance; upright/roman better | Italics kept **only** for short small-part runs (≤4 words, function words), never keywords/lines/clouds; shear capped −12°; size floor 46 px |
| Some parts **thinner/smaller** | Avoid thin/light weights, especially small; bigger text helps (BDA 12–14 pt min, screen 18–22 pt optimal) | Small parts floored at 46 px (≈ well above BDA screen minimum at page scale), full-strength ink, thin = weight contrast vs bold keywords, not light type |
| **Handwriting** look, non-repetitive letters | BDA: plain sans (Arial, Comic Sans…), avoid decorative/script; specialist dyslexia fonts show no reliable benefit — spacing, not letterforms, drives gains | Upright *printed* hands (Patrick/Kalam), no joined script for body; all BDA spacing/contrast/alignment guardrails kept; jitter capped (§4.1) so variation never breaks word shape |
| Word sizes **not uniform** | Uniform size assumed by all guides; headings ≥20% larger is the only sanctioned variation | Variation banded (§2): normals 0.94–1.10×, keywords 1.28–1.45× (≈ BDA heading step and beyond), smalls 0.82–0.90× — hierarchy stays readable at a glance |
| (Comic convention) centred balloon text, all caps | BDA: left-align, sentence case | Left/ragged + sentence case (§3, §2); comic look carried by cloud shape, tails, SFX |

## 9. Builder QA checklist (v2 acceptance)

- [ ] Fonts vendored in `unit01-pdf/fonts/` with OFL licence files; no
      reliance on system fonts; fallback (§1.3) only if download blocked,
      and labelled as such.
- [ ] Every cloud: 6–15 words, ≤4 lines, 28–38 chars/line, B 54–64,
      min word ≥46 px, 1–3 keywords at 1.28–1.45×B bold.
- [ ] Line height 1.5×, tracking 0.03–0.06 em, word spacing 0.32–0.40 em,
      left-aligned ragged right.
- [ ] Repeated-letter check: same letter in one cloud visibly differs
      (hand-switch and/or jitter); no two adjacent normal words same size.
- [ ] b/d, p/q, I/l/1 distinct at minimum size; no glyph ink gaps <2 px;
      descenders clear the line below at 1.5 line height.
- [ ] Cream cloud alpha ≥0.96, ink #1A1712, contrast ≥7:1 measured
      ink-vs-cloud; outline ≥5 px.
- [ ] Deterministic: rebuild produces identical pages (seeded RNG).
- [ ] Contact-sheet proof at phone width (412 px) + 100% crop of one cloud
      sent for Hadi's eye before calling v2 done — he is the reader this
      spec serves; his read beats every number above.

## 10. Sources

- British Dyslexia Association, *Dyslexia Style Guide 2018* (sans incl.
  Comic Sans; 12–14 pt; letter spacing ~35% avg letter width; word spacing
  ≥3.5× letter; line spacing 1.5; left align; 60–70 chars; avoid italics/
  underline/caps; bold emphasis; dark-not-black on cream-not-white):
  https://www.southampton.ac.uk/assets/imported/transforms/content-block/UsefulDownloads_Download/DA62E5F6B89A4CD6850C0CFF03863F98/Dyslexia_Style_Guide_2018-final.pdf
- Typography-guidelines synthesis (BDA 2023, Rello et al. screen size
  18–22 pt, OpenDyslexic/Dyslexie study results — spacing, not letterforms):
  https://github.com/dmz94/decant/blob/HEAD/docs/research-typography-guidelines.md
- Dyslexia-font evidence review (2026 meta-analysis: no reliable benefit;
  Rello & Baeza-Yates: roman better, italic worse; practical spec):
  https://eaa-navigator.com/blog/dyslexia-friendly-fonts-evidence-typography
- Readable-fonts research summary (spacing > shapes; upright; x-height):
  https://cofonts.com/blog/most-readable-fonts/
- WCAG 1.4.3 Contrast (Minimum), W3C (4.5:1; large text 3:1; no rounding):
  https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html
- Comic lettering conventions (~25 words/balloon, ~50/panel, Dark Horse):
  https://authorwings.com/guides/comic-book-lettering/ ·
  https://scenenook.com/comic-script-format/
- Handwriting-font licences/character (Patrick Hand, Kalam, Caveat,
  Comic Neue — SIL OFL 1.1; Caveat alternates):
  https://www.weirdfonts.com/handwritten-font-generator/ ·
  https://creativeaspirant.com/tools/doodle-font-generator ·
  https://dafontonline.com/best-handwriting-font-you-can-download-free/ ·
  https://thatpainter.com/comic-sans-alternatives-fonts-you-should-try/
- Local: `section-zero/task0505mine/src/LEGIBILITY.md` (L2 contrast
  4.5 floor/7 target, alpha ≥0.9 backing; L5 ≤42 chars/line) and
  `section-zero/sz-jobs/section-zero/jobs/STANDARDS.md` §6 (same contrast
  numbers, plaque edge ≥3:1, padding ≥0.35 cap).
