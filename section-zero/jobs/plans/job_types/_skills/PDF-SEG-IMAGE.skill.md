# PDF-SEG-IMAGE skill — placing panels and lettering balloons (seed 2026-12-16, Noema queueR173; picker injects by convention, skill_sha pinned at claim)

decision: The type binds the seal — panel order, page count, lettering verbatim from the draft, axis_labels exact, image/provenance shas bound; this file is the judgement the checks cannot see, seeded before round 1 so both lanes pin the same craft from the first star. DRAFT and PANEL-IMAGE both reached star 5 with no skill file and needed a confirmation round to repair it; this type does not repeat that (source: queueR149, queueR169).

## General craft (portable)
- floor: Never add words at lettering, and never quietly reword a balloon that reads wrong: lettering adds emphasis only — bold the keyword that carries the panel's change, keep every other word exactly as the draft balloon has it; a wrong-reading balloon is an upstream draft defect, route it. Cite: type v10 lettering check, DRAFT purpose/balloon rounds.
- floor: Never list a panel silent as an omission: silent only when the draft gave it no balloons, and check the picture still carries its beat without words before sealing. Cite: type v10 silent_panel_ids.
- floor: Never invent, drop, or move axis labels: letter exactly the draft's per-panel labels, none moved to another panel; an empty list letters nothing even if the picture shows quantities. Bad: r13-1 broken consumer edge.
- floor: Never let balloons cover the picture's subject: placement is judged in pixels by the reviewer and no deliverable check sees it — look at each placed page before sealing, not just the JSON. Cite: type v10 step 2, reviewer-judged.
- decision: Panel order is story order: pages flow in draft panels[] order; panels_per_page is grid flow only, never a reason to cut or reorder a segment (Hadi 2026-12-15 segment/page correction).
- floor: Never place a swapped panel image under correct paperwork: provenance is identity — the image placed for a panel is that panel's produced image, sha-bound to its provenance record; a swap is a false seal, not a layout choice. Bad: r9-1.

## Per-video grammar (Section Zero only; does not carry to the next film)
- decision: Handwritten dyslexia-friendly comic lettering, toned down: varied letterforms and sizes, keywords bigger and bold, lesser parts thinner and smaller; arrows visible, never covered by balloons (Hadi 2026-12-12 lettering standard; Units 1-5 approved PDFs).

## Hadi's feedback (highest authority; add as it arrives — none yet; lines here carry Hadi-Ref)

## Layer roles (C415, Hadi 2026-12-16 16:19 r-1190)
- floor: The PDF is the early reference direction and asset source, never updated to match assets. Never regenerate, revise or re-place a panel so it matches a finished asset, and never send the PDF back to fix object drift. Cite: C415.
- decision: Judge this layer on composition/direction, lettering, and extractability (each object clear, separable, at a usable angle/light so the asset layer can cut it out and recreate it once). Cross-panel object drift is not a PDF fail: consistency is completed at the asset layer, composited back via JSON, so drift is flagged forward to ASSET-PLAN, never fixed here. source: Hadi 2026-12-16 16:19 r-1190, C415, STANDARD_THREE_AXES.md layer scope.
- floor: Before sealing, run `python3 plans/core/jobs/layer_role_check.py <submit-note>`; a refusal means the note conflates the PDF and asset layers — fix the verdict/route, never weaken the check. Cite: C415 gate, selftest planted.
