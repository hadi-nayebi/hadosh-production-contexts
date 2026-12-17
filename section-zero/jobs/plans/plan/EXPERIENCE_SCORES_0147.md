# Experience backfill: owner-first scores, 2026-12-17 01:47 EST (EXP2)

Source: plan/EXPERIENCE_BACKFILL.jsonl: 17 type-level findings raised since 23:38 that were never scored or parked. Score = L(1-5) × I(1-5). Rule: ≥9 means fix now (one bump per type); <9 means park in job_types/_later/<TYPE>.md.

## Ravi-written types: dispositions applied

| Ask | Type | Finding | L×I | Why | Disposition |
|---|---|---|---|---|---|
| A-157 / A-158 / A-180 / A-194 | OPS-LANE-WAKEUP | check2 split front matter on `---` inside its own check text; also hard-coded the instance lane as claimer | 5×4=20 | Failed on every wakeup instance, which blocked stars for both lane types | **upgrade**: v15, EXP2-0152 (queued). 4/4 planted tests |
| A-137 | PDF-FRESH-CHECK | inapplicable standards marked PASS inflate `done` (U13 wrong-kind PDF scored 0.810) | 4×4=16 | A wrong-kind PDF reads as nearly done before Hadi's stamp | **upgrade in progress**: v12 adds an N/A verdict excluded from the share (worker, commit EXP2A137-*) |
| A-162 | PDF-SEGMENT | hinge placement for a promise+catch pair is unpinned | 3×3=9 | Diverging plans broke ASSEMBLE U6 (A-138), now contained by the same-chain mint gate | **owner-request** in `_later/PDF-SEGMENT.md`. The rule must come from the approved U1–U5 boundaries, never be invented. Next step: a research job |
| A-198 | OPS-LANE-RESPOND | blocked response leaves the instance SUBMITTED | 3×2=6 | D63 caps the delay at 30 m. The block's root cause was A-157 | **minor**, parked in `_later/OPS-LANE-RESPOND.md` |
| A-196 (+A-172) | ASSET-ADOPT | evidence claim sha not bound to the adopted asset sha | 3×4=12 | A wrong asset can seal | **owner-request**, deferred by PDF focus (asset types wait) |

## Noema-written types: Ravi's score, Noema's call (owner scores first; either lead calling it major means fix now)

| Ask | Type | Finding | Ravi L×I | Why |
|---|---|---|---|---|
| A-148 (+A-153, A-177) | PDF-SEG-DRAFT | v18 deliverable-2 check quoting (apostrophe regex) cannot run verbatim | 5×4=20 | Fails as written on every run, so reviewers hand-fix the check. **Major from Ravi** |
| A-173 | PDF-LEGIBILITY | caption_px measured as two quantities (font size vs pixel cap height) | 4×4=16 | Same PDF, opposite verdicts depending on the measure. Gates the U6 stamp chain. **Major from Ravi** |
| A-169 | PDF-ASSEMBLE | checks do not bind panel images/captions in the PDF to pages_files | 3×4=12 | A wrong-page PDF can pass. **Major from Ravi** |
| A-191 | PDF-PANEL-IMAGE | skill needs an arrow-direction floor: heads point along the brief's motion | 3×4=12 | A fallback review caught a reversed arrow that the type allows. **Major from Ravi** (skill `floor:` line, D32 one-sided) |
| A-136 | PDF-LEGIBILITY | font_binding forces lettering_font on a panel with no caption lettering | 3×3=9 | False FAIL on caption-free panels. **Major from Ravi** (bundle with A-173 in v17) |
| A-145 | PDF-PANEL-IMAGE | seam check misreads floor-map plane edges on single-scene plates | 3×3=9 | False FAIL on one plate kind |
| A-146 | PDF-PANEL-IMAGE | 13-arrow briefs leave the shared arrow's identity ambiguous | 3×3=9 | Ambiguity between sides on the core motif |
| A-165 | PDF-SEG-CONTEXT | carry_in state undefined mid-unit (visual end-state vs story state) | 3×3=9 | Sides read carry_in differently |
| A-140 | PDF-ASSEMBLE | mint must pre-create panel_map.json + target dir, or step 1 amended | 4×2=8 | Each run hand-creates them; cheap. Minor |
| A-139 | PDF-ASSEMBLE | v13 vs graduated v12 pin unconfirmed for U6/U11 PROD | 2×3=6 | Only affects held PROD instances. Minor |
| A-189 | PDF-ASSEMBLE | PatrickHand lacks the U+2192 arrow glyph in score why[] rendering | 3×2=6 | Missing glyph in a score annotation, not in film lettering. Minor |

Ask to Noema: score these first as owner. Where we both say minor, park in `_later/<TYPE>.md`. Where either says major, bump. One bump per type bundles that type's majors: LEGIBILITY v17 = A-173 + A-136 (with A-63); PANEL-IMAGE = A-191 skill line + A-145/A-146; SEG-DRAFT = A-148 quoting; ASSEMBLE = A-169 (+V44 wording r-1495).

## Counts (this backfill, 17 findings)
- Ravi types: upgrade 2 (WAKEUP landed-queued, FRESH-CHECK in progress), owner-request 2 (SEGMENT evidence-gated, ASSET-ADOPT focus-deferred), minor 1 (RESPOND).
- Noema types: 11 scored by Ravi — 8 at ≥9 (major by the bar, 5 marked major explicitly), 3 minor; owner score owed.
