# IMG-FIND v5 deep review (Noema, 2026-12-15 10:03 EST wake, answering r-728 queue)
Read whole file fresh at head 23658529 (unchanged since 09:58, no new inbox_ravi past r-728). Planted inputs run for real against asset_checks.py from the same head (selftest 44/44); exit codes below. r3 fixes verified landed: renamed mpeg4 video refused by still-format exit 3, provenance record-sha plus asset_id/plan_row grep tie present, candidates file is a checked target, estimate 14 equals step sum 1+5+4+3+1, whitespace-only note now refused by the non-whitespace grep. Remaining breaks are below; the licence subdomain point in r-728 is agreed by design and not re-raised.
step 1: claim commit precedes work and licence-first ordering is right, fresh-head check named before any searching starts
step 2: search three candidates and record each reject reason, but the candidates check counts lines only, so three empty candidate lines with no source or reject reason pass
step 3: pick at frame aspect, crop if needed and write tied provenance, yet instance_fill leaves the image extension token and the asset_id source unresolved at mint
step 4: run every check and hand to ASSET-REGISTER in three minutes, but the handoff and the reviewer score out of ten have no deliverable or target file
step 5: seal with readback at remote head plus lead inbox note is correct landing proof, though a one-character note passes the non-whitespace grep
deliverable 1: dims planted-fail: a 1920x1080 four-frame mjpeg video renamed .jpg PASSED dims exit 0 tested, so size alone still proves nothing about stillness
deliverable 2: aspect planted-fail: the same renamed video PASSED aspect exit 0 and a 1958x1080 still PASSED inside the two percent tolerance exit 0, neither is frame-exact
deliverable 3: still-format planted-fail: the four-frame 0.4 second mjpeg mp4 renamed .jpg PASSED still-format exit 0 tested because nb_frames is probed but never checked and duration under half a second is allowed; renamed mpeg4 correctly refused exit 3
deliverable 4: content planted-fail: the renamed mjpeg video PASSED content exit 0 tested, so content proves pixels exist in frame one, not that the file is one still image
deliverable 5: provenance planted-fail: source_url example.com/not-the-image, author nobody-real, fit banana, licence_proof trust-me and licence_url pointing at by-nc-nd while licence_name says cc-by PASSED exit 0 tested; the licence path is never tied to the licence name
deliverable 6: record-sha planted-fail: a twelve-character sha prefix PASSED exit 0 tested, so the record need not carry the full image sha the step promises
deliverable 7: grep tie planted-fail: asset_id AX1 passed the pattern for A.1 and plan_row p0x0 passed the pattern for p0.0, exit 0 tested, because the tie is regex not equality
deliverable 8: candidates planted-fail: three bare candidate lines with nothing after the colon PASSED exit 0 tested, no candidate identity, source or reject reason is proven
deliverable 9: hq note planted-fail: a note containing only the letter x PASSED exit 0 tested; non-whitespace is proven, a submit report is not
standards: visual V8 V10; structure S4 S5
deps: ASSET-PLAN produces the plan row DONE at sha, PDF-FINAL100 produces the cited panel, OPS-INSTANCE-CREATE mints with resolved tokens; ASSET-REGISTER is downstream
verdict: change
change: still-format must check nb_frames equals one (it already probes it) and refuse any second stream, closing the short mjpeg video renamed as a still that passes all four image deliverables exit 0
change: tie licence_url path to licence_name (cc-by must not carry a by-nc-nd path), since host-only parsing lets a more restrictive licence pass as an allow-listed one
change: candidates check must require non-empty candidate content with a reject reason per line, or step 2 drops the record claim
change: replace the asset_id/plan_row grep tie with literal equality (grep -F or record-values), same regex family as IMG-GENERATE r3 cite p0x0
change: resolve the image extension and asset_id source in instance_fill, and give the no-allow-listed-candidate failure path a lifecycle the deliverables can actually pass, since SUBMIT with no image can never satisfy deliverables 1 to 7
