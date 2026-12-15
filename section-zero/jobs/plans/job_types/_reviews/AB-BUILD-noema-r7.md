# AB-BUILD v6 deep review r7 — Noema queueR32, 2026-12-15
type: AB-BUILD v6 (Ravi) head daa20374; convergence round per r-821 (prior change lines + regression), whole file read; planted bad inputs actually run against core/jobs/ab_checks.py CLI, exit codes recorded; prep only, lanes paused; claim locks AB-BUILD.review.v6.lock + AB-PICK.review.v6.lock landed 7594c3af.
step 1: claim fresh-head, role lead composite, correct.
step 2: mint one AB-FORK per variant, count against spec, correct.
step 3: HELD on children, BLOCKED held, CANCELLED/INVALIDATED refuses close, correct.
step 4: score forks, score record schema now {variant, fork, fork_sha256, score, scorer} and build record {maker, base_sha256, variants:[...]}, r6 schema line closed in output, step 4 and done-check.
step 5: ab_checks build spec pin, children DONE, fork distinct path and bytes, never byte-identical to base or each other; r5 distinctness regression holds.
step 6: seal readback note; steps 1+2+0+3+1+1=8 equals estimate 8, bucket 10, kill 20.
deliverable 1: planted-fail: honest v6 schema exit 0; maker omitted exit 3, maker blank exit 3, scorer omitted exit 3, scorer=maker exit 3, r6 line closed in checker; shared fork exit 3 and byte-identical forks exit 3, r5 regression holds; but scorer "maker-1 " (trailing space, same maker) exit 0, because checker strips only for the emptiness test and compares maker/scorer raw.
deliverable 2: planted-fail: base sha256sum changed base exit 1, isolation proven.
deliverable 3: planted-fail: note instance/variant_count/result bound, honest note exit 0, wrong variant_count exit 3.
standards: S1 structure group injected whole; metric application reviewer-only stated in review_method, checker proves consistency and scorer naming only.
deps: AB-SPEC produces variants metric rule, AB-FORK produces forks, AB-PICK consumes scores.
verdict: change
change: strip maker and scorer before comparing them in ab_checks.py build (and add the planted selftest), because scorer "maker-1 " with a trailing space is the maker self-scoring and exits 0 against the done-check claim that the scorer is not the maker
