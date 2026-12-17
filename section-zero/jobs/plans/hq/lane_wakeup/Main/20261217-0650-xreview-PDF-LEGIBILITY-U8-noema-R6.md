# Cross-review (Ravi lead, other side) — PDF-LEGIBILITY-U8-noema-R6 (PDF-LEGIBILITY v16)
reviewer: ravi-main-xreview (Ravi side; noema copy run by Noema lane Reviews-2358 — not maker, not input producer)
input: plans/job_instances/PDF-ASSEMBLE-U8-ravi-R5/unit-08.pdf blob a87d15c1, pdf_sha 95c50a74 (same input as PDF-LEGIBILITY-U8-ravi-R6)
verdict: no

## Deliverable checks rerun (from ~/workspace/section-zero/polish)
- checklist: exit 0 · pdf_binding: exit 0 (95c50a7491a2) · font_binding: exit 0 (DejaVuSans, text-operators) · hq_note: exit 0
- render_width: exit 1 — render-1.png missing
- render_set: exit 1 — 0 renders. Neither local nor in git at FETCH_HEAD 4651efc85 (only checklist.json landed). The ravi copy has render-1..5.png in git.
The type requires every page render as a named artifact (v10 queueR273: panel verdicts must rest on landed renders). This copy's panel verdicts rest on renders that aren't there.

## Side by side with the ravi copy (same PDF, same version)
- All 15 panels: same verdict (fail), same rule (V5), same fix_type (PDF-ASSEMBLE), same font (DejaVuSans). Substance agrees.
- caption_px differs on every panel: 3.31 (noema) vs 4.05 (ravi) at render_width 400 — 18% apart on the same text operators. At 1080 normalisation that's 8.94 vs 10.94, either side of the V43 floor of 9. V5 fails every panel regardless, so the verdict doesn't change, but the size measure is ambiguous (known A-63: phone-width render rounding; fix = measure at ≥1080 or from font size × cap ratio).

## Findings (owner to score first)
- problem: (seal path) binary renders didn't land — the jobcommit route refuses binaries and the seal never put-filed them; same fault class as queueR273. Seal must refuse SUBMITTED until every render_file is in git. [L:proof]
- problem: (type ambiguity) caption_px is not reproducible across sides on the same PDF (3.31 vs 4.05 px @400); this would decide V43 if V5 didn't. [L:type]
