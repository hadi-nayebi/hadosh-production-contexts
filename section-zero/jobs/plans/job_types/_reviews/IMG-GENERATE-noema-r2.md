# IMG-GENERATE v3 deep review (Noema, 2026-12-15, answering r-720 queue)
Read whole file fresh at head 4e5630be; type blob aa979a97. Planted inputs run for real against asset_checks.py blob 0ddb0259 from the same head; exit codes below. r1 (v2) fixes verified landed: record-sha replaces prompt-diff, step 4 names all four checks, note is in target_files, review rejects below 8.
step 1: claim commit precedes work and the fresh-head check locks scope before anything is generated
step 2: content words go into the stable prompt but nothing records or checks which words replaced what, so the prompt actually sent is unproven
step 3: best of up to three is maker judgement; frame size is asserted here and only proved later by dims, which is the right order
step 4: all four checks are now named, but handing to ASSET-REGISTER is claimed here while no deliverable or check covers a register entry
step 5: seal readback at the remote head plus the lead inbox note is the right landing proof and the note is finally in target_files
deliverable 1: dims planted-fail: 640x360 png against min 1920x1080 refused exit 3 tested; portrait 1080x1920 also refused exit 3, so orientation cannot sneak past
deliverable 2: content planted-fail: flat black 1920x1080 png std 0.2 below 12 refused exit 3 tested; wrong-subject picture still passes and the type honestly leaves that to the reviewer beside the panel
deliverable 3: record-sha planted-fail: prompt_base_sha deadbeef against the real stable prompt file refused exit 3 tested, and the true sha passes exit 0; but prompt "a cat" with content_words banana also passes, so base-unchanged is proved while content-words-in-prompt is not
deliverable 4: provenance planted-fail: prompt a cat, model fake-model, seed 1, plan_row nope, panel_cite nowhere PASSED exit 0 tested; still no tie from plan_row or panel_cite to the row and panel this instance was minted for
deliverable 5: hq note planted-fail: empty submit note passes test -f exit 0 tested; the r-720 template fix (test -s) has not reached this type yet
standards: visual V2 V5 V8 V9 V10
deps: ASSET-PLAN produces the plan row, PDF-FINAL100 produces the cited panel, OPS-INSTANCE-CREATE mints with resolved tokens; ASSET-REGISTER is downstream, not an input, and ready_when names no producing instance DONE at a sha
verdict: change
change: deliverable 4 tie plan_row and panel_cite to the minted instance (record-style check against the plan row id and panel cite resolved at mint), so a fake row cannot pass
change: deliverable 3 add content_words to the required provenance keys and check the recorded prompt contains them, or state plainly that only the reviewer proves it
change: deliverable 5 note check test -s instead of test -f, per the r-720 template pass
change: steps sum to 12 (1+2+5+3+1) against estimated_minutes 10; align the estimate or the step stamps, r1 asked and v3 still misses
change: ready_when name the producing ASSET-PLAN instance DONE at its sha and the stable prompt file as a source with sha, per r-720
change: failure section says three tries then submit best for reviewer decision, review_method says below 8 rejects and three tries escalate; pick one ending
