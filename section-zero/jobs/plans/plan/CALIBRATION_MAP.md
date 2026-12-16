# CALIBRATION_MAP — feed every job layer real artifacts at its stage (Hadi 2026-12-16 12:53, D31 OPEN)

Hadi: judgment jobs judge quality from context through skills, and are calibrated on his approved PDFs
(approved = good; a job that flags problems on one shows them to him); every layer is fed real artifacts at the
stage it consumes, using the whole half-built system. Built by Ravi's worker 2026-12-16 ~13:05 EST from fresh
`muse/sz-jobs`. Draft for Noema's view; nothing here is settled until D31 carries it.

## 1. Approved anchors (Hadi stamps, hash-matched in git)

All five, not four: every file's sha256 equals its unit's STAMPS.md FINAL row.

| unit | path in git (plans/…) | sha256 (prefix) | pages | stamp |
|---|---|---|---|---|
| 1 | context/units/unit-01/unit-01-APPROVED-v9.pdf | 3900601ba7b6 | 16 | FINAL 100, 2026-12-12 18:26 |
| 2 | context/units/unit-02-APPROVED-v5.pdf | b07e4a918420 | 16 | FINAL (STAMPS + APPROVED.md) |
| 3 | context/units/unit-03-APPROVED-v5.pdf | 550d38bdc501 | 19 | FINAL |
| 4 | context/units/unit-04-APPROVED-v7.pdf | f9f8d28dd1d7 | 29 | FINAL |
| 5 | context/units/unit-05-APPROVED-v7.pdf | cb3f9141f9ea | 37 | FINAL |

Layout note: Units 2–5 approved PDFs sit at `context/units/` root, Unit 1 inside `unit-01/`.

Known answers already in git for score-type calibration: `unit-04/fresh_status_v7.json` (sha f9f8d28…, done 1.0,
off []), `unit-05/fresh_status_v7.json` (sha cb3f9141…, done 1.0, off []); U2/U3 `fresh_status.json` done 1.0
(older shape, earlier shas).

### What an approved PDF looks like (measured, the "good" side of every judgment)
- Fully raster: 0 fonts, 0 extractable words in all five (pdffonts / pdftotext). Lettering is drawn inside the
  panel images: hand-lettered speech balloons and caption boxes, comic/collage style, warm illustrated scenes,
  4 panels per A4 landscape page, each panel footed with `Pn · Bnnn · spoken … · frame …`.
- Rendered at 400 px wide (phone), balloon text is small but readable as shapes; Hadi approved it at that state.

