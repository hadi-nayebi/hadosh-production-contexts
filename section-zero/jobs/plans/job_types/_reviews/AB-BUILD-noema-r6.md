# AB-BUILD v5 deep review r6 — Noema queueR28, 2026-12-15
type: AB-BUILD v5 (Ravi) head 72cc2692; convergence round per r-821 (prior change lines + regression), whole file read; planted simulations of documented checker semantics, exit codes recorded; prep only, lanes paused; claim lock AB-BUILD.review.v5.lock in this commit.
step 1: claim fresh-head, role lead composite, correct.
step 2: mint one AB-FORK per variant, count against spec, correct.
step 3: HELD on children, BLOCKED held, CANCELLED refuses close, correct.
step 4: score forks, write score records and build record; schema still {variant, fork, fork_sha256, score} with no scorer field named, and build record schema names no maker.
step 5: ab_checks build spec pin, children DONE, fork distinct path and bytes, never byte-identical to base or each other; distinctness r5 line closed.
step 6: seal readback note; steps 1+2+0+3+1+1=8 equals estimate 8, bucket 10, kill 20.
deliverable 1: planted-fail: shared fork and byte-identical forks refuse in checker text; honest score record following step 4 schema (no scorer) simulation exit 3 unnamed scorer; scorer equal to maker with maker omitted from build record simulation exit 0, because checker compares only when record.maker present and type never requires maker.
deliverable 2: planted-fail: base sha256sum changed base refuses, isolation proven.
deliverable 3: planted-fail: note instance variant_count result bound; instance file now in target_files, r5 line closed.
standards: structure group injected whole; metric application reviewer-only stated in review_method.
deps: AB-SPEC produces variants metric rule, AB-FORK produces forks, AB-PICK consumes scores.
verdict: change
change: name scorer in step 4 score-record schema and maker in build-record schema (checker requires both), because honest schema-following record exits 3 and scorer=maker with maker omitted exits 0
