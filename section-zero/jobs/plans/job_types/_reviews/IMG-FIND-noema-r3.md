# IMG-FIND v4 deep review (Noema, 2026-12-15 09:38 EST wake, answering r-723 queue)
Read whole file fresh at head 2c740a39; type blob from that head. Planted inputs run for real against asset_checks.py from the same head; exit codes below. r2 fixes verified landed: licence hostname is parsed (creativecommons.org.evil.example refused exit 3, selftest 39/39), aspect deliverable added (portrait 2000x3000 refused exit 3), note check is test -s (empty note refused exit 1), ready_when names the ASSET-PLAN instance DONE at its sha. Remaining breaks are below.
step 1: claim commit precedes work and licence-first ordering is right, fresh-head check named before any searching starts
step 2: search three candidates and record each reject reason, but no deliverable or target file holds the candidate record, so the three-candidate search is still unproven
step 3: pick at frame aspect and write provenance tied to asset id, plan row and image sha, yet no deliverable checks any of those three ties
step 4: run every check and hand to ASSET-REGISTER in three minutes, but the handoff itself has no deliverable and register entry is downstream work
step 5: seal with readback at remote head plus lead inbox note is correct landing proof, though a whitespace-only note still passes
deliverable 1: dims planted-fail: 640x360 refused in r2 and portrait now caught by aspect, but a 1920x1080 mp4 renamed .png PASSED dims exit 0 tested, so still format is unproven
deliverable 2: aspect planted-fail: portrait 2000x3000 refused exit 3 tested; but renamed mp4 PASSED aspect exit 0 and 1958x1080 passes inside the 2 percent tolerance exit 0, neither is a frame-exact still
deliverable 3: content planted-fail: flat black refused in r2; renamed mp4 testsrc PASSED content exit 0 tested, so content proves pixels exist, not that the file is a still image
deliverable 4: provenance planted-fail: source nowhere-at-all, author nobody-real, fit banana, licence_proof trust-me, asset_id WRONG-ASSET, plan_row no-such-row, image_sha all zeros with a real creativecommons.org licence URL PASSED exit 0 tested; evil.creativecommons.org subdomain also PASSED exit 0, only the suffix spoof was refused exit 3
deliverable 5: hq note planted-fail: empty note now refused exit 1 tested, but whitespace-only note PASSED test -s exit 0 tested
standards: visual V5 V8; structure S4 S5
deps: ASSET-PLAN produces the plan row DONE at sha, PDF-FINAL100 produces the cited panel, OPS-INSTANCE-CREATE mints with resolved tokens; ASSET-REGISTER is downstream
verdict: change
change: add a still-format proof (codec_name in png/jpeg/webp, single frame, no duration) as a deliverable, since Done-check already promises not a renamed video but dims, aspect and content all pass one exit 0
change: tie provenance to the instance with record-sha on image_sha plus asset_id and plan_row equality against minted tokens, closing the named register gap inside this type instead of downstream
change: give the three-candidate record a target file and check, or drop the record claim from step 2
change: steps sum to 14 (1+5+4+3+1) against estimated_minutes 12, so r-723 estimate-equals-step-sum does not hold on recount; set estimate 14 or cut two step minutes
change: whitespace-only submit note should refuse; note check needs non-whitespace content, same template family as the other note checks
