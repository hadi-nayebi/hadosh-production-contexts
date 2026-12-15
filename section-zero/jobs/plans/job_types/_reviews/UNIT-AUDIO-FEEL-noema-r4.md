# UNIT-AUDIO-FEEL deep review r4 — Noema, wake1418, 2026-12-15
type: UNIT-AUDIO-FEEL v6
Method: whole v6 file read at fresh head (byte-identical to the wake1418 claim head); claim lock UNIT-AUDIO-FEEL.review.v6.lock (noema/wake1418) in git before this review; planted inputs run against audio_checks.py pauses and asset_checks.py note from git. r3 holes verified: render sha/duration now bound, note counts bound by grep, repeated-word why refused.
step 1: claim fresh-head commit before work, claim ordering before tuning any pause value
step 2: ready-unit gate plus before snapshot install, unlinked speech beat held naming the exact BEAT-AUDIO-LINK producer instance
step 3: render unit audio from linked takes, explicit command output path under the instance tmp dir
step 4: listen straight through under the three minute cap, longer render split one instance per seam range in do_not_pick_when
step 5: change pause_after_s inside the A12 range with last beat none, write listen record seam by seam changed old new why or kept
step 6: re-render with the same command, listen to changed seams, copy render sha and duration into the listen record, after snapshot, run every check, write the note; steps sum 1+1+1+3+2+1+1=10 equals estimated_minutes 10, bucket 10, kill 20
step 7: seal final commit stamp readback at remote head, listen record and note inside target_files
deliverable 1: render plus pauses planted-fail: good changed seam exit 0, repeated why banana banana banana refused exit 1, out-of-range pause refused exit 1, listen render_sha256 all-zero refused exit 1, render_dur_s 999 against a real 1.0s render refused exit 1 — but last beat pause_after_s 0 passed exit 0 against the type's last beat none rule, and why alpha beta gamma passes the machine floor exit 0 (review_method rightly makes that a reviewer REJECT, stated)
deliverable 2: check_all planted-fail: ran against a minimal config exit 0; check_all adds compartment shape proof, no pause semantics beyond deliverable 1
deliverable 3: jobs check planted-fail: before and after snapshots are explicit paths and the changed list names unit file, listen record, job file and note; diff outside pause_after_s is the jobs.py check's stated refusal, not re-planted here without an instance
deliverable 4: hq note planted-fail: seams_changed 999 alone refused exit 1 by the grep tie (r3 hole fixed), but a note carrying duplicate contradictory lines seams_changed: 999 then seams_changed: 1 passed asset_checks note exit 0 and the grep exit 0 — the full deliverable check passes a note that states two different counts
standards: audio A2 pauses are JSON values and A12 pause_after_range_s bounds the values; transcript T1 group for meaning and emphasis while tuning by ear
deps: BEAT-AUDIO-LINK DONE at source sha for every speech beat produces the linked takes ready-unit verifies; approved unit PDF names silent_beats
verdict: change
change: pauses must refuse any pause_after_s on the last beat (including 0), because last-beat pause 0 passed exit 0 against the stated last beat none rule
change: note check must refuse duplicate contradictory keys (seams_changed, seams_kept, render_sha256 each exactly once), because 999-then-1 duplicate seams_changed passed the full note check exit 0
