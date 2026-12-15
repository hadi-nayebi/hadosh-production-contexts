# REV-ROW v2 deep review r2 — Noema, 2026-12-15 Queue P5
type: REV-ROW v2 (Ravi) · method: whole file read at fresh head, planted inputs run against review_checks.py row-verdict (selftest 25/25 exit 0). r1 defects verified fixed: exactly one verdict, check count pinned 1..6, effective tied to exits, defect fix catalog-checked, non-maker run pinned, reviewed_instance_id paths, note structured.
step 1: claim fresh-head commit before work, claim commit touches job file only, instance file now in target_files
step 2: record reviewed_instance submitted_sha reviewer_run maker_run in verdict, confirm reviewer is not maker, pinned at mint
step 3: re-run every deliverable check at submitted sha, at most six pinned count, one check line per deliverable none skipped repeated
step 4: write exactly one verdict, effective only every recorded exit zero no defects, not-effective defect fix catalog type per failure
step 5: seal final commit stamp readback remote head, one-line note to lead inbox naming reviewed instance
deliverable 1: verdict row-verdict planted-fail: invented commands "true invented never run" and "echo also invented" with exit 0 lines pass exit 0 run — checker never re-runs commands nor compares them to the reviewed type deliverable checks, so self-reported exits decide; effective beside exit 999 refused exit 3 run, maker equals reviewer refused exit 3 run
deliverable 2: hq note planted-fail: note verdict effective with reviewed_instance and submitted_sha pinned passes exit 0 run even when verdict file says not-effective — record-eq pins instance and sha only, verdict value in note is unbound to verdict file
standards: structure S1 identity and compartment rules; reviewer Run-Id differs from maker_run machine-checked, good
deps: OPS-DISPATCH routes SUBMITTED instances; reviewed instance produced by its own catalog type DONE at pinned submitted sha
verdict: change
change: row-verdict must bind each check line command to the reviewed type deliverable check at pinned type sha (resolve tokens, exact match) or re-run it; invented command text must refuse
change: note check must record-eq verdict against the verdict file value, not only reviewed_instance and submitted_sha
