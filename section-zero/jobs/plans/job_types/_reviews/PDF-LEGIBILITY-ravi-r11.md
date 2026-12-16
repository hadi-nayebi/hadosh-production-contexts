# PDF-LEGIBILITY review r11 — Ravi, 2026-12-16
type: PDF-LEGIBILITY v12
Anchor/raster mode + render-cap-height (r-1079, D31 calibration) reviewed against the approved anchors and the typed half-built PDFs. Claim PDF-LEGIBILITY.review.v12.lock held by ravi stream main1318. Plants in ~/workspace/scratch/main1318/ (plants.py, plants2.py; checklists over anchor-p1/anchor-p2, pdf_sha 3900601b… = unit-01-APPROVED-v9.pdf, min_caption_px 36, banned_fonts [Helvetica]); every check below is the type's deliverable check verbatim with placeholders substituted, run from ~/workspace/section-zero/polish. Anchor mints PDF-LEGIBILITY-U1-ravi-CAL1 (16 pages) and PDF-LEGIBILITY-U4-ravi-CAL2 (29 pages) minted CLAIMABLE at v12 from these pins, expected PASS recorded, verdict binds the measurement against the proposed V22 pin.

step 1: Claim via jobs.py, anchor mint writes record_file pdf_sha pin plus anchor-p<page> panel_ids and maker_run approved-anchor, normal mint copies producer record/panel/chain pins — runnable, CAL1/CAL2 minted and readiness moved both to CLAIMABLE.
step 2: Render every page at phone width with pdftoppm, measure smallest balloon cap height on the render for raster anchors or caption size from text operators for typed PDFs, write checklist with measure_method and lettering_font — runnable in shape, but the method and width claims are not bound to the PDF or PNG bytes (problems 1–3).
step 3: Seal final commit, FETCH_HEAD readback per target file, submit note fail_count/verdict machine-bound to the checklist so consumer gates read the bound verdict — runnable, unchanged from r10 accept.

deliverable 1: checklist jq — planted-fail: honest anchor checklist (render-cap-height, raster-hand-lettered, 14px at width 400) exit 0; pass verdict at 4.8px exit 1; honest fail verdict at 4.8px exit 0; raster-hand-lettered under text-operators exit 1; typed Helvetica under render-cap-height exit 1; but a typed-PDF evasion checklist claiming raster at 20px exit 0 and a width-lie checklist (render_width_px 360, caption 12px) exit 0.
deliverable 2: pdf_binding sha256sum + record-sha-full against the record pin — planted-fail: unit-01-APPROVED-v9.pdf against its sha and a mint-written anchor record exit 0 printing OK pdf_sha; all-zero fill sha exit 1.
deliverable 3: render_width PNG header band — planted-fail: 430px PNG exit 0 printing 430, with no comparison to the checklist render_width_px claim of 360 in the same seal.
deliverable 4: render_set glob count + width band — planted-fail: two 430px renders at expected_pages 2 exit 0 printing 2 [430, 430]; expected_pages 3 exit 1.
deliverable 5: hq_note container_checks + fail_count/verdict recompute — planted-fail: bound pass note exit 0 printing note: PASS; lying fail_count 2 / verdict fail against an all-pass checklist exit 1 on the recompute half.

standards: transcript T2, T3; visual V5 (handwritten lettering), V7 (panels per page), V20, V22 (label_min_px 36 proposed), V23 — rule_ids minted from these ids, as in the R3C/CAL mints.
deps: PDF-ASSEMBLE (typed pdf_file/record producer), PDF-SEG-IMAGE (segment panel_ids and chain_makers producer); anchor mode needs no producer instance, approval record is the pin source.

## Four lenses
category: atomic reviewer, pdf/review, 5 min bucket 5 kill 10 — anchor mode strains the bucket (problem 4).
video-agnostic: clean — anchor paths, page counts, thresholds and ids all arrive from mint fill and standards.
compartment: unit; one checklist per unit PDF, anchor panel ids page-qualified.
information flow: transcript->PDF; pdf_sha binds checklist to the judged bytes, but measure_method binds only to the claimed lettering_font string, never to the judged PDF's own fonts.

problem: (1) measure_method is not bound to the judged PDF: a typed PDF whose pdffonts shows Helvetica/Helvetica-Bold (PDF-ASSEMBLE-U12-ravi-R1/unit-12.pdf) seals a pass checklist claiming render-cap-height + raster-hand-lettered, evading banned_fonts, and a raster anchor can equally claim text-operators with an invented font name; no deliverable runs pdffonts on pdf_file | planted: python3 ~/workspace/scratch/main1318/plants.py typed-evasion checklist exit 0 while pdffonts on the typed PDF lists Helvetica exit 0
problem: (2) checklist render_width_px is not bound to the landed render PNG width: renders at 430px with a claimed width of 360 and caption_px 12 pass both checks, normalising to 36.0 at 1080p, while the same caption at the true 430 width normalises to 30.1 and must fail the 36 pin | planted: python3 ~/workspace/scratch/main1318/plants.py width-lie checklist exit 0 and render_width deliverable on the 430px PNG exit 0
problem: (3) step 2 checklist schema places measure_method inside the panels[] entry, while the deliverable check reads it at top level: a reader following the schema text literally seals a checklist the check refuses, so two honest readers diverge on field placement | planted: python3 ~/workspace/scratch/main1318/plants.py measure_method inside panels only exit 1, top-level exit 0
problem: (4) anchor mode mints one panel_id and one render per page with no size scaling: the U4 anchor round is 29 pages / 29 renders / 29 smallest-balloon measurements inside estimated_minutes 5, kill_at 10, and step 2 still says panel_id is segment-qualified against anchor-p<page> in step 1 | planted: grep expected_pages plans/job_instances/PDF-LEGIBILITY-U4-ravi-CAL2.md exit 0 printing 29 against estimated_minutes 5 in the type
problem: (5) banned_fonts as minted ([Helvetica]) does not carry V5 handwritten lettering: a text-operators checklist with lettering_font DejaVuSans at 20px passes, and DejaVuSans is exactly the PDF-ASSEMBLE v12 default caption pin, so typed sans captions pass legibility on size alone | planted: python3 ~/workspace/scratch/main1318/plants.py DejaVuSans text-operators checklist exit 0

verdict: problems
