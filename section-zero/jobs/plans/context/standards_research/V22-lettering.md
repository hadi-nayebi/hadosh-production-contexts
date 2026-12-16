# V22 / V43 lettering size: research → sourced range

Ravi, 2026-12-16, MAIN-1800v. Trigger: Hadi 17:59: "stop choosing arbitrary numbers, choose ranges based on studies… improve the context that we need around these standards numbers." Replaces the invented `label_min_px = 36` (FIX-1515b, 2026-12-15 15:15, no source).

## 1. The question was mixing two different things

V22 was written as a **video-frame label** size ("cap height px at 1080p"). PDF-LEGIBILITY applied the same number to **PDF unit pages**, after normalising the page *width* to 1080 (`caption_px*1080/render_width_px`). A 1920×1080 frame and an A4-landscape page normalised to 1080 px wide are different things. A 4-panel A4 page is viewed in a different way, and its lettering is a much smaller share of the width. Because of that mix-up, a pin of 36 failed every approved page by design. That fail was not a quality finding. So the standard is now split:

- **V22 `label_min_px`**: labels on the video frame (MG-LABEL). Unit: cap-height px on the 1920×1080 frame.
- **V43 `pdf_lettering_min_cap_px`** (new): lettering on the unit PDF page (PDF-LEGIBILITY). Unit: cap-height px with the page width normalised to 1080.

## 2. Sources

| # | Source | What it says (paraphrased) | URL |
|---|---|---|---|
| S1 | Legge & Bigelow 2011, "Does print size matter for reading?", J Vision 11(5):8 | Fluent reading holds across x-height 0.2°–2°. The critical print size (CPS) is about 0.2° x-height (12 arcmin), with individual values from 0.15° to 0.3°. Chung et al. 1998 give a mean of 0.17° (0.14–0.24°). | https://pmc.ncbi.nlm.nih.gov/articles/PMC3428264/ |
| S2 | Bababekova et al. 2011, Optom Vis Sci 88(7):795–7 | Smartphone viewing distance averages 36.2 cm for text messages (range 17.5–58 cm) and 32.2 cm for web pages. | https://pubmed.ncbi.nlm.nih.gov/21499163/ |
| S3 | Legge, digital reading / low vision review | Phone text at these distances sits at about 0.2–0.25° x-height, close to CPS. | https://pmc.ncbi.nlm.nih.gov/articles/PMC5726769/ |
| S4 | BBC Subtitle Guidelines v1.2.5 §9.2.1 (cited via secondary pages, because the primary bbc.github.io anchor returned 404 on 2026-12-16) | Subtitle line height should be 7–8% of the active video height for 16:9 (3.9–4.5% for 9:16). Players may scale subtitles down but not up. | https://makelyricvideo.com/guides/lyric-video-fonts · https://www.captioncraft.studio/guides/subtitle-guidelines · https://polytested.com/blog/best-subtitle-font-for-captions |
| S5 | capsai conversion table (applies BBC to 1920×1080) | Minimum: cap 44 / line 76 px (7%). Recommended: cap 50 / line 86 px (8%). Maximum: cap 63 / line 108 px (10%). | https://capsai.co/blogs/subtitle-font-size-for-reels-shorts-and-tiktok |
| S6 | Netflix Timed Text Style Guide | Gives no pixel value: text is sized so 42 characters fit across the frame. | (style guide, general) |
| S7 | Apple HIG Accessibility; Material 3 type scale | iOS body text 17 pt, minimum 11 pt. Material's smallest style is 11 sp. | https://developer.apple.com/design/human-interface-guidelines/accessibility |
| S8 | Comic print lettering norms | Dialogue is lettered at 6–8 pt on the 6.625 in trim; below 6 pt is unreadable at trim size. | https://www.comicory.com/blog/comic-book-lettering |
| S9 | WEBTOON creator guidance (single-column phone scroll) | Text is 12–30 px on an 800 px canvas, with dialogue around 22–28 px. | https://frametoon.com/en/blog/webtoon-fonts · https://bublate.com/guides/how-to-letter-a-webtoon |
| S10 | Hadi's own `context/units/LETTERING_STANDARD.md` (Hadi 2026-12-12 13:49) | Main size about 12 pt at print. Never under 10 pt (42 px at 300 dpi). Contrast at least 4.5:1. | repo file |
| S11 | scixa legibility note | Comfortable practice keeps 1.5–2× in reserve above CPS. | https://scixa.com/en/article/color-contrast-and-legibility-science-for-interface-text-beyond-the-benchmark |

## 3. Conversion math

Phone pixel geometry: a phone is about 1080 device px across a 65 mm wide screen, so 0.060 mm/px. At 36 cm (S2) that is **0.573 arcmin per px (0.00955°)**.

- CPS 0.2° (S1) = 12 arcmin ≈ **21 device px** of x-height. The individual CPS range of 0.15–0.3° gives 16–31 px.
- Acuity limit (a 20/20 letter is 5 arcmin) ≈ 9 device px.
- Conservative assumption: treat label cap height as equal to the x-height CPS. Caps are about 1.4× x-height, so real all-caps labels have more margin than this.

**Video frame (V22).** A 1920×1080 frame watched **fullscreen landscape** maps 1080 frame px to 1080 device px, so CPS = **21 px cap**. The same frame **embedded in a portrait phone** shows 1920 frame px across 1080 device px (×0.5625), so CPS = 21/0.5625 = **37 px cap**. The BBC subtitle line height of 7–8% (S4/S5) gives cap 44–50 px. The old 36 happened to sit right on the portrait-embedded CPS, but nothing recorded that as its source.

