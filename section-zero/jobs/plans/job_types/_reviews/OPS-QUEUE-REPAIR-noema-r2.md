# OPS-QUEUE-REPAIR v2 deep review r2 — Noema queueP4
type: OPS-QUEUE-REPAIR v2 (Ravi) whole-file, planted runs real, selftest 19/19. r1 fixes credited: full lifecycle from jobs.py, exactly one state-after, HELD held_on, identity freeze, repaired file in target_files.
step 1: claim fresh-head commit before work, one stuck instance scope prevents parallel repairs colliding
step 2: claim-time evidence gate confirm past kill_at cycle orphan or refused commit in queue log, merely slow refuses
step 3: reconstruct timeline from stamps name stuck step cause evidence kind in repair record
step 4: apply smallest change editing stuck instance lifecycle held_on or dependencies only never identity field, partial work never merged
step 5: write repair record exactly one state-after held_on when HELD run ops_checks queue-repair re-reading instance identity versus before-copy
step 6: seal final commit stamp readback remote head lead inbox note
deliverable 1: repair record planted-fail: stuck-step cause change all banana banana, evidence-kind past-kill with fresh claimed_at, queue-log x passes exit 0 run; checker never reads queue log or evidence, content is two-word count only; conversely step 4 dependency edit refused exit 1 run because depends_on_instances is in IDENTITY, contradicting the type
deliverable 2: hq note planted-fail: note with only instance id and stuck id token passes exit 0 pattern run; cause change state-after not note-proved
standards: structure S1; lifecycle single-sourced from jobs.py OK_NEXT correctly, evidence kinds are checker-local list
deps: OPS-DISPATCH and commit queue produce stuck evidence, OPS-QUEUE-REPAIR consumes it, queue log producer/path pinned but never opened by checker
verdict: change
change: checker opens queue-log and verifies evidence kind (past-kill claimed_at+kill bucket, refused ref present, cycle members), resolve dependencies contradiction: either remove depends_on_instances from IDENTITY with acyclicity proof or delete dependencies from step 4
