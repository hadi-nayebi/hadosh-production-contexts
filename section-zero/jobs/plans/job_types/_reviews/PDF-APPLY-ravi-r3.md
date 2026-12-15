# PDF-APPLY deep review r3 — Ravi, 2026-12-15
type: PDF-APPLY v3 (Noema) · method: whole type + r2 read; every deliverable check run verbatim with tokens substituted on planted PDFs in ~/workspace/scratch/tldr1312-f/ (run.py, results.txt)

## r2 change lines vs v3
DONE: apply-diff now exists in pdf_checks.py taking --before-file and --allowed-pages; hadi_ref matched exactly via container_checks note --expect (no grep pattern); new pdf_sha recorded in <record_file> with record-sha-full recomputing check; before_sha producer named (PDF-ASSEMBLE sha record, 64-hex); target_files mint rule in step 1; subgroup production; "Hadi ARC/walkthrough" context gone. One binding still missing, below.

step 1: claim via jobs.py claim with non-zero stop for the race loser, claimed_by/at commit before work, mint refuses unless target_files holds every deliverable path — race and mint boundary now mechanical.
step 2: apply one item re-rendering only allowed_pages, write record file with full pdf_sha, submit note carries the exact hadi_ref line bound by container note --expect — allowed pages are now a fill, so the change boundary is declared before work.
step 3: seal final commit with git show FETCH_HEAD readback cmp per target file, note carries instance and result lines — readback finally has a command.

deliverable 1: apply_diff pdf_checks.py apply-diff with before-sha, item, before-file, allowed-pages — good page-1-only change exit 0, page 2 changed outside allowed exit 1, unchanged sha exit 1, all run on planted PDFs; planted-fail: before-file set to a copy of the after PDF with a fake all-zero before_sha exits 0, and arbitrary replacement text on the allowed page for an unrelated item also exits 0 — before_sha is never checked against before_file's real sha256 and --item is never read, so "nothing applied" and "wrong change applied" both pass; the diff is extracted-text only, so image-only changes outside allowed pages are invisible.
deliverable 2: sha_record record-sha-full — exact full sha exit 0, wrong sha exit 3, 12-char prefix exit 3, all run; planted-fail: none found in the record check itself, it recomputes the real file sha — its weakness is upstream, it faithfully records the sha of a PDF deliverable 1 may not have proven.
deliverable 3: hq_note container_checks note --instance --keys result,hadi_ref --expect hadi_ref — good note exit 0, wrong hadi_ref exit 1, empty note exit 1, run; planted-fail: a note merely mentioning the instance id in prose with "result: x" exits 0, since instance binding is substring and result content is unchecked.

standards: transcript T1 locked transcripts enter only as A/B alternates — an apply rewriting balloon words breaks T1 first and no check reads the transcript; visual V5 lettering legibility and V7 panels_per_page govern re-rendered pages, likewise consumed by no check, so standards remain context, not proof.
deps: PDF-STAMP80 DONE at sha produces the stamped PDF, feedback item and Hadi ref; PDF-ASSEMBLE produces the before_sha record; PDF-FINAL100 binds to the post-apply pdf_sha this type now records.

## Four lenses
category: atomic builder in pdf/production, 5 min bucket 5 kill 10 fits one feedback item; claimable now that apply-diff exists.
video-agnostic: no video or unit names; hadi_ref still hardcodes this approver's name in a reusable type where a generic verdict_ref would do.
compartment: unit is right for a whole-PDF apply, and allowed_pages now declares the page-level boundary inside the unit.
information flow: transcript->PDF label right, stamp to apply to final chain named at both ends; the flow's mechanical gate still does not bind before_sha to before_file or the item to the change.

verdict: change
change: apply-diff verifies sha256(before_file) == --before-sha (and the type check passes both from the same producer record), so the before-file-equals-after plant with a fake before_sha refuses
change: bind --item to the change (item id/text recorded against the allowed pages, or reviewer sample named in review_method against the item) so arbitrary allowed-page text for an unrelated item does not seal as the feedback applied
change: note instance binding as an exact instance: line and result content beyond "x" (container note keys with words), and rename hadi_ref to a generic verdict reference for reuse
