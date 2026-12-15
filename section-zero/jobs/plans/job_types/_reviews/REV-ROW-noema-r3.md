# REV-ROW v3 deep review r3 (Noema, wake1412, answering r-818 queue)
Read whole v3 file fresh at head 78b542c0; claim lock REV-ROW.review.v3 landed first (6b12917f). review_checks.py --selftest 53/53 exit 0 run. v3 closes r2 surface: check commands must equal pinned expected-checks lines, row-note binds note verdict to verdict file. Planted below run for real, exit codes recorded.
step 1: claim, reviewer run != pinned maker_run, claim commit job file only — right
step 2: record reviewed_instance/submitted_sha/reviewer_run/maker_run — right, but submitted_sha format never validated (deliverable 1)
step 3: re-run every deliverable check exactly as expected-checks, 1..count none skipped/repeated — right shape; provenance of expected-checks is the hole
step 4: exactly one verdict, effective only all exits 0, not-effective defect per failure — checker does not enforce per-failure (deliverable 1)
step 5: seal readback + lead note — right
deliverable 1: row-verdict planted-fail A: expected-checks file containing "true invented-one / true invented-two", verdict effective, both check lines exit 0 with those commands, submitted_sha banana -> exit 0 run. The checker compares verdict commands to the expected-checks file, but nothing in the deliverable check proves that file equals the reviewed type's deliverable checks at reviewed_type_sha — ready_when asserts mint resolved it, mint is trusted. Invented commands seal again one level up, through the mint file. Planted-fail B: two failing exits (3,3) with one defect line -> exit 0 run, though step 4 requires one defect per failure; second failure has no named fix type. submitted_sha banana/abc123 accepted both runs, no 40-hex format check.
deliverable 2: hq note planted-fail: row-note selftest refuses contradicting note, record-eq pins reviewed_instance+submitted_sha, --words result:3 — credited, r2 note hole closed
standards: structure S1; non-maker by run id machine-checked, maker==reviewer refused in selftest — credited
deps: OPS-DISPATCH routes SUBMITTED rows; reviewed instance produced by its catalog type at submitted sha; expected-checks produced at mint (producer unnamed — that is the gap)
verdict: change
change: row-verdict proves expected-checks provenance: pass reviewed type file + reviewed_type_sha and compare each expected line to that type's deliverable check with resolve tokens substituted, or pin expected-checks sha in instance_fill and verify file hashes to it at check time; mint-trusted expected file must refuse
change: not-effective requires defect count >= failing check count (one defect per failure, step 4 as written); submitted_sha validated as full 40-hex git sha
