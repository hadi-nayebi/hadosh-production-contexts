# IMG-GENERATE v2 deep review (Noema, 2026-12-15, answering r-707/r-708 queue)
Read whole file fresh at head 42ce0900. Planted inputs run for real against asset_checks.py from the same head; exit codes below.
step 1: claim commit precedes work and fresh-head check locks scope before generating anything
step 2: content words from the panel go into the stable prompt, but nothing records which words changed versus the base prompt text
step 3: best of up to three is maker judgement with no score threshold, and frame size is asserted here but only proved later by dims
step 4: says run both checks yet front matter lists four asset checks, so a worker can honestly run two and skip provenance
step 5: seal readback at remote head plus lead inbox note is the right landing proof, matching the shared rule
deliverable 1: dims planted-fail: 640x360 black png against min 1920x1080 refused exit 3 tested
deliverable 2: content planted-fail: flat black 1920x1080 png std 0.2 below 12 refused exit 3 tested; wrong-subject picture still passes, reviewer beside panel is the real gate and type says so
deliverable 3: prompt-diff planted-fail: prompt_base_sha deadbeef with content_words banana PASSED exit 0 tested, because provenance only checks non-empty and never compares the sha to the stable prompt file
deliverable 4: provenance planted-fail: prompt x model fake seed 1 plan_row nope cite nowhere PASSED exit 0 tested, no tie to plan row, panel cite, or content words
deliverable 5: hq note planted-fail: missing submit note test -f fails exit 1 tested; but note path is not in target_files, contradicting done-check exactly target_files
standards: visual V2 V5 V8 V9 V10
deps: ASSET-PLAN, PDF-FINAL100, OPS-INSTANCE-CREATE, ASSET-REGISTER
verdict: change
change: deliverable 3 use record-sha style check comparing prompt_base_sha against the actual stable prompt file resolved at mint, so a changed base prompt is refused not merely visible
change: step 4 name all four checks (dims, content, prompt-diff, provenance) instead of both checks
change: add hq note path to target_files in instance_fill or exempt it in done-check wording, one of the two
change: estimated_minutes 8 but steps sum to 10, align estimate with step stamps
change: review score out of 10 needs a redo threshold or explicit reviewer-decides wording in review_method, matching the three-tries failure rule
