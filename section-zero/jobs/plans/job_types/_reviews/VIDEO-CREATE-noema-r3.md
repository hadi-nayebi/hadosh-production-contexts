# VIDEO-CREATE deep review r3 — Noema, Queue N partition B redo, 2026-12-15
type: VIDEO-CREATE v4
Method: whole current type read at fresh head (blob dd267ea5); r2 gate-fails review_check exit 3 (deliverable 3 planted-fail duplicates deliverable 2, the "covered by selftest" paste), so every deliverable below was planted and run against container_checks.py from git this redo.
step 1: claim after fresh-head check, writing claimed_by and claimed_at before any work, with held_on named when config or standards source is missing or drifted
step 2: claim guard test ! -e plus config root resolving to the target refuses an existing root or a config pointing elsewhere, closing the r1 overwrite hole, otherwise CANCELLED
step 3: write the exact root shape, schema compartments/3, units empty, four standards groups copied whole, music null, no schema_version and no timing offsets copied in; steps sum 1+0.5+3+1+1.5+1=8 equals estimated_minutes 8
step 4: run video-root and bound until both exit 0, binding the config root to the created file and running the compartments core on this file, a missing root refused not skipped
step 5: empty-play through the compartment player, then the note recording empty_play yes with player, created_sha and config_sha, so the reviewer can rerun the same play from fresh git
step 6: seal with readback at remote head, note inside target_files, may_create_paths narrowed to the root keys, and git_schema refusing unit files created by this instance
deliverable 1: video-root planted-fail: root with one unit pointer, junk music, a beats key with start_s and a tampered visual standards group refused exit 1 naming keys, units, music and standards findings; correct empty root exit 0
deliverable 2: bound planted-fail: config root naming other.json while target was root.json refused exit 1, and a missing target file refused exit 1; bound with config root equal to the created file exit 0
deliverable 3: empty-play planted-fail: root pointing at absent.json refused exit 1 with the player ENOENT named; correct empty root played exit 0, units 0 duration 0.0000
deliverable 4: hq note test -s planted-fail: whitespace-only note passed exit 0 on size alone, proving non-emptiness only and leaning on deliverable 5 to refuse that same note
deliverable 5: note check planted-fail: whitespace note refused exit 1 for missing instance and keys, correct note exit 0, but player x with created_sha not-a-sha and config_sha also-not passed exit 0, so the recorded shas are presence-checked, never verified
standards: S3 S2 S1 structure group: video.json points to unit files (S3), audio is the only stored time so no beats, scenes or time keys in the root (S2), standards groups copied whole into JSON (S1)
deps: OPS-PLAN-DAY produces the per-video config and standards source DONE at sha; OPS-INSTANCE-CREATE mints the instance; UNIT-CREATE consumes the empty pointer list this root creates
verdict: change
change: verify note sha values: created_sha and config_sha must be full shas matching the created root file and the config at source sha (extend the note check or add a record-sha-full style deliverable), or drop both keys and let the seal commit carry the proof, because the planted fake-sha note passed exit 0
