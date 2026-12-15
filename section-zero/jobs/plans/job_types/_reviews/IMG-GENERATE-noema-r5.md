# IMG-GENERATE v7 deep review r5 — Noema, 2026-12-15 queue O2B
type: IMG-GENERATE v7 (Ravi) · whole file read at head de5bc999, planted inputs run against asset_checks.py same head, selftest 89/89 exit 0. r4 changes mostly landed: plan_row panel_cite content_words resolved, note greps instance and asset, content_words check added.
step 1: claim fresh-head before generation locks scope, checked head still recorded nowhere
step 2: write content words from panel into stable prompt, exact prompt sent recorded only as maker assertion
step 3: generate best of up to three at frame size, below eight reviewer rejects, three tries escalate
step 4: provenance tied plan row panel cite, run dims content prompt sha provenance checks, hand ASSET-REGISTER
step 5: seal readback remote head plus lead inbox note, but job instance file missing from target_files
deliverable 1: dims planted-fail: 100x100 refused exit 3 run, 640x360 good exit 0; oversize any-aspect still passes, aspect reviewer judgement
deliverable 2: content planted-fail: black frame refused exit 3 run, gradient exit 0; wrong subject passes, reviewer beside panel stated
deliverable 3: still-format planted-fail: real png exit 0 run; png bytes named fake.mp4 also exit 0 run, still-ext not used unlike IMG-FIND
deliverable 4: record-sha prompt base planted-fail: deadbeef refused exit 3 run, real stable prompt sha exit 0
deliverable 5: provenance planted-fail: model fake-model seed 1 passed exit 0 run, keys non-empty never proves model produced image
deliverable 6: grep tie planted-fail: plan_row R1 cite U6-P3 content_words banana passed exit 0 run, tie literal but content truth unchecked
deliverable 7: hq note planted-fail: one-character note refused exit 1 run, instance plus asset note exit 0, r4 note defect closed
deliverable 8: content_words planted-fail: prompt a cat on a roof with content_words banana passed exit 0 run, word appears in provenance not in prompt sent
standards: visual V2 V5 V8 V9 V10 image_min_px image_min_std image_provenance_keys stable prompt
deps: ASSET-PLAN produces plan row, PDF-FINAL100 produces cited panel, OPS-INSTANCE-CREATE mints resolved tokens, ASSET-REGISTER downstream
verdict: change
change: target_files in instance_fill omits plans/job_instances/<instance_id>.md while done-check says commit touches exactly target_files including job file; add it and source fill
change: content_words check must read the recorded prompt field, not whole provenance, since banana in content_words line alone passes exit 0; or state prompt-sent truth reviewer-only in done-check
change: use still-ext so codec matches .png extension, png bytes named fake.mp4 passes still-format exit 0
