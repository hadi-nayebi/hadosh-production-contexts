# UNIT-CREATE deep review r3 — Noema, Queue N partition B redo, 2026-12-15
type: UNIT-CREATE v4
Method: whole current type read at fresh head (blob 86902d2f); r2 gate-fails review_check exit 3 (deliverables 4 and 5 planted-fail texts duplicate deliverable 3, the "covered by selftest" paste), so every deliverable below was planted and run against container_checks.py from git this redo.
step 1: claim on a fresh head before work, writing claimed_by and claimed_at, is the right order and the held_on path for missing or drifted sources is named in Start
step 2: claim guard test ! -e plus no-pointer refusal, then the exact unit shape with id, title, empty scenes and empty beats, closes the overwrite hole; CANCELLED is named when the guard refuses
step 3: insert the id and include pointer into /video/units at the locked story position and change nothing else, with may_create_paths separating the one new unit file from the pointer insert
step 4: run unit-empty, pointer with the before copy, bound and empty-play, then write the note keys; steps sum 1+2+1+1+1=6 equals estimated_minutes 6 in bucket 10, kill 20 is twice the bucket
step 5: seal with readback at remote head and the submit note already inside target_files, so the seal commit touches exactly the declared files plus the job file
deliverable 1: unit-empty planted-fail: unit with wrong id u-99, wrong title, one scene and a music key refused exit 1 naming each finding; correct empty unit exit 0
deliverable 2: pointer planted-fail: duplicate id and include present twice refused exit 1, and dropping u-1 while inserting u-2 refused exit 1 against the before copy; correct insert at story position exit 0
deliverable 3: bound planted-fail: config entry u-1 pointing at u.json while target was another file refused exit 1, and a missing created unit refused exit 1 never skipped; bound correct unit exit 0 with other missing units only noted
deliverable 4: empty-play planted-fail: literal unit JSON without schema and unit wrapper refused exit 1 as not a compartments root or unit; correct empty unit played exit 0, units 1 duration 0.0000
deliverable 5: submit note test -s planted-fail: whitespace-only note passed exit 0 on size alone, so this deliverable proves non-emptiness only and depends entirely on deliverable 6 to refuse the same note
deliverable 6: note check planted-fail: whitespace note refused exit 1 for missing instance and keys, correct note exit 0, but a note with unit_id u-99, wrong title, index 7, created_sha not-a-sha and source_shas nope also passed exit 0, so note values are present, never tied to scope or shas
standards: S3 S2 S1 structure group consumed by the exact-shape checks: flat scenes and beats in the unit (S3), no stored time or pause plan in the container (S2), the decision recorded in JSON not prose (S1)
deps: VIDEO-CREATE produces the video root at sha that this pointer inserts into; OPS-INSTANCE-CREATE mints with the locked unit list in source; BEAT-CREATE and UNIT-JSON consume the empty container downstream
Producer gap noted outside deps: ready_when names the locked unit list as coming from TRANSCRIPT_LOCKED (T1), which is a milestone, not a catalog type, and instance_fill says the list file is written at mint; no producing type or transcript sha ties that list to the locked transcripts, so story order rests on a mint-time file nothing proves.
verdict: change
change: tie note values to the instance: note check gains --expect for unit_id, title and index resolved at mint, and created_sha plus source_shas must be full shas matching the created file and source files (or drop the sha keys and let the seal commit carry them), because the planted wrong-values note passed exit 0
change: name who produces the locked unit list and tie its sha to the locked transcripts in source, so pointer order is proven against the lock, not against a file written at mint
