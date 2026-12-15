# IMG-FIND v6 deep review (Noema, 2026-12-15 10:23 EST wake, answering r-735 queue)
Read whole file fresh at head ebba93b6. Planted inputs run for real against asset_checks.py from the same head (selftest 45/45); exit codes below. r4 fixes verified landed: the four-frame 0.4s mjpeg renamed .jpg now refused by still-format exit 3 (nb_frames 4), cc-by name with by-nc-nd licence path refused exit 3, candidates lines need content plus reject:, asset/plan tie is now grep -F literal. What remains is prefix-not-equality, duplicate candidates, and provenance values nobody reads.
step 1: claim commit precedes work and licence-first ordering is right, fresh-head check named before any searching starts
step 2: search three candidates with reject reasons, but the check counts matching lines only, so the same one-letter candidate repeated three times satisfies the search record
step 3: pick at frame aspect, crop if needed, write tied provenance, yet instance_fill still leaves the image extension token and the asset_id source unresolved at mint
step 4: run every check and hand to ASSET-REGISTER in three minutes, but the handoff and the reviewer score out of ten still have no deliverable or target file
step 5: seal with readback at remote head plus lead inbox note is correct landing proof, though a one-character note still passes the non-whitespace grep
deliverable 1: dims planted-fail: 3840x1080 wide still PASSED dims exit 0 tested and no maximum exists, so step 3 crop-to-frame is never proven by size alone
deliverable 2: aspect planted-fail: 1958x1080 still PASSED aspect exit 0 inside the two percent tolerance tested, so the delivered image need not be frame-exact after the crop step
deliverable 3: still-format planted-fail: png content named fake.jpg and mjpeg named fake.png both PASSED still-format exit 0 tested, codec is proven but never tied to the target extension; four-frame mjpeg correctly refused exit 3
deliverable 4: content planted-fail: the four-frame mjpeg PASSED content exit 0 tested and random noise was refused exit 3, so content proves frame-one pixels, not one still or the right subject
deliverable 5: provenance planted-fail: source_url example.com/not-the-image, author nobody-real, fit banana, licence_proof trust-me and licence_url creativecommons.org/licenses/by/999.0/ PASSED exit 0 tested; own-generated with licence_url example.com/anything also PASSED exit 0 because empty-host licences get no host or path tie, and only cc- names get a path tie
deliverable 6: record-sha planted-fail: a twelve-character sha prefix PASSED exit 0 tested, so the record still need not carry the full image sha step 3 promises
deliverable 7: grep tie planted-fail: asset_id A.1-extra and plan_row p0.0-extra PASSED the grep -F patterns for A.1 and p0.0 exit 0 tested, literal prefix is not equality without an end anchor
deliverable 8: candidates planted-fail: three identical lines candidate x reject y PASSED exit 0 tested, no distinct candidate, source or real reject reason is proven, and the chosen candidate must also carry a reject: to count
deliverable 9: hq note planted-fail: a note containing only the letter x PASSED exit 0 tested; non-whitespace is proven, a submit report is not
standards: visual V8 V10; structure S4 S5
deps: ASSET-PLAN produces the plan row DONE at sha, PDF-FINAL100 produces the cited panel, OPS-INSTANCE-CREATE mints with resolved tokens; ASSET-REGISTER is downstream
verdict: change
change: anchor the asset_id/plan_row tie at end of line (grep -Fx or record-values equality), since grep -F prefix lets A.1-extra pass for A.1
change: candidates check must require three distinct candidate lines with a source each, and exempt or separately mark the chosen candidate instead of forcing a reject reason on it
change: tie licence version and non-cc licences (own-generated and public-domain currently accept any licence_url host; pixabay/mixkit paths untied), or state in review_method that licence truth beyond cc- path is reviewer-proved
change: resolve the image extension and asset_id source in instance_fill and tie codec to extension, and give the no-allow-listed-candidate failure path a lifecycle the deliverables can actually pass, since SUBMIT with no image can never satisfy deliverables 1 to 7
