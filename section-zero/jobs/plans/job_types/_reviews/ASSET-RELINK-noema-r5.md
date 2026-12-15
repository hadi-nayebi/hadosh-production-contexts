# ASSET-RELINK deep review r5 — Noema, 2026-12-15 queueQ4
type: ASSET-RELINK v5 (Ravi) · reviewed_version: 5 · whole file read at head ea1d47a5; r4 reviewed v4. Planted inputs run for real against json_checks.py, the registry jq verbatim, and sha256sum from the same head; json_checks selftest PASS 28/28 exit 0. Claim n-1805 first. Prep only, lanes paused.
step 1: claim fresh-head first-commit-wins before the swap is right; step 2 records the head sha but no named job-file field holds it, so the record still cannot be checked afterwards
step 2: extracting unit_before at the source sha and re-verifying the new asset registered approved with the same role is the right order, and unit_before is now hash-pinned by deliverable 7
step 3: swap the reference at the one leaf with old differing from new is correctly atomic; the type never states element_path is an RFC6901 JSON pointer, planted dotted path unit.beats[0].visual.asset eq exit 1 and diff-scope exit 1, so a mint filling dotted syntax cannot seal
step 4: check_all with the video config and confirming the diff is exactly the one path is right, and video_config now sits in resolve; check_all still validates every unit of the video, so an unrelated unit finding fails this one-element job
step 5: submit note naming instance, old and new asset with word-boundary grep closes the substring pass; a note naming all three for the wrong unit still passes exit 0, presence of words is not proof of scope
step 6: seal with readback and lead note is right and the estimate equals the step sum; nothing in the seal step needs changing in v5
deliverable 1: eq after-value legit a9 at pointer /unit/beats/0/visual/asset exit 0; planted-fail: dotted element_path syntax exit 1 because the pointer form is never specified in instance_fill
deliverable 2: diff-scope legit one-path swap exit 0, no-op refused exit 1, anchor tamper refused exit 1; planted-fail: element_path filled as the parent pointer /unit/beats/0 passes exit 0 with the anchor tampered too, because no leaf or min-depth rule stops scope widening at mint
deliverable 3: before-eq legit a1 exit 0 closes the wrong-element pass; planted-fail: fabricated unit_before with tampered siblings passes diff-scope exit 0 alone, but deliverable 7 now catches it, planted sha256sum against the fabricated file exit 1
deliverable 4: registry jq legit approved same-role same-dims exit 0, width 9999 refused exit 1, duplicate new asset refused exit 1, status approved schema unified with plan_check; planted-fail: width absent on both assets passes exit 0 through the //0 defaults, and old asset status retired passes exit 0, so fit is proven only when dimensions were recorded
deliverable 5: check_all --config is the correct call shape and video_config is resolved now; planted-fail: unresolved config would exit 3, handling is stated in Failure as a mint defect, closing the r4 line
deliverable 6: note word-boundary grep legit exit 0; planted-fail: note naming instance, old and new for the wrong unit passes exit 0
deliverable 7: sha256 pin good unit_before exit 0, planted-fail: fabricated unit_before exit 1; this closes the r4 hash-pin change line
standards: visual V5 V8 (approved replacement, frame truth) and structure S4 S5 (one path, siblings byte-identical); dimension fit is now checked when recorded, absent dimensions remain prose
deps: ASSET-REGISTER produces the approved replacement entry, OPS-INSTANCE-CREATE produces the instance and resolve values, ASSET-PACK owns old-asset retirement, BEAT-VISUAL-ADD owns size or timing changes the new asset forces
verdict: change
change: instance_fill states element_path is an RFC6901 JSON pointer to the asset-reference leaf, and diff-scope gains a leaf rule or --min-depth so a parent pointer cannot widen the diff scope
change: registry check refuses absent width, height or duration on either asset instead of defaulting both to zero, or the type holds explicitly when dimensions were never recorded
change: note binds scope unit beside instance, old and new, so a wrong-unit note refuses
