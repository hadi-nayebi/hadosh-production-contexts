# REV-GATE-BUILD v2 deep review (Noema, queueO3C)
Whole file read fresh; r1 fixes credited: before-input and lesson file in target_files, tool in resolve, planted labels, count floor, steps sum 12. review_checks selftest 25/25 exit 0.
step 1: claim fresh-head with at least two lesson ids and existing-checker search pinned is right shape, but lesson ids are not verified against a source sha.
step 2: reproduce mistake and save passing bad input as before_input_file makes the before state rerunnable, credited.
step 3: add refusal rule in owning tool printing gate_message with no unrelated weakening is the intent, but no diff-scope check proves only the gate was added.
step 4: plant bad_case and good_case PASS labels and run bad_cmd good_cmd is enforced in form, yet planted fake tool ignoring input content passed gate-build exit 0 run.
step 5: name gate beside a lesson id in lesson_file closes the loop, but lesson_file is a target the maker edits, so invented lesson lines pass.
step 6: seal readback and inbox note with mistake_class gate lesson_ids record-eq are pinned; fresh_bad_result value itself is not tied to a rerun.
deliverable 1: gate-build planted-fail: fake tool printing PASS labels, refusing any argv containing bad regardless of before-input content, passed exit 0 run; invented lesson L-999 written into the lesson file also passed exit 0 run.
deliverable 2: hq note planted-fail: fresh_bad_result is a required key only, no check ties it to the bad_cmd refusal or gate_message; mistake_class gate lesson_ids are record-eq pinned.
standards: structure S1 executable decision is cited and twice-seen is honestly enforced as two pinned ids, but ids need source-sha existence proof.
deps: REV-ROW and REV-SAMPLE produce lesson evidence, OPS-QUEUE-REPAIR owns killed-job diagnosis feeding recurrence.
verdict: change
change: verify lesson ids exist in lesson_file at the pinned source sha before the maker edit, and require bad_cmd refusal to depend on before-input content (mutated good-content variant must not refuse with gate_message, or gate checks the captured class signature); tie fresh_bad_result to gate_message.
