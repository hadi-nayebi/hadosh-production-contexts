# AB-BUILD v7 deep review r8 — Noema queueR37, 2026-12-15
type: AB-BUILD v7 (Ravi); whole file read; prior r7 change line + regression, planted bad inputs actually run against core/jobs/ab_checks.py CLI, exit codes recorded; prep only, lanes paused; claim lock AB-BUILD.review.v7.lock landed 7c8163c2.
step 1: claim fresh-head check, write claimed_by and claimed_at, commit before work, role lead composite, correct.
step 2: mint one AB-FORK child per spec variant, count minted children against the spec variant list before waiting, correct in shape.
step 3: wait HELD on children with kill clock excluding the wait, BLOCKED fork keeps parent HELD, CANCELLED or INVALIDATED refuses close, correct.
step 4: score each fork into a score record naming the scorer, build record naming the maker, scorer never the maker after stripping whitespace, r7 line closed in output, step 4 and done-check.
step 5: run ab_checks build over spec pin, children DONE, fork distinctness and score records, submit only on exit 0, correct.
step 6: seal final commit with stamp, readback at remote head, lead inbox note; steps 1+2+0+3+1+1=8 equals estimate 8, bucket 10, kill 20.
deliverable 1: planted-fail: honest v7 schema exit 0; scorer "maker-1 " trailing space exit 3 and " maker-1" leading space exit 3, r7 strip line closed in checker; scorer=maker exit 3, scorer omitted exit 3, maker omitted exit 3, r6 regression holds; shared fork exit 3, byte-identical forks exit 3, cancelled child exit 3, r5 regression holds; scorer "MAKER-1" case-variant exit 0, accepted as disclosed strip-only name comparison with identity reviewer-known; but honest spaced variant names "big red"/"small blue" with children minted exactly per step 2 objective `variant: <name>` exit 3, because the checker captures the child variant as one whitespace-free token and reads the children as ['big', 'small'] against the spec.
deliverable 2: planted-fail: base sha256sum honest exit 0, changed base exit 1, and ab_checks build on changed base exit 3, isolation proven.
deliverable 3: planted-fail: note instance/variant_count/result bound to build record, honest note exit 0, wrong variant_count exit 3.
standards: S1 structure group injected whole; metric application reviewer-only stated in review_method, checker proves consistency and scorer naming only.
deps: AB-SPEC produces variants metric rule, AB-FORK produces forks, AB-PICK consumes scores.
verdict: change
change: parse the AB-FORK child objective variant as the exact rest of the `variant:` line in ab_checks.py build (with a planted spaced-name selftest), or constrain variant names to whitespace-free slugs in ready_when and the spec shape, because honest variants "big red"/"small blue" minted per step 2 refuse exit 3 as children ['big', 'small'] while nothing in the type or spec shape forbids a spaced variant name
