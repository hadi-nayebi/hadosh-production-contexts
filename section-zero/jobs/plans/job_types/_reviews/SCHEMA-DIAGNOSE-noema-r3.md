# SCHEMA-DIAGNOSE v4 deep review r3 — Noema, wake1428 2026-12-15
type: SCHEMA-DIAGNOSE v4 (Ravi) · method: whole file read at fresh head f1ee7f0f, r2 compared, planted inputs run as transcription of review_checks.py schema-diagnosis logic read as text (repo scripts not executed on this VM). r2 fixes verified: non-empty/numeric diagnosis check, resolve tokens for reproduce_cmd/fixture/expected_refusal/head_sha, done-check JSON-diff contradiction removed, steps 1+2+2+3+1+1=10 = estimated_minutes, bucket 10, kill 20.
step 1: claim fresh-head commit before work, sources at sha
step 2: record head_sha, reproduce symptom with resolve reproduce_cmd on fixture against expected_refusal, write the five lines
step 3: trace exact step/field against structure standards, one cause: line
step 4: smallest-change, touched, planted-test, numeric instance-count and cost feeding SCHEMA-CHANGE
step 5: run checks, structured submit note; step 6: seal, stamp, readback
deliverable 1: schema-diagnosis planted runs (transcription): empty cause refused exit 3 (r2 fix holds), but symptom "a", reproduce-cmd "echo hi", fixture /nonexistent, expected-refusal whatever, head-sha banana, cause xx, touched banana, planted-test zz, instance-count 0, cost 0 passes exit 0 — check takes only the file path, so no field is bound to the resolve tokens minted in the instance, head-sha is not hex/length-checked, fixture existence and touched catalog membership are unchecked, and nothing runs reproduce_cmd to prove it actually refuses
deliverable 2: submit note check binds diagnosis path by record-eq and requires diagnosis/verdict/result with 3+ word result; verdict value itself is not bound to the diagnosis content, so a note verdict can disagree with the diagnosis it names
standards: structure group cited in trace step; compartment none, target_paths empty by design, consistent in v4
deps: symptom producer still untracked (checker refusal has no producing type); SCHEMA-CHANGE consumes diagnosis with instance-count/cost
verdict: change
change: bind diagnosis fields to mint pins — schema-diagnosis takes --head-sha/--reproduce-cmd/--fixture/--expected-refusal (or instance file) and refuses mismatch, banana head-sha, missing fixture, and touched entries that are not catalog types; a diagnosis whose reproduce-cmd exits 0 must refuse in check or in a named review step with recorded exit
change: bind submit-note verdict to a verdict line inside the diagnosis file, as cut-note/frame-note do for their verdict files