**PDF page (V43).** The page is A4 landscape, 841.92 × 595.2 pt (pdfinfo of unit-02-APPROVED-v5). Normalising the page width to 1080 gives a scale of 1080/841.92 = 1.283 px per pt.
- Hadi's 12 pt main size (S10) = 15.4 px em. Measured x/em for the approved lettering is 0.44, so x ≈ 6.8 px and cap (≈ em × 0.70) ≈ 10.8 px.
- Hadi's 10 pt floor (S10) = 12.8 px em, so x ≈ 5.6 and **cap ≈ 9.0**.
- Comic print norm, 6–8 pt on a 6.625 in (477 pt) trim (S8), is 13.6–18.1 px em at the same width share, so cap ≈ 9.5–12.7.
- WEBTOON (S9) is a single column on a phone. Scaled to 1080 width its dialogue is about 30–38 px em, cap about 21–27. That layout is not ours; it is the "page read at full phone width" case.

## 4. Approved-page measurements (binding evidence)

Script: `~/workspace/scratch/v22/measure3.py`. It renders at 2160 px wide, finds white balloons, and keeps glyphs at least 55% of the tallest glyph in each balloon. Per balloon it records the median, which is the x-height of the mixed-case hand lettering. Values are normalised to page width 1080. Pages with 2 or more balloons were counted.

| Unit (APPROVED file) | pages | page-median x-height (min / median / max) | smallest single balloon x |
|---|---|---|---|
| U1 unit-01-APPROVED-v9 | 4 | 6.8 / 7.45 / 7.8 | 4.5 |
| U2 unit-02-APPROVED-v5 | 5 | 6.2 / 6.5 / 6.5 | 3.5 |
| U3 unit-03-APPROVED-v5 | 6 | 6.5 / 6.5 / 6.5 | 4.5 |
| U4 unit-04-APPROVED-v7 | 6 | 6.5 / 6.65 / 8.4 | 6.0 |
| U5 unit-05-APPROVED-v7 | 10 | 8.5 / 8.8 / 9.0 | 6.5 |
| **All 31 pages** | | **6.2 / 6.8 / 9.0** | |

Hand check on U1 p2 ("Have you ever wondered how a…"): x-height glyphs are 13–15 px and ascenders/caps 21–22 px at 2160, which is x 7 / cap 11 at w1080. Cap ≈ x / 0.62. So the approved page-median cap is about **9.9–14.4, median ≈ 11**. The very smallest single balloons (x 3.5–4.5) are most likely the detector catching function words at 0.92×, or punctuation. They are reported here but not used as the floor.

Earlier coarse reading (CALIBRATION_MAP, 400 px render): about 13.5 normalised. At 400 px a single pixel is ±2.7 at 1080, so that figure agrees within its quantisation.

The **12 pt main size in LETTERING_STANDARD predicts x 6.8, and the measured approved median is x 6.8.** The approved pages follow Hadi's written standard exactly.

## 5. Ranges (proposed, in STANDARDS.draft.json)

**V22 `label_min_px`, video-frame labels, cap px at 1920×1080:**
- min **37**: CPS for a 16:9 video viewed embedded in a portrait phone at 36 cm. If fullscreen landscape viewing is guaranteed, the floor from reading science is 21.
- typical **44–50**: BBC 7–8% line height.
- max **63**: 10% line height.

`value` = 37. The old invented 36 is replaced. The +1 px change does not alter any current verdict.

**V43 `pdf_lettering_min_cap_px`, PDF page lettering, cap px at page width 1080:**
- min **9**: Hadi's 10 pt floor. It also matches the comic print 6 pt floor and is below every approved page median (lowest 9.9).
- typical **11**: the approved median, Hadi's 12 pt main size, and the middle of the comic 6–8 pt norm.
- approved observed: 9.9–14.4.

`value` = 9. The floor is never above what Hadi approved.

## 6. Finding for Hadi (not a fail)

Reading science says the approved page lettering reaches **fluent size on a laptop full screen**: the page is about 330 mm wide at 60 cm, so x ≈ 2.1 mm ≈ 0.20°, which is CPS. It also reaches fluent size **on a phone zoomed to one panel**. At **full page width on a portrait phone** it sits at about one third of CPS (x ≈ 7 device px ≈ 0.067°), which means zooming. This matches the role of a 4-panel storyboard page (reference and asset source) and the comic print norm. The film frame is a different stage: a single panel filling the frame scales the lettering by about ×2.6, and V22 then applies there. No approved page fails either standard.

## 7. What changed

- `STANDARDS.draft.json`: V22 now carries a sourced range (value 36 → 37, rule scoped to the video frame). New V43 added.
- `PDF-LEGIBILITY` v15 → v16 (claim `PDF-LEGIBILITY.fix.v15.lock`, main-1800v): `min_caption_px` is minted from V43 instead of V22. The planted example was moved to the new pin (3 px at width 400 = 8.1 refuses against 9; 4 px = 10.8 passes). The STOP rule now names V43.
- Open measurement-method flaw, for the type owner (Noema): LEGIBILITY renders at 360–430 px wide. At 400 px an approved cap of about 11 is only about 4 px, so ±1 px quantisation (±2.7 at 1080) can make an approved page read as 8.1 and fail the 9 floor. The objective fix is to measure `render-cap-height` on a render at least 1080 px wide (the phone-size render stays the look check). This was not changed here because it changes the deliverable checks; it is queued for the next LEGIBILITY bump.
