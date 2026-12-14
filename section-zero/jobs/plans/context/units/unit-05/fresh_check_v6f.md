# Fresh independent check — unit-05-storyboard-v6f.pdf
Checked: 2026-12-14 01:53 EST · checker: fresh subagent, read-only (PDF and build inputs untouched)

**sha256** 260bd1fbde005fc0afc23df6bf90be65126d304e1794504d4fdfae033ac05d1c = expected · 17,580,130 bytes · 31 pages (v6e also 31, same A4 landscape size)

## 1. Page-image diff vs v6e (pdftoppm -r 60, header band = top 110/2480 of height)
- Header band differs on all 31 pages (v6e→v6f), as intended.
- Body differs only on: p1 (bbox 29,60–558,473), p25 (29,80–618,391), p29 (205,293–589,303 = F7 line), p30 (29,161–626,314 = F14/F16/H3).
- p28 body identical (no reworded flag sits on p28; allowed set anyway).
- Pages 2–24, 26, 27, 31: body pixel-identical. **0 OFF.**

## 2. Text sources (digit-13 count regex / "road" / "transformer", word, case-insensitive; JSON = string values)
| file | 13 | road | transformer |
|---|---|---|---|
| FLAGS_V5.md | 0 | 0 | 0 |
| VISUAL_NARRATION_v6f.md | 0 | 0 | 0 |
| v6fwork/narr_sections_only.md | 0 | 0 | 0 |
| v6fwork/transcript_page.md | 0 | 0 | 0 |
| consolidation_v6f.json | 0 | 0 | 0 |
| desc_v6f.json | 0 | 0 | 0 |
PDF pages are raster (no text layer; pdftotext empty), so visual inspection at 100 dpi of p1, 25, 28, 29, 30: no "13" count digit, no "road", no "transformer"; no clipping/overflow. Reworded sentences read correctly: p29 F7 "...so these must visibly be the same boats."; p30 F14 "as the rest of the arrow set eases to 60%", F16 "The full set of word tags crowds the frame" / "the other tags dim", H3 "(one wire per boat in the fan of arrows)"; p25 intro "carries the arrow-count digit any more" and B050 "each printed tip is one of our tips".
Observation (not OFF): p25 B049 paragraph spells the word "thirteen" twice ("The thirteen printed arrows", "so the thirteen arrows") — word, not digit, unchanged from v6e; flag to Ravi only if the rule is meant to cover the spelled word too. p28 table renders as raw markdown pipes — pre-existing, identical to v6e.

## 3. visual_gate.py --narration ... 88.5
pass True · score_in 88.5 → score_out 88.5 · panels_described 46/46 · missing_or_short [] · fails [] · visual_story_words 4317 · why_words 543.

## 4. Page 1
"Consolidated: 79%", "raw 88.5 · HARD CAP 79 until Hadi stamps the visual layer (L-465)", header "Unit 5 · v6f · status", "Changed in v6f" lists the v6f change first; bottom checklist ends at "✗ Hadi approval (0.0/1)" with ~45 px margin, nothing cut off.

## Verdict: **PASS** — OFF items: none
