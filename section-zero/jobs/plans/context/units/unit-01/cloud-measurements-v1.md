# Unit 1 comic PDF — cloud-balloon measurements (v1) + v2 targets

Worker T, 2026-12-12. Hadi: word clouds too big, follow standards; cloud background a
bit more transparent (background must not confuse the words; words legible; a little
of what's behind shows through). Measured from `build_pdf.py` geometry (not eyeballed);
PDF `~/workspace/your_files/unit-01-comic-collage-20261212.pdf` not rebuilt.

Method: page 2600×1463 px @200 dpi (`build_pdf.py:14,243`). Per panel, lines re-wrapped
with the same DejaVu Sans Bold + `wrap(…, w−150)`; cloud height `h = 1.22·fs·lines + 110`
(`build_pdf.py:97-98`). "Effective" cloud = box +28 px each dimension (scallop circles
r=56 centred 42 px inside the box edge, `:117`, so ink extends 14 px past the box).
Panel = layout width × 9/16 (≈1195–1280 × 672–720). % = effective cloud bbox ÷ panel area
(bbox overstates true ink area slightly; same measure for v1 and v2, so comparisons hold).

## V1 measured

| # | beat/frame | words | fs px | cap px | lines | cloud box | panel | cloud % panel | cloud % page |
|---|---|---|---|---|---|---|---|---|---|
| P1 | B001 entry | 8 | 58 | 42 | 3 | 860×320 | 1260×709 | **34.6%** | 8.1% |
| P2 | B001 middle | 4 | 62 | 45 | 2 | 780×260 | 1220×686 | **27.8%** | 6.1% |
| P3 | B001 handoff | 4 | 62 | 45 | 2 | 760×260 | 1220×686 | **27.1%** | 6.0% |
| P4 | B002 | 15 | 54 | 39 | 3 | 980×305 | 1230×692 | **39.4%** | 8.8% |
| P5 | B003 | 17 | 52 | 38 | 4 | 1020×362 | 1280×720 | **44.3%** | 10.7% |
| P6 | B004 | 4 | 64 | 46 | 2 | 760×266 | 1195×672 | **28.8%** | 6.1% |
| P7 | B005 | 14 | 54 | 39 | 3 | 940×305 | 1240×698 | **37.2%** | 8.5% |
| P8 | B006 | 10 | 56 | 40 | 3 | 940×314 | 1240×698 | **38.2%** | 8.7% |
| P9 | B007 | 26 | 42 | 31 | 5 | 1180×365 | 1260×709 | **53.1%** | 12.5% |
| P10 | B008 | 18 | 50 | 36 | 4 | 1060×354 | 1220×686 | **49.7%** | 10.9% |
| P11 | B009 hinge | 5 | 72 | 52 | 2 | 960×284 | 1260×709 | **34.5%** | 8.1% |

- Cloud % of panel: **min 27.1%, median 37.2%, mean 37.7%, max 53.1%** (B007 covers over
  half its panel). Per collage page, clouds total **29.0% / 34.0% / 31.5%** of the page.
- Font: fs **42–72 px** (15.1–25.9 pt @200 dpi), cap height **31–52 px** (cap ≈0.72·fs,
  measured "H" bbox). Only B007 (cap 31) is near the standard target; the rest are
  36–52 px cap — well above it (see Standards). Short lines get the biggest type
  (P6 "Where would you begin?" fs 64, P11 hinge fs 72) — size is inversely tracking
  text length, which is what inflates the small clouds.
- Fill alpha: **255/255 = 1.00, fully opaque** white `(255,255,255,255)`
  (`build_pdf.py:110,122-123`); outline and tail likewise opaque; text `(15,15,20,255)` (`:127`).
- Contrast: text vs white fill = **19.1:1** (WCAG relative luminance). Far above the
  7:1 target — there is a lot of headroom to spend on transparency.
- Padding waste: fixed +110 px vertical padding and 150 px horizontal inset, and box
  width is hand-set, not fitted to the longest line. Text block is only **37–61%** of
  cloud box area (P6: longest line 473 px in a 610 px wrap width; P11: 611 in 810).
  Roughly a third to a half of every cloud is empty white — the cheapest area to cut
  without touching type size.

## Standards numbers (quoted)

Sources found under `~/workspace/section-zero/` (no copy in `unit01-pdf/` itself):
`fwd-clone/section-zero/jobs/plans/knowledge/LEGIBILITY.md`,
`…/plans/knowledge/CLUTTER.md`, `sz-jobs/section-zero/jobs/STANDARDS.md` §6.

- **Cap height** (LEGIBILITY L1 / STANDARDS §6): "**27 px floor / 34 px target** at
  1280×720. Below 27 = FAIL; 27–33 = WARN only with a written layout reason."
  A panel here is ≈1230×690, close to 1280×720, so the numbers transfer ~1:1 in panel
  px: cap 34 ⇒ fs ≈47; cap 27 ⇒ fs ≈38. V1 caps of 39–52 px are 15–53% over target.
- **Contrast** (L2 / §6): "**4.5:1 floor / 7:1 target** (WCAG 1.4.3 / 1.4.6). Plaque
  edge ≥3:1 vs scene. Solid plaque (**alpha ≥0.9**, padding ≥0.35 cap) — never colour
  alone over imagery." ⚠ This is the binding constraint on Hadi's transparency ask:
  the house rule sets plaque alpha floor 0.9. V1 at 1.00 can come down to 0.90 and
  stay inside the standard; below 0.90 needs a written deviation.
- **Words per label** (L6): "**≤3 words, ≤20 chars** per label. Longer text is a
  caption or split across beats." — This governs on-screen *labels*, **not** transcript
  balloons: the comic's whole point is the exact transcript as the most obvious element,
  so balloons legitimately carry 4–26 words. Do not apply L6 to shrink/split transcript
  text (except B007, below, on area grounds). Related caption rules (L5: ≤42 chars/line,
  ≤2 lines) are for timed captions; v1 lines run ≤42 chars (P9 max exactly 42), already
  inside the line-length number.
- **Clutter** (CLUTTER rules 1–3): "**≤4 separately meaningful items** at a glance;
  **total in one frame ≤8 chunks** (>12 = defect); **text items ≤4–6 labels**."
  Per panel v1 = scene (1 chunk) + cloud (1) + SFX starburst where present (1) = ≤3 —
  inside the count rules. The problem is not chunk count, it is *area*: one chunk
  taking 27–53% of the panel crowds out the picture it annotates (rule 5 crowding /
  rule 6 local variance: a huge opaque white blob is the highest-contrast object on
  every panel, so it wins every glance over the frame art).
- **Padding** (L2): ≥0.35 cap each side ⇒ ≥12 px at cap 34. V1's effective padding
  (≈55 px vertical, ≈75 px horizontal) is 4–6× the minimum — safe to tighten hard.

## V2 targets (proposed)

| Parameter | V1 | V2 target | Reasoning |
|---|---|---|---|
| Cloud area / panel | 27–53% (median 37%) | **≤25% typical, hard max 30%; short lines (≤30 chars) ≤18%** | No house % exists; derived: simulation below hits 13–26% for 10/11 panels at standard cap size. 30% hard cap keeps picture dominant (clutter rules 1/5/6). |
| Fill alpha | 1.00 (255) | **0.90 (230/255)**, fill only; outline + text stay opaque | Lowest alpha inside L2/§6 plaque rule (≥0.9); "a little behind shows through" without breaking standard. Worst case (pure black behind): composited bg = 230 grey, contrast **15.3:1** — still >2× the 7:1 target. Over mid-grey behind: 17.1:1. |
| Font size | 42–72 px, cap 31–52 | **fs 44–52 px, cap 32–38**; typical 46–48 (cap 33–35); hinge max 52; never >52 | Anchored on cap 34 target / 27 floor at ~panel scale. fs 48 ⇒ cap 35 (PASS); fs 44 ⇒ cap 32 (WARN zone, justified in writing by long-line layout, as L1 allows). Kills the inverse size-vs-length inflation (P6 64→48, P11 72→52). |
| Contrast (text vs composited fill) | 19.1:1 | **≥7:1 target, ≥4.5:1 floor; expect ≈15:1 at alpha 0.90** | L2 numbers unchanged; alpha 0.90 spends headroom, doesn't threaten floor. Plaque edge: keep opaque ink outline ⇒ edge contrast vs scene unchanged, ≥3:1 rule intact. |
| Padding / fit | +110 px vert, 150 px horiz inset, hand-set width | **+64 px vert, width auto-fit = longest line + ~96 px, wrap cap ~600 px, scallop r 56→~38** | L2 padding floor is 0.35 cap ≈12 px; 32 px/side still ≈1 cap. Auto-fit removes the 39–63% empty area. Smaller scallops shrink bbox overhang. |

Simulated v2 (fs 48 ≤45 chars / 46 mid / 44 long / 52 hinge; wrap ≤600; auto-fit width;
+64 padding; +20 scallop overhang): P1 16.2%, P2 13.5%, P3 15.5%, P4 25.1%, P5 25.9%,
P6 14.6%, P7 22.2%, P8 18.0%, P10 28.1%, P11 13.1% of panel — every panel except B007
inside the ≤30% hard max, most inside ≤25%, at standard-compliant cap sizes. That is
roughly **halving** cloud area (median 37% → ~17%) with no legibility loss.

**B007 exception (P9, 159 chars):** even at fs 44 it simulates to 40.4% — one cloud
cannot hold 26 words under 30% at legible size. Split into two balloons/panels
(77 + 81 chars ⇒ 22.7% and 23.1% simulated) rather than shrinking below cap floor or
accepting a 53% cloud. Needs a layout decision (extra panel or two clouds, one panel).

**Transparency deviation option, if Hadi wants more show-through than 0.90 gives:**
alpha 0.85 ⇒ worst-case contrast 13.5:1, alpha 0.80 ⇒ 11.9:1 — both still far above
the 7:1 target, so legibility is not the risk; the risk is only formal (below the
L2 alpha ≥0.9 plaque floor, written for film labels over moving imagery, arguably
stricter than a print balloon needs). Recommend shipping 0.90 first; go to 0.85 only
on Hadi's explicit say-so, recorded as a deviation. Below 0.80 the scene starts to
compete with the words (Hadi's own constraint) — do not go there.

Not done, per task: PDF not rebuilt, no commit, no HQ post.
