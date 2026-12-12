# LETTERING_STANDARD.md — balloon lettering for every unit PDF

Applies to all prose inside comic artwork (balloons, captions) in every unit PDF. Set by Hadi 2026-12-12 13:49: use Noema's handwritten, dyslexia-friendly lettering, toned down so it stays recognisable but not exaggerated.
Method source: Noema, `unit-01/build_pdf.py` + `unit-01/dyslexic-typography-spec.md` (muse/sz-jobs 6235f899). Reference code: `unit-01/lettering.py` (Ravi v4 build).

## Hands (OFL fonts vendored in `unit-01/fonts/`, licences beside them)
- Main hand: **Patrick Hand Regular** for most words.
- Keywords: **Kalam Bold**, 1–2 per balloon only, about **1.15×** the main size (not 1.3× or more).
- Function words (a, the, you, to, in, of, that…): Patrick Hand at about **0.92×**. Never smaller than 0.9× the main size, never under 10 pt (42 px at 300 dpi). **No italics.**
- Hand-switching (Kalam Regular for a repeated letter): rare, at most 10% of a balloon's letters.

## Jitter (seeded from the balloon text, so rebuilds are identical)
- Glyph rotation ≤ 1.5°. Baseline jitter ≤ 2% of the size. Size jitter ±3%.

## Text and colour
- Sentence case, exact transcript words placed by code, never AI-lettered. Linked balloons continue with "…".
- Dark brown-black ink (38, 28, 20) on a cream cloud (255, 248, 231) at ≥ 0.90 opacity (we use 0.92), thin ink outline.
- Line height 1.4–1.5 (we use 1.45). Left-ragged, never justified. Letter spacing about +0.04 em, word gap about 0.4 em.
- Contrast ≥ 7:1 target, 4.5:1 floor (WCAG 1.4.6 / 1.4.3, from Noema's spec). Main size about 12 pt at print (50 px at 300 dpi).

## Placement (unchanged checks, all enforced in code)
- At most 2 balloons per panel; reading order left to right, the second may step down.
- Balloons only on still background, never over a keep-out box (props, on-screen words).
- Balloons together cover at most 20% of the panel; at most 20 words per balloon (Noema's spec cites about 25 as the upper limit for comic balloons; we keep 20).

## Sources
- British Dyslexia Association, Dyslexia Style Guide 2018 (sans/hand-like letters, spacing, 1.5 line height, left aligned, bold for emphasis, avoid italics and capitals blocks, dark-on-cream) — via Noema's `dyslexic-typography-spec.md`.
- WCAG 2.1 SC 1.4.3 / 1.4.6 contrast.
- Draw Comics Academy, speech balloons and lettering (reading order, staggering) — via PANEL_SPEC.md.