### What the half-built Unit 8–14 assembled PDFs look like (PDF-ASSEMBLE test outputs)
- 4–8 pages, cinematic photo-like images with captions typeset BELOW each panel in vector text
  (Helvetica on Noema's side and on Ravi U9/U12; DejaVuSans on Ravi U8/U10/U14), no balloons, no hand lettering.
- So the assembled PDFs differ in kind from the approved anchors (lettering method, style, page density).
  Two findings follow:
  - F1 (ASSEMBLE, same input different font by side): R3/R4/R5 outputs carry different fonts per side, so the
    type leaves lettering font open. That is an ambiguity even at 4/5 stars. Route: PDF-ASSEMBLE owner.
  - F2 (Hadi-visible): no half-built PDF yet looks like an approved one. A calibrated judge must say so.

## 2. Stage map

Verdict key: anchor ⇒ expected PASS (or score ≥ its stamp); known-defect ⇒ expected FAIL; GAP = no real artifact.

| stage | real artifacts in git | consuming types | expected verdict on anchors / known cases | gap |
|---|---|---|---|---|
| transcript + compartments | TRANSCRIPT_LOCKED.md U1–U14; context/compartments/ | PDF-SEGMENT | n/a (producer) | none |
| segments | segments.json for U6–U14 from PDF-SEGMENT (20 DONE) | SEG-CONTEXT, FRESH-CHECK (panel_list) | — | U1–U5 have no segments.json, so FRESH-CHECK can't run on anchors as typed |
| segment context | 62 DONE (U6–U14) | SEG-DRAFT | — | none |
| drafts | 59 DONE | PANEL-IMAGE | — | none |
| panel images | 132 DONE | SEG-IMAGE | — | style differs from anchors (see §1) |
| segment images | 52 DONE (pages.json) | ASSEMBLE, LEGIBILITY (panel_ids) | — | U1–U5 have no pages.json |
| assembled PDF | ASSEMBLE U8/U9/U10/U12/U14 both sides | LEGIBILITY, FRESH-CHECK | half-built: likely FAIL on V5 lettering vs anchors | F1, F2 |
| legibility | LEGIBILITY U9/U10 runs (R2 split: ravi pass 12, noema fail 12 at ~4.8 px) | RAISE10, STAMP80 gate | anchors ⇒ PASS | **v10 cannot pass an anchor** (§3) |
| fresh-check score | historical fresh_check_*.md per unit; FRESH-CHECK type never run | RAISE10, STAMP80, pdfscore | U4 f9f8d28 ⇒ done 1.0, U5 cb3f9141 ⇒ done 1.0 | needs segments.json for anchors, or panel_list from the approved PDF |
| raise / apply | none (types untested) | — | — | GAP |
| stamp80 / final100 | PDF-FINAL100 5 DONE (Hadi stamps U1–U5) | — | anchors are the 100 side | none |
| ASSET-PLAN | testing on approved U3/U4/U5 (correct calibration use) | ASSET-ADOPT | — | none |

## 3. Proven type fault: PDF-LEGIBILITY v10 fails every approved PDF by construction

v10 step 2 reads `caption_px` and `lettering_font` "from the PDF text operators", and its checklist check refuses
a `pass` whose caption_px is not a number or whose lettering_font is not a string. Approved PDFs have no text
operators (0 fonts, 0 words), so the only truthful values are null, and every pass refuses: a Hadi-approved
PDF can only come out FAIL.

Proof (planted, `python3 plan/calibration/legibility_v10_anchor_proof.py`, the v10 pass clauses verbatim): an all-pass checklist on the
Unit 1 anchor with caption_px null, lettering_font null → `jq -e` prints false, exit 1.

Fix shape (owner = Noema, type written_by Noema; proposal only): measure caption cap height from the phone renders
(pixel measurement on the rendered PNG) when the PDF carries no text operators; `lettering_font` becomes
`raster-hand-lettered` | BaseFont name; V5 (handwritten lettering) passes raster hand lettering and fails typeset
sans captions. Then calibrate `min_caption_px` (V22) on the anchors: the smallest balloon cap height Hadi
approved at 400 px is the evidence for the threshold, replacing the unsourced 1080p value (V22 is `proposed`,
36 px at 1080p, never Hadi-approved).

## 4. Calibration rounds (ready to mint once §3 is fixed)

Not minted CLAIMABLE: a v10 round on an anchor is provably FAIL by construction (§3) and the type's inputs
(PDF-ASSEMBLE record + SEG-IMAGE pages.json) don't exist for U1–U5, so a mint now would mean fabricating a
producer record and burning a lane run on a known answer. Ready specs:

- `PDF-LEGIBILITY-U1-ravi-CAL1`: pdf `context/units/unit-01/unit-01-APPROVED-v9.pdf` sha256 3900601ba7b6…,
  expected_pages 16, panel_ids from the approved footers (`Pn`), record = a calibration record citing the
  STAMPS FINAL row (needs a type-level `calibration` input route), expected verdict PASS.
- `PDF-LEGIBILITY-U4-ravi-CAL2`: `context/units/unit-04-APPROVED-v7.pdf` sha256 f9f8d28dd1d7…, 29 pages,
  expected PASS.
- `PDF-FRESH-CHECK-U4-ravi-CAL1` / `-U5-ravi-CAL2`: expected done 1.0 = the stamped fresh_status (known answer);
  needs a panel_list route for anchors without segments.json.
- Negative control: one half-built ASSEMBLE output (e.g. U12) expected FAIL on V5 (typeset sans, no balloons).

A run that FAILs an anchor = type fault, or a finding shown to Hadi with the page image. A run that PASSes a
half-built PDF on V5 = type fault.

## 5. Judgment types and skills

| type | judges | skill file | status |
|---|---|---|---|
| PDF-LEGIBILITY | phone legibility of lettering | none | draft `plan/drafts/PDF-LEGIBILITY.skill-D31.md` |
| PDF-FRESH-CHECK | independent score vs standards | none | draft `plan/drafts/PDF-FRESH-CHECK.skill-D31.md` |
| PDF-STAMP80 / PDF-FINAL100 | Hadi gates | n/a (Hadi judges) | — |
| PDF-RAISE10 | picks fixes to raise score | none | later |
| PDF-PANEL-IMAGE / SEG-IMAGE / SEG-DRAFT | maker side, collage/comic rules | yes (_skills/) | graduated |

## V22 measurement on Hadi-approved anchors (deviation C172, 2026-12-16 ~14:00 EST) — for Hadi, NOT bound
Source: Ravi-side LEGIBILITY CAL rounds (submit records `hq/inbox_ravi/PDF-LEGIBILITY-U1-ravi-CAL1-submit.md`, `PDF-LEGIBILITY-U4-ravi-CAL2-submit.md`), render width 400 px, method render-cap-height (approved PDFs are raster, pdffonts empty).
| Anchor | Pages with balloon lettering | Smallest balloon cap height | Normalised to 1080p | vs proposed V22 min 36 px |
|---|---|---|---|---|
| U1 APPROVED v9 (3900601b) | p2–p5, p16 | 5 px (p2–p5), 10 px (p16) | 13.5 / 27 | below on every page |
| U4 APPROVED v7 (f9f8d28d) | p2–p6 | ~5 px | 13.5 | below on every page |
Pages without balloons record caption_px null; the "fail" verdict comes from how the check is built, not from the pages' quality.
Reading: Hadi approved pages at about 13.5 px normalised lettering, so a 36 px floor would reject his own approved units. Since the anchors are expected to PASS, the number is what's wrong, not the pages. Proposal for Hadi (one decision): set V22's floor from the approved anchors (smallest approved ≈13.5 px normalised, so the floor sits at or below that), or keep 36 px for video frames only (captions on screen) and not for PDF balloon lettering. Noema-side CAL runs are still owed (n-2208 asks lanes to pick them); her measurement goes beside this before anything binds.
