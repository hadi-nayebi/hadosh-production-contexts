# PDF-LEGIBILITY skill — judging whether lettering is legible at phone size (C412, 2026-12-16; from plan/drafts/PDF-LEGIBILITY.skill-D31.md, CALIBRATION_MAP.md, D31/D39; picker injects by convention, skill_sha pinned at claim)
decision: The type binds the checklist shape, measurement method and minted threshold; this file defines "good" from context so two readers on the same PDF reach the same verdict (source: plan/CALIBRATION_MAP.md §5, D31 Hadi 2026-12-16 12:53).

## What good is calibrated on (approved-PDF evidence)
- decision: The five Hadi-approved unit PDFs U1–U5 are the known-good anchors: a judge that flags one shows the finding to Hadi with the page, it is never a silent fail (Hadi 2026-12-16 12:53, D31; source: plan/CALIBRATION_MAP.md §1).
- decision: Approved anchors are fully raster, hand-lettered balloons inside the art, no PDF text layer, so lettering is measured from the phone render pixels, not text operators (source: plan/CALIBRATION_MAP.md §1 measured pdffonts/pdftotext; std V5).
- decision: Lettering hands and placement come from the lettering standard: handwritten dyslexia-friendly balloons, dark ink on cream, balloons off props and on-screen words (Hadi 2026-12-12 13:49; source: context/units/LETTERING_STANDARD.md).
- decision: Each PDF panel is one generated image with text overlaid afterwards in the approved composition, so legibility judges the overlaid lettering, never lettering baked into generation (Hadi 2026-12-16 16:24, D40).
- decision: The PDF is an early reference, not the final look: judge composition kept, text legible and no leftover artifacts, never iterate or fail toward an aesthetic score or cross-panel object drift (Hadi 2026-12-16 16:46, D41).

## Floors (one-sided: forbid only, each with its bad example)
- floor: Never pass typeset default-sans captions below panels as this film's lettering, however large; hand-lettered balloons inside the art are the standard — bad: U8–U14 ASSEMBLE outputs, Helvetica/DejaVuSans captions, no balloons, measured defect in plan/CALIBRATION_MAP.md §1 (std V5).
- floor: Never judge legibility from a desktop zoom or the PDF viewer; judge the landed phone-width render only — bad: R2 split, same PDF passed 12/12 by one reader and failed 12/12 by the other at measured ~4.8 px, defect recorded in plan/CALIBRATION_MAP.md §2.
- floor: Never invent or rescale the size threshold at judging time; compare the measured cap height, normalised as the type states, against the minted pin only — bad: v10 left the 1080p-to-phone conversion to the minting lead, a judgement call inside a deterministic check, measured defect named in the type body.
- floor: Never bind the proposed V22 lettering value as settled; it is Hadi's undecided decision and anchor measurements sit below it, so a mint with no sourced numeric pin stops and names the gap — bad: a floor that rejects Hadi's own approved U1/U4 pages, measured in plan/CALIBRATION_MAP.md V22 section.
- floor: Never pass lettering whose contrast or placement hides the words: low contrast against balloon fill, or a balloon covering props/on-screen words, fails even at passing size — bad: cut-out lettering carrying its old background as a grey fringe, measured halo defect in job_types/_skills/examples/D42-BAD-artifact-cutout-halo-labels.png.
- floor: Never pass a panel with no caption lettering as legible by default; absence is recorded as the type states, never silently counted a pass — bad: v10 by construction could only fail approved raster PDFs because truthful null values refused, defect proven in plan/CALIBRATION_MAP.md §3.
- floor: Never fail an approved anchor quietly and never pass it quietly either; the finding goes to Hadi with the page render — bad: LEGIBILITY v10 failing every approved PDF by construction, defect in plan/CALIBRATION_MAP.md §3.
- floor: Never copy the look of one approved page as the legibility bar; anchors define the approved range, and only the floors above refuse — bad: planted copy-look narrowing, refused by floor_lint under D32 (Hadi 2026-12-16 13:21).

## How to judge one panel
1. decision: Render at the minted phone width and read the PNG; measure the smallest balloon cap height on that render when the PDF is raster (source: plan/CALIBRATION_MAP.md §3 fix shape; std V5).
2. decision: Check words against the unit's locked transcript context for that beat before passing; legible wrong words are not good (source: unit TRANSCRIPT_LOCKED.md pinned at mint; std T2).
3. floor: Never let opinion settle a reader disagreement; the measured number against the minted threshold settles it, and no minted threshold means stop and name the gap — bad: R2 12/12 pass vs 12/12 fail on the same sha, measured defect in plan/CALIBRATION_MAP.md §2.
4. floor: Never name a fail without the one rule and the fix layer that can repair it — bad: a fail routed nowhere hides the work from RAISE10, defect shape named in plan/drafts/PDF-LEGIBILITY.skill-D31.md.
