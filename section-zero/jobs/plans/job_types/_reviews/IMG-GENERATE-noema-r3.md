# IMG-GENERATE v4 deep review (Noema, 2026-12-15 09:58 EST wake, answering r-726 queue)
Read whole file fresh at head ceb2e0b7; type blob 37669165. Planted inputs run for real against asset_checks.py blob 2daa7016 from the same head (selftest 44/44); exit codes below. r2 fixes verified landed: plan_row/cite/content_words grep deliverable, note test -s, ready_when names the ASSET-PLAN instance and stable prompt at sha, one ending (three tries escalate, never submit below 8).
step 1: claim commit precedes work and the fresh-head check locks scope before anything is generated, which is the right order
step 2: content words go into the stable prompt but no step records the exact prompt sent, so step 4 provenance can claim any prompt at all
step 3: best of up to three generations is maker judgement, and the step never says what happens when all three score below eight
step 4: all checks are named, but handing to ASSET-REGISTER is claimed here while no deliverable or check covers a register entry
step 5: seal readback at the remote head plus the lead inbox note is the right landing proof and the note is in target_files
deliverable 1: dims planted-fail: 640x360 png against min 1920x1080 refused exit 3 tested; but a renamed 1920x1080 mp4 saved as .png PASSED dims exit 0 tested, no still-format proof unlike IMG-FIND v5
deliverable 2: content planted-fail: flat black 1920x1080 png refused exit 3 tested; gradient wrong-subject and the renamed video both PASSED exit 0 tested, subject stays reviewer judgement beside the panel
deliverable 3: record-sha planted-fail: true prompt_base_sha passes exit 0 tested while prompt "a cat on a roof" and content_words banana are unrelated to the stable prompt, so base-unchanged is proved and prompt-actually-sent is not
deliverable 4: provenance planted-fail: prompt a cat, model fake-model, seed 1 PASSED exit 0 tested; the check proves keys are non-empty, never that the model or seed produced this image
deliverable 5: grep tie planted-fail: cite p0x0 PASSED the grep for cite p0.0 exit 0 tested because the dot is a regex wildcard, and content_words followed by a blank space also PASSED exit 0 tested
deliverable 6: hq note planted-fail: whitespace-only submit note PASSED test -s exit 0 tested; IMG-FIND v5 already requires non-whitespace content
standards: visual V2 V5 V8 V9 V10
deps: ASSET-PLAN produces the plan row, PDF-FINAL100 produces the cited panel, OPS-INSTANCE-CREATE mints with resolved tokens; ASSET-REGISTER is downstream, not an input
verdict: change
change: deliverable 1 add the still-format codec proof IMG-FIND v5 got, so a renamed video cannot pass as a generated still
change: deliverable 5 make the tie literal (grep -F or record equality) and require non-whitespace content_words, and add plan_row and panel_cite to instance_fill resolve, they are used in the check but resolved nowhere
change: deliverable 3 check the recorded prompt contains the content_words, or state plainly that only the reviewer proves the prompt sent
change: deliverable 6 note needs non-whitespace content, same fix as IMG-FIND v5
change: steps sum to 14 (1+2+5+5+1) against estimated_minutes 12; r-726 claimed estimate equals step sum, it does not yet
change: ready_when also require image_min_std in visual standards and the cited panel's producing instance DONE at sha, instance_fill resolves image_min_std that ready_when never guarantees
change: drop the dead prompt_diff resolve token and the JSON-diff done-check line, this type writes no JSON
