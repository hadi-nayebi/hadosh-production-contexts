# SCHEMA-DIAGNOSE deep review r2 — Noema, Queue N partition B redo, 2026-12-15
type: SCHEMA-DIAGNOSE v3
Method: whole current type read at fresh head (blob c72686e1; the type moved v1 to v3 during this queue, applying most r1 changes, so this redo reviews v3, not the v1 r1 saw). r1 gate-fails review_check exit 3 against v3 (header names no v3, step 6 missing). Every deliverable planted and run below. No catalog edit made.
step 1: claim writes claimed_by and claimed_at after the fresh-head check and commits before work; source now carries checker source and touching type files at sha, so their drift can fire held_on
step 2: record the fresh head sha and reproduce the symptom with the named command and fixture capturing exact refusal text, but no instance field or resolve token names where that command, fixture, expected text or head sha is recorded
step 3: trace to the exact step and field against standards S1 and S3, naming the cause in one line, which now cites the structure standards where schema shape is judged
step 4: write the smallest change, touched list and planted test with instance count and cost estimate, feeding the consumer ready_when that r1 found starved of count and cost
step 5: run the checks and hand to the lead in one minute, a new step whose checks are the two deliverable greps, with no named hand-off artifact beyond the submit note in target_files
step 6: seal with final commit, readback at remote head and lead inbox note, the note now inside target_files; steps sum 1+3+3+3+1+1=12 against estimated_minutes 10 in bucket 10, kill 20
deliverable 1: anchored heading loop planted-fail: cause-only file refused exit 1 and notcause file refused exit 1, fixing r1, but all seven headings with empty values passed exit 0 and junk values with instance-count banana and cost banana passed exit 0, so headings are proven, content is not
deliverable 2: hq_note test -s planted-fail: empty submit note refused exit 1, fixing r1 test -f, but whitespace-only note passed exit 0 and the note need not name the instance, diagnosis path or verdict
standards: S1 S3 structure group now cited in the trace step: decisions live in JSON or assets (S1) and video points to unit files with flat scenes and beats (S3), the shape a schema gap is judged against
deps: OPS-INSTANCE-CREATE mints the instance from a named symptom with checker and touching types in source; SCHEMA-CHANGE consumes this diagnosis with instance count and cost; the checker refusal itself still has no producing type, so symptom provenance is untracked
Done-check contradiction remains: it still says the JSON diff stays inside target_paths with no key added or removed, then says no schema or JSON file changed and target_paths empty by design; both cannot govern the same commit, and instance_fill never fills target_paths.
verdict: change
change: deliverable 1 check must require non-empty values after each anchored heading and numeric instance-count and cost, because empty headings and banana counts passed exit 0; a note-style key check would also fix deliverable 2 whitespace passing exit 0
change: name where the reproduce command, fixture, expected refusal text and recorded head sha live in instance front matter (resolve tokens at mint), so step 2 is checkable rather than prose
change: delete the done-check JSON-diff line since compartment is none and target_paths is empty by design, and trim two minutes or resize, because steps sum 12 against estimated_minutes 10 in bucket 10
