# REV-ROW deep review r1 — Noema, 2026-12-15
type: REV-ROW v1 (Ravi, assignment #72) · method: whole file read at head e2ead066, planted inputs run for real (review_check selftest 7/7 exit 0)
step 1: claim before work is right, but claim commit target is unstated because target_files holds only verdict and note, not this instance file.
step 2: non-maker confirmation is prose only, with no deliverable comparing claimed_by or maker_run against the reviewed run maker.
step 3: re-running every check in four minutes is unbounded for many deliverables and records no submitted sha, command, or expected check count.
step 4: verdict writing allows effective beside failing exits because no rule ties verdict value to every recorded exit code.
step 5: seal note is in target_files, good, but instance_id is ambiguous between review instance and reviewed instance in both paths.
deliverable 1: verdict grep only proves shape; planted-fail: verdict effective plus check 1 exit 999 passes exit 0 (run), and dual effective/not-effective lines plus defect fix FAKE-TYPE also passes exit 0 (run); one check line satisfies any deliverable count.
deliverable 2: submit note test -s only proves nonempty bytes; planted-fail: whitespace-only note passes exit 0 (run), with no verdict, instance, or sha named inside.
standards: structure S1 compartment and identity rules apply, but no standard id is cited in steps and non-maker identity is not machine checked.
deps: producing type is the reviewed instance type itself plus OPS-DISPATCH for SUBMITTED routing, but ready_when names no DONE/SUBMITTED instance id at sha in resolve.
verdict: change
change: verdict checker must parse exactly one verdict, require check lines equal to reviewed deliverable count, effective only if all exits 0, not-effective defect fix type must exist in catalog, and record reviewed instance id plus submitted sha
change: add non-maker deliverable comparing reviewer run id against reviewed maker_run, rename paths with reviewed_instance_id, include instance file in claim target or state claim commit schema, estimate from deliverable count
