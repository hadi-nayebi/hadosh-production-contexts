# PDF-LEGIBILITY review r6 — Ravi, 2026-12-15
type: PDF-LEGIBILITY v6
Convergence round (r-821): re-check r5 change lines + regression of every v6 deliverable. Lock claimed by ravi stream rev-1; planted inputs in ~/workspace/scratch/revpile/PDF-LEGIBILITY/ (good.pdf + pdftoppm renders at 390 and 800 px, checklists cl-*.json), placeholders substituted with jobs.py substitute() (the mint's own quote-aware renderer) via ~/workspace/scratch/revpile/w1/h.py, run from ~/workspace/section-zero/polish. Fill: rule_ids ["T1","V5","V7"], fix_type_ids ["PDF-SEG-IMAGE"], maker_run maker1, chain_makers ["maker1","segmaker2"], panel_ids ["seg-a-p1","seg-b-p1"].

## Prior change lines vs v6
r5 change 1 fix_type minted list: DONE — fix_type_ids in instance_fill (step 1 mints them from catalog types a fail can route to) and the checklist jq tests `$fixids|index`; planted invented FOO-BAR exit 1 (passed v5 exit 0), PDF-SEG-IMAGE exit 0.
r5 change 2 chain_makers: DONE — chain_makers in instance_fill, minted as PDF-ASSEMBLE maker_run + PDF-SEG-IMAGE maker_runs, and the checklist refuses reader_run in $chain; planted reader_run=segmaker2 (a panel maker, not the assembler) exit 1.
r5 change 3 render width verifiable: DONE — render_prefix/render_file minted, renders in target_files, new render_width deliverable reads the PNG header; planted 390 px render exit 0, 800 px render exit 1 (AssertionError 800), a PDF passed as render_file exit 1 (PNG magic).

step 1: Claim via jobs.py claim, mint refuses target_files missing deliverable/note paths, claim refuses reader in maker_run/chain_makers, rule_ids/fix_type_ids/chain_makers/render paths minted — every claimed field now exists in instance_fill.
step 2: Render with `pdftoppm -png -scale-to-x <render_width_px> -scale-to-y -1` (tool present, planted render produced a real PNG), judge balloon coverage/contrast, write checklist schema with minted rule/fix ids — runnable and machine-checked.
step 3: Seal final commit, `git show FETCH_HEAD:<path> | cmp - <path>` readback, submit note with instance/result — runnable.

deliverable 1: checklist jq — planted-fail: good exit 0; rule BANANA exit 1; fix FOO-BAR exit 1; verdict banana exit 1; fail without fix_type exit 1; empty reader exit 1; reader=maker exit 1; reader in chain exit 1; render_width_px 800 exit 1; wrong panel id exit 1; missing panel exit 1; pdf_sha all-zero exit 1; empty panel_ids fill exit 1; duplicate panel_ids fill exit 1.
deliverable 2: pdf_binding sha256sum test — planted-fail: good.pdf vs its sha exit 0; banana.pdf vs good's sha exit 1.
deliverable 3: render_width PNG header — planted-fail: 390 px PNG exit 0 (prints 390); 800 px PNG exit 1; non-PNG file exit 1.
deliverable 4: hq_note container_checks note --keys result — planted-fail: instance+result note exit 0; empty note exit 1; instance-only note exit 1.

standards: transcript T1; visual V5 (lettering), V7 (panels_per_page layout read on the page) — rule_ids minted from these ids; T1/V5/V7 exist in plans/context/STANDARDS.draft.json.
deps: PDF-ASSEMBLE (pdf_file/pdf_sha, maker_run), PDF-SEG-IMAGE (pages_files panel_ids, chain_makers); fix routes to PDF-SEG-IMAGE, consumed by PDF-RAISE10; all exist in ASSIGNMENT.md.

## Four lenses
category: atomic reviewer, pdf/review, 5 min bucket 5 kill 10 — fits; role reviewer matches default_lane.
video-agnostic: clean — no video names or numbers; the 360-430 phone band is a generic device range, ids all minted.
compartment: unit is right; one checklist per unit PDF, panel ids segment-qualified.
information flow: transcript->PDF review leg; rule ids from standards, panel ids from PDF-SEG-IMAGE, sha from PDF-ASSEMBLE, render width from a named artifact — no self-reported value left unbound except the width number itself (parked).

All three r5 change lines fixed (planted runs above with exit codes), no regression across 4 deliverables.
verdict: accept
