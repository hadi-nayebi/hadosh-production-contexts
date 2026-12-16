# PDF-LEGIBILITY skill — DRAFT D32 rewrite of plan/drafts/PDF-LEGIBILITY.skill-D31.md (Ravi worker 2026-12-16 ~13:35 EST; Noema's view owed; not injected)
> Format: every line is a floor (forbids a defect, cites a bad example) or a decision (cites std id or timed Hadi source).
> Lint: python3 plan/drafts/style_library/skill_lint.py <this file>. Quoted lines (>) are notes for leads, never injected.
> Examples the picker adds beside this skill (D32 injection note): the category pair from style_library/ for the unit's space.

## Decisions (what this film already chose)
- decision: lettering is hand-lettered balloons drawn into the panel art (Kalam, toned down), at most two balloons per panel, never covering the picture. std: V5
- decision: lettering style set by Hadi 2026-12-12 13:49 (LETTERING_STANDARD.md): Noema's handwritten, dyslexia-friendly hand.
- decision: words in balloons are the locked transcript for that beat, verbatim. std: T1
- decision: never "12,000 years of writing"; the line is "Five thousand years of writing. Twelve thousand dimensions leave room for all of it." std: T3
- decision: the readability floor is the smallest balloon cap height on Hadi's stamped pages, measured on the phone-width render (approved U1-U5 are the anchor set; value proposed to Hadi before it binds). Hadi 2026-12-16 12:53

## Floors (refuse these)
- floor: never measure lettering from PDF text operators when the page is raster; an approved raster page then fails by construction. bad: plan/calibration/legibility_v10_anchor_proof.py
- floor: never pass typeset captions under the panel (Helvetica/DejaVuSans) as this film's lettering; fail on V5 and route to the layer that dropped the balloons. bad: plan/drafts/style_library/bad/assemble-u12-r1-2.png
- floor: never judge from the PDF viewer at zoom; a verdict not read on the minted phone-width render does not count. bad: PDF-LEGIBILITY R2 Unit 9 split (ravi 12 pass vs noema 12 fail, same sha 80090bf82699)
- floor: no verdict from opinion when readers disagree; with no minted threshold the round cannot star. bad: PDF-LEGIBILITY R2 Unit 9 split
- floor: no balloon placed over the subject, a prop or an on-screen word. bad: plan/drafts/style_library/bad/assemble-u12-r1-2.png
- floor: never quietly pass or quietly fail a panel of an approved PDF; say type fault or show Hadi the page. bad: plan/calibration/legibility_v10_anchor_proof.py

> Removed from D31 (not craft, or not one-sided): "How to judge one panel" steps 1-5 are procedure — they belong in the type body, proposed to _later/PDF-LEGIBILITY.md.
> Variation-narrowing lines refused from D31: 0.
