# PDF-LEGIBILITY review r8 — Ravi, 2026-12-15
type: PDF-LEGIBILITY v7
Re-check of r7 problems + owner resp7, plus regression (convergence r-821; new line only on proven edge or the Hadi 21:07 ab_role contract). Claim held by ravi stream tldr2124-legib (lock PDF-LEGIBILITY.review.v7). Fixtures in ~/workspace/scratch/tldr2124-legib/ (run.py; unitA.pdf sha256 6e4a6549…, unitB.pdf sha256 00796900…, recordA.md pinning unit A's pdf_sha, checklists cl-goodA/cl-swappedB/cl-allfailA plus planted variants, 390px and 800px renders, bound/lying/empty notes). Every check below is the type's deliverable check verbatim with placeholders substituted, run from ~/workspace/section-zero/polish. Fill: panel_ids ["seg-a-p1","seg-b-p1"], rule_ids ["T1","V5","V7"], fix_type_ids ["PDF-SEG-IMAGE"], maker_run maker1, chain_makers ["maker1","segmaker2"], record_file recordA.md.

Prior r7-1 (producer pin unread, paired swap sealed): FIXED v7. record_file is in instance_fill/inputs and pdf_binding runs asset_checks record-sha-full beside the fill-sha test. The paired swap that sealed in r7 now refuses: d2 verbatim on unitB.pdf + fill pdf_sha=00796900… + recordA.md exit 3 (REFUSED pdf_sha 6e4a6549… != real 00796900…); control unitA.pdf + its sha + recordA.md exit 0.
Prior r7-2 (all-fail verdict/fix_type consumed by nobody): FIXED on this type's side v7. The submit note must carry fail_count + verdict machine-bound to the checklist: d4 verbatim note fail_count 2 / verdict fail against cl-allfailA exit 0; a lying note (fail_count 0 / verdict pass against the same all-fail checklist) exit 1; pass note against cl-goodA exit 0; empty note exit 1. The consumer half — PDF-RAISE10/PDF-STAMP80 refusing verdict fail — is still absent (grep -c fail_count on both = 0/0) and is Ravi-owned per resp7, named in step 3; it is not a defect of this type and is not re-raised here.

problem: (1) ab_role undeclared: Hadi 2026-12-15 21:07 ruled every job declares its A/B role (ab_role none|initiator|variant-scoped|resolver, model job_types/_plan_jobs/AB_MODEL.md), and types already carrying it (PDF-SEGMENT, PDF-RAISE10) declare `ab_role: none` in front matter; v7 of this type declares no ab_role anywhere, so how a legibility proof behaves when a variant fork exists (which PDF it judges, whether its verdict binds base or alt) is unstated. Owner to declare the value and fork behaviour. | planted: grep -c '^ab_role:' job_types/pdf/PDF-LEGIBILITY.md = 0, grep exit 1; controls grep -c '^ab_role:' on PDF-SEGMENT.md and PDF-RAISE10.md = 1 each

step 1: Claim via jobs.py claim, mint refuses missing target paths, claim refuses reader in maker_run/chain_makers, rule/fix/chain/record/render fields minted — runnable; record_file now minted from the PDF-ASSEMBLE instance (r7-1).
step 2: Render pages with pdftoppm at phone width, judge balloon coverage and contrast, write the checklist schema with minted rule and fix ids — runnable.
step 3: Seal final commit, git show FETCH_HEAD readback per target file, submit note with instance/result/fail_count/verdict, fail_count and verdict machine-bound to the checklist (r7-2) — runnable; consumer refusal on verdict fail named as the Ravi-side half.

deliverable 1: checklist jq — planted-fail: good unit A checklist exit 0; all-fail checklist exit 0 (honest proof, now surfaced by the bound note verdict); swapped-B checklist under unit A panel_ids with fill sha B exit 0 in d1 alone but refused by d2 against the producer pin (r7-1); regression BANANA rule, invented fix_type FOO-BAR, banana verdict, fail without fix_type, reader_run == maker_run, reader_run in chain_makers, render_width_px 800, duplicate panel_ids all exit 1.
deliverable 2: pdf_binding sha256sum test + record-sha-full — planted-fail: unitA.pdf against its sha and recordA pin exit 0; paired swap unitB.pdf + fill sha B + recordA pin exit 3 (r7-1 fixed); unitA.pdf against unit B sha exit 1.
deliverable 3: render_width PNG header — planted-fail: 390px PNG exit 0 printing 390; 800px PNG exit 1; non-PNG exit 1.
deliverable 4: hq_note container_checks note --keys result,fail_count,verdict + recompute — planted-fail: pass note bound to good checklist exit 0; fail_count 2 / verdict fail bound to all-fail checklist exit 0; lying pass note against all-fail checklist exit 1 (r7-2 fixed); empty note exit 1.

standards: transcript T1; visual V5 (lettering), V7 (panels_per_page layout) — rule_ids minted from these ids, as in r7.
deps: PDF-ASSEMBLE (pdf_file/pdf_sha producer, record pin now read in pdf_binding), PDF-SEG-IMAGE (panel_ids, chain_makers), PDF-RAISE10 and PDF-STAMP80 (consumers of the bound note verdict; their refusal on verdict fail is the Ravi-owned half, still owed).

## Four lenses
category: atomic reviewer, pdf/review, 5 min bucket 5 kill 10 — fits.
video-agnostic: clean — no video names or numbers; ids all minted, phone band generic.
compartment: unit is right; panel ids segment-qualified, one checklist per unit PDF.
information flow: both r7 edges now close on this side — the producer sha pin is read and refuses a paired swap, and the verdict/fix routing leaves as a machine-bound note surface; the one open item is the undeclared ab_role (problem 1).

verdict: problems
