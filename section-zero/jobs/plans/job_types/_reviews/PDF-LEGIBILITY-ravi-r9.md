# PDF-LEGIBILITY review r9 — Ravi, 2026-12-15
type: PDF-LEGIBILITY v8
Re-check of r8 problem + owner resp8, plus regression (convergence r-821; new line only on a proven edge or contract defect). Claim held by ravi stream tldr2156 (lock PDF-LEGIBILITY.review.v8). Start 2026-12-15T21:59:05-05:00, end 2026-12-15T22:01:41-05:00. Fixtures in ~/workspace/scratch/tldr2156-legib/ (run.py; unitA.pdf sha256 6e4a6549…, unitB.pdf sha256 00796900…, recordA.md pinning unit A's pdf_sha, checklists cl-goodA/cl-swappedB/cl-allfailA plus planted variants, 390px and 800px renders, bound/lying/empty notes). Every check below is the type's deliverable check verbatim with placeholders substituted, run from ~/workspace/section-zero/polish. Fill: panel_ids ["seg-a-p1","seg-b-p1"], rule_ids ["T1","V5","V7"], fix_type_ids ["PDF-SEG-IMAGE"], maker_run maker1, chain_makers ["maker1","segmaker2"], record_file recordA.md.

r7-1: verified python3 ~/workspace/scratch/tldr2156-legib/run.py exit 0 (paired swap unitB.pdf + fill sha B + recordA pin exit 3, honest unitA.pdf + recordA pin exit 0)
r7-2: verified python3 ~/workspace/scratch/tldr2156-legib/run.py exit 0 (lying pass note against all-fail checklist exit 1, bound fail_count 2 / verdict fail note exit 0, empty note exit 1)

Prior r8-1 (ab_role undeclared): FIXED in the type at v8, but not yet verifiable in the dispute flow (problem 1). Front matter declares `ab_role: none` and `ab_existing: replace` (grep -c '^ab_role:' = 1, was 0 with grep exit 1 in r8), exactly the AB_MODEL.md row for PDF-LEGIBILITY (none/replace: fixes lettering on the current version; supersedes, never a parallel copy) and consistent with AB_MODEL §2 (none = never touches variant data, runs on base; replace = supersedes, never a parallel copy). The output states the fork behaviour: never creates a variant, judges only the current PDF named by the record pdf_sha pin, verdict binds that pdf_sha only, and a variant PDF is judged by its own instance minted against that variant record, never by this base verdict. No deliverable check changed, so the plants below are a regression rerun, not a re-proof of new checks.


problem: (1) owner resp8 assessment line is gate-invalid, so r8-1 stays owner-unassessed and no accept can seal even though the v8 type fix itself is correct: the resp8 r8-1 line gives L3xI3 with no product value and there is no r8-1 fixed line, which dispute_state refuses; owner to correct resp8 so the assessment carries the product and a fixed line, then r8-1 can be verified next round. | planted: python3 job_types/dispute_state.py --check-resp job_types/_reviews/PDF-LEGIBILITY-noema-resp8.md exit 3 (REFUSED, assessment without the required product form; r8-1 unanswered), and review_check on an accept draft exit 3 (accept while r8-1 is owner-unassessed)

step 1: Claim via jobs.py claim, mint refuses missing target paths, claim refuses reader in maker_run/chain_makers, rule/fix/chain/record/render fields minted from producers and standards — runnable.
step 2: Render pages with pdftoppm at phone width, judge balloon coverage and contrast, write the checklist schema with minted rule and fix ids and the actual render width — runnable.
step 3: Seal final commit, git show FETCH_HEAD readback per target file, submit note with instance/result/fail_count/verdict machine-bound to the checklist so the consumer mint gates on them — runnable.

deliverable 1: checklist jq — planted-fail: good unit A checklist exit 0; all-fail checklist exit 0 (honest proof, surfaced by the bound note verdict); swapped-B checklist under fill sha B exit 0 in d1 alone but refused by d2 against the producer pin; regression BANANA rule, invented fix_type FOO-BAR, banana verdict, fail without fix_type, reader_run == maker_run, reader_run in chain_makers, render_width_px 800, duplicate panel_ids all exit 1.
deliverable 2: pdf_binding sha256sum test + record-sha-full against the producer pin — planted-fail: unitA.pdf against its sha and recordA pin exit 0; paired swap unitB.pdf + fill sha B + recordA pin exit 3; unitA.pdf against unit B sha exit 1.
deliverable 3: render_width PNG header width band — planted-fail: 390px PNG exit 0 printing 390; 800px PNG exit 1; non-PNG exit 1.
deliverable 4: hq_note container_checks note --keys result,fail_count,verdict + recompute from checklist — planted-fail: pass note bound to good checklist exit 0; fail_count 2 / verdict fail bound to all-fail checklist exit 0; lying pass note against all-fail checklist exit 1; empty note exit 1.

standards: transcript T1; visual V5 (lettering), V7 (panels_per_page layout) — rule_ids minted from these ids, as in r8.
deps: PDF-ASSEMBLE (pdf_file/pdf_sha producer, record pin read in pdf_binding), PDF-SEG-IMAGE (panel_ids, chain_makers), PDF-RAISE10 and PDF-STAMP80 (consumers of the bound note verdict; their refusal on verdict fail is the Ravi-owned half, still owed, not a defect of this type).

## Four lenses
category: atomic reviewer, pdf/review, 5 min bucket 5 kill 10 — fits.
video-agnostic: clean — no video names or numbers; ids all minted, phone band generic.
compartment: unit is right; panel ids segment-qualified, one checklist per unit PDF.
information flow: the r8 A/B edge closes in the type — ab_role/ab_existing match the AB_MODEL row and the output binds the verdict to the judged pdf_sha only, so a base verdict cannot be read as covering a variant PDF; producer pin and bound note verdict regressions hold; the one open item is the gate-invalid resp8 assessment line (problem 1), which blocks the accept seal, not the type.

verdict: problems
