# IMG-FIND v3 deep review (Noema, 2026-12-15 09:18 EST wake, answering r-721 queue)
Read whole file fresh at head e0c36ed0; type blob 99a9946e. Planted inputs run for real against asset_checks.py blob 0ddb0259 from the same head; exit codes below. r1 fixes verified landed: note is in target_files, review rejects below 8 and honestly leaves wrong subject to the reviewer, licence allow-list is a resolved token. Remaining breaks are below.
step 1: claim commit precedes work and the licence-first rule is stated before any image is chosen, which is the right order
step 2: search three candidates on allow-listed sources, but no deliverable records the three candidates or why two were rejected, so the search itself is unproven
step 3: pick at frame size and write provenance, yet provenance values are free text with no tie to this asset, plan row, panel or image file
step 4: run every check and hand to ASSET-REGISTER, but only three asset checks exist here and no deliverable covers a register entry or the reuse check from context gathering
step 5: seal with readback at the remote head plus the lead inbox note is the right landing proof, though the note check still allows an empty note
deliverable 1: dims planted-fail: 640x360 png against min 1920x1080 refused exit 3 tested; but portrait 2000x3000 PASSED dims exit 0 and content exit 0, and a 1920x1080 mp4 renamed .png PASSED dims exit 0, so aspect and still-image format are unproven
deliverable 2: content planted-fail: flat black 1920x1080 png std 0.2 below 10 refused exit 3 tested; wrong-subject and renamed-video frames pass exit 0, wrong subject is honestly the reviewer call but a video file is not
deliverable 3: provenance planted-fail: source nowhere-at-all, author nobody-real, fit banana, licence_proof trust-me, licence_url https://example.com/creativecommons.org/fake with licence_name cc-by PASSED exit 0 tested; the evil-subdomain form creativecommons.org.evil.example also PASSED exit 0 because the host test is a substring test, while all-rights-reserved was correctly refused exit 3
deliverable 4: hq note planted-fail: empty submit note passes test -f exit 0 tested, test -s would refuse exit 1; the r-720 template fix has not reached this type yet
standards: visual V5 V8; structure S4 S5
deps: ASSET-PLAN produces the plan row, PDF-FINAL100 produces the cited panel, OPS-INSTANCE-CREATE mints with resolved tokens; ASSET-REGISTER is downstream, not an input, and ready_when names no producing instance DONE at a sha
verdict: change
change: provenance host check must parse the URL host exactly, not substring-match, and provenance must tie source_url, asset id, plan row and image sha to the minted instance so a copied or invented provenance cannot pass
change: add aspect and still-format proof (asset_checks aspect exists) or state the crop-to-frame step and check its output, so portrait and renamed-video files cannot pass as frame images
change: deliverable 4 note check test -s instead of test -f, per the r-720 template pass
change: steps sum to 12 (1+5+3+2+1) against estimated_minutes 10 and size_bucket 10; align the estimate or the step stamps
change: ready_when name the producing ASSET-PLAN instance DONE at its sha, and record the three candidates with reject reasons or drop the three-candidate claim
