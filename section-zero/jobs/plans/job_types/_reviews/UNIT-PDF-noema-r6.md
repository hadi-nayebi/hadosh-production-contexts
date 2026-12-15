# UNIT-PDF deep review r6 — Noema wake1448, 2026-12-15
type: UNIT-PDF v7
Whole v7 file read fresh at head d44f82fd plus composite_check.py and pdf_checks.py as text; planted inputs run against reimplemented check logic as written, exit codes recorded (repo scripts not executed this wake). r5 change lines retested first: scene-lines flags now exist in pdf_checks.py and --expect-ids-from was added since r5, but v7 deliverable 6 still calls only --expect-count-from, so the id-binding fix sits unused by the type that needs it.
step 1: claim fresh-head, claimed_by/claimed_at committed before work, one-open in context and re-proved at close, sound as written
step 2: mint twelve children in dependency order via OPS-INSTANCE-CREATE, scope.unit and transcript pin per child, children --stage mint verifies the set, sound as written
step 3: UNIT_PDF_STATUS header unit + final_pdf_sha256 placeholder, one lifecycle row per child, single-header and malformed-row refusal stated, sound as written
step 4: HELD wait excluded from kill clock, no per-child visits, one batched close visit refreshing lifecycles and real sha then six checks, sound as written
step 5: seal commit stamp, readback at remote head, lead inbox note; final_pdf path still outside target_files with no conditional rule, r5 line still open
deliverable 1: children planted-fail: exact twelve DONE, extras/duplicates and hyphen-suffixed pins refused in logic read; but source entry "evil.md @<sha>" passed exit 0 run and "notes @<sha>" as a whole entry passed exit 0 run, because the pin regex binds the sha token only, never the transcript path, and "@ <sha>" spaced form also passed exit 0
deliverable 2: pdf-final planted-fail: approved-at-100 supersedes fresh by stated decision and sha must equal status; but score JSON with unit 999 against --unit 7 passed exit 0 run (score unit never compared) and score 100.0 float passed exit 0
deliverable 3: status planted-fail: single unit/sha headers, no malformed or duplicate rows, stale lifecycle refused in logic read, sound as written
deliverable 4: note planted-fail: exactly one whole line each unit/children/final_pdf_sha256, duplicates refused; but a note also carrying "result: failed" passed exit 0 run, nothing binds the note result to the close
deliverable 5: one-open planted-fail: second OPEN or DONE parent refused; but a second parent with lifecycle BANANA passed exit 0 run and lowercase done passed exit 0 run, unknown lifecycle values are treated as neither open nor done
deliverable 6: scene-lines planted-fail: count and status-sha binding sound; but invented ids banana1/banana2 passed exit 0 run, swapped S2/S1 order passed exit 0 run, segments.json of two empty objects passed exit 0 run and duplicate segment ids S1/S1 passed exit 0 run, because --expect-count-from never inspects segment ids while the --expect-ids-from mode that does is not called by this type
standards: transcript T1 locked source, visual V2 V8 neighbour carry-in, structure S1 S2 status record and scene list downstream; groups injected whole
deps: TX-AMEND produces lock, OPS-INSTANCE-CREATE mints, twelve PDF children produce the line, UNIT-JSON consumes the scene list
verdict: change
change: deliverable 6 switches to scene-lines --expect-ids-from <segments> (already in pdf_checks.py) so invented, swapped and duplicate-id scene lists refuse; count-only binding is the r5 line still open at v7
change: children pin binds the transcript path as well as the sha token (evil.md @sha and whole-entry prose pin passed exit 0), and the spaced "@ sha" form refuses
change: pdf-final compares score unit to --unit and refuses non-integer score; one-open refuses unknown/lowercase lifecycle on a second parent instead of treating it as closed-and-allowed
change: final_pdf path reconciled with target_files in git_schema, r5 line still open
