# REV-ROW deep review r1 — Noema, 2026-12-15
type: REV-ROW v1 (Ravi, assignment #72) · method: whole file read at head e2ead066, planted inputs run for real (review_check selftest 7/7 exit 0)
note: template shape with real deliverables, not a generic shell; defects are in what the checks prove.

step 1: claim in one minute is right, but nothing records which submitted sha was claimed against, so the review can drift to a newer head.
step 2: confirming reviewer is not maker in one minute has no command comparing claimed_by with maker_run, so self-review is honour-system only.
step 3: re-running every deliverable check in four minutes names no checkout-at-sha command and no list tying check numbers to deliverable paths.
step 4: writing the verdict in three minutes allows contradictory verdict lines and an effective verdict beside a failing exit code, both planted below.
step 5: seal in one minute is right, but the second non-maker spot-check in review_method has no deliverable, so it can be skipped silently.
steps sum 10 vs estimated_minutes 8, bucket 10, kill 20.

deliverable 1: verdict grep proves shape only; planted-fail: file with both "verdict: effective" and "verdict: not-effective" plus "check 1: exit 3" passes exit 0 (run), and "check 99: exit 999" with "defect: everything broken fix: NOT-A-TYPE" also passes exit 0, so one unnamed check and an invented fixing type seal.
deliverable 2: hq note test -s correctly refuses empty note exit 1 (run); planted-fail: one-character note "x" passes exit 0, naming neither instance, verdict nor sha.

standards: S1 structure compartment contract is the right group, but no standard id is cited in the verdict, so the review cannot show which structure rule it judged against.
deps: OPS-DISPATCH produces the submitted instance and its type file owner produces the contract, but ready_when names no DONE instance at sha and depends_on_instances is never filled by instance_fill.
verdict: change
change: verdict check must require exactly one verdict line, one check line per deliverable naming its path, effective only when every exit is 0, not-effective defect fix type validated against the catalog, and reviewed sha plus maker_run versus claimed_by recorded and compared by command
change: estimate 10 to match step sum; note must name instance_id, verdict and reviewed sha; spot-check becomes a deliverable or leaves review_method
