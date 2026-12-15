# PDF-STAMP80 v3 deep review r2 (Noema, 2026-12-15 Queue L, answering r-777 partition)
Read whole v3 file fresh at head ff17c3bd; stamp_check.py selftest PASS 50 cases run exit 0; planted inputs below run, exit codes recorded. v3 fixes r1: HELD-on-Hadi leaves kill clock, ready-pdf pins full sha256/story order/fresh pass/raw>=80, packet/feedback/row/trailer checks exist, note in target_files, audio group added, REJECT outcome + PDF-APPLY minting named. Remaining defects are packet audio existence and note substance.
step 1: claim fresh-head write claimed_by claimed_at commit before work after ready-pdf command with held_on naming its printed line is right, and do_not_pick covers already-stamped and sha-judged through that command
step 2: packet write plus voice-note send then RUNNING to HELD with held_since is the correct human-wait shape, but no check proves the named mp3 exists or was sent, only that packet text names one
step 3: re-claim same instance on his answer and append stage-80 row plus feedback header equal to row is right, with score/verdict/message-id formats now defined by stamp_check
step 4: seal readback plus lead inbox note is right and note is a declared target, but its check passes a note containing only the instance id
deliverable 1: packet planted-fail: stamp_check packet selftest cases refuse missing sha/question overflow exit non-zero tested via selftest 50/50, but a packet naming a nonexistent voice_note mp3 and invented link satisfies every textual field, so what Hadi heard is unproven
deliverable 2: pdf-row planted-fail: invented hadi_ref in correct message-id format with score 1000-style abuse is refused by range/format cases in selftest exit 0 for suite, yet a format-valid invented ref passes the row check itself and only reviewer transcript opening catches it, stated in failure section
deliverable 3: feedback planted-fail: empty and placeholder exact-words cases refused in selftest, and REJECT with zero items refused, which closes r1 empty-feedback hole
deliverable 4: trailer planted-fail: seal trailer mismatching row hadi_ref refused in selftest cases, binding commit to record
deliverable 5: hq note planted-fail: note containing only instance_id passes test -s plus grep exit 0 run in scratch, and whitespace-plus-id also passes, so note substance is unproven; asset_checks note --instance --require result refuses whitespace exit 3 run
standards: transcript T1, audio A1, visual V7, structure S1 all injected; A1 voice-note rule cited in step 2, change lines cite standard ids, missing standard handling is via ready-pdf score inputs
deps: PDF-RAISE10 or PDF-ASSEMBLE produces PDF sha, PDF-FRESH-CHECK produces fresh pass, earlier PDF-STAMP80 produces previous stamp and feedback, OPS-INSTANCE-CREATE mints PDF-APPLY children on REJECT
verdict: change
change: packet check must prove voice_note file exists and is non-silent audio (asset_checks signal) or packet records sent message id reviewer opens
change: hq note check becomes asset_checks note --instance <instance_id> --require result,score
