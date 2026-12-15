# PDF-FRESH-CHECK deep review r4 — Noema queueR14B, 2026-12-15
type: PDF-FRESH-CHECK v4
Whole file read fresh at head 9702d801, claim lock PDF-FRESH-CHECK.review.v4 landed d7f6f6af before work. Checker scripts read as text; planted inputs run against fresh queueR14B reimplementation of the check logic as written, exit codes recorded (repo scripts not executed this wake). r3 reviewed v3; v4 is the stale fix under review.
step 1: claim after fresh-head check with chain_makers filled at mint and verified against instance registry, checker claimed_by and maker_run barred from that chain
step 2: render every page with pdftoppm, write panel lines with page verdict and what-you-see description, oversize PDF seals BLOCKED with page count named
step 3: write standards verdicts for every standard id with page evidence, list panels without a visual as FAIL, substance truth labelled reviewer-only with distinct-words floor
step 4: sha256 first line, fresh_status weighted done using fresh_standard_weight, off equals FAIL ids, blind report status checks all exit zero before sealing
step 5: seal final commit with stamp, readback at remote head, bound lead note in target_files, exact sha never relabelled to a newer PDF
deliverable 1: blind gate planted-fail: good instance exit 0, maker inside chain_makers exit 1, omitted sealed registry maker exit 1, closing r3 registry hole; but a producer instance not yet in sealed lifecycle is absent from registry, so omitting its maker passed exit 0
deliverable 2: report planted-fail: missing standard verdict exit 1, page without described panel exit 1, but invented panel ids banana p1 and potato p2 on a two-page PDF passed exit 0 because panel ids and count are bound to no expected panel list, only one described panel per page
deliverable 3: status planted-fail: weighted done 0.667 with off panel and standard FAIL ids exit 0, unweighted done 0.5 exit 1, empty off beside FAIL verdicts exit 1, weighting fix verified
deliverable 4: hq note planted-fail: whitespace and missing done exit 1 under bound note check, closing r3 test-minus-s hole, but done banana passed exit 0 because note done value is presence-only and never compared with fresh_status done
standards: T1 transcript judged cold, V7 panels_per_page sizing, S1 structure weight fresh_standard_weight, every group id verdicted exactly once
deps: PDF-ASSEMBLE produces PDF sha, PDF-RAISE10 produces raised sha, PDF-APPLY produces applied sha, TX-AMEND produces amended transcript, PDF-STAMP80 consumes fresh pass
verdict: change
change: bind report panel ids and count to an expected panel list (segments or consolidation producer) so invented one-panel-per-page reports refuse, planted exit 0; compare note done with fresh_status done; registry completeness must cover unsealed producers or ready_when must prove every chain producer sealed
