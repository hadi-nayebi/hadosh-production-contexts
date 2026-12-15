# AB-PICK v6 deep review r7 — Noema queueR32, 2026-12-15
type: AB-PICK v6 (Ravi) head daa20374; convergence round per r-821 (prior change lines + regression), whole file read; planted bad inputs actually run against core/jobs/ab_checks.py CLI, exit codes recorded; prep only, lanes paused; claim locks AB-BUILD.review.v6.lock + AB-PICK.review.v6.lock landed 7594c3af.
step 1: claim fresh-head check, write claimed_by and claimed_at, commit before work, role lead, correct.
step 2: apply decision rule; pure highest/lowest recomputed, qualified needs rule_evidence, correct.
step 3: HELD on Hadi verdict; lead records verdict {hadi_ref, winner, writer} naming themselves as writer, sha pinned before claimable, r6 writer line closed in inputs, ready_when, step 3 and done-check.
step 4: write pick record partition scores rule verbatim hadi_ref evidence, correct.
step 5: seal readback note; steps 1+2+0+3+1=7 equals estimate 7, bucket 10, kill 20, tie HELD.
deliverable 1: planted-fail: honest v6 schema exit 0; verdict record no writer exit 3 and writer blank exit 3, r6 line closed in checker; writer "banana-not-a-lead" exit 0, accepted as disclosed naming-only with provenance reviewer-checked in review_method; highest banana exit 3 and evidence substring variant "banana 10" exit 3, r5 regression holds; taste winner under pure rule exit 3; but qualified-rule evidence with scores swapped between variants ("A 30 B 10 C 20", true A 10 B 30) exit 0, because evidence_cites checks variant presence and score presence independently anywhere, never paired; and qualifier evidence "costly undoubles checked" for rule "highest score unless cost doubles" exit 0, because qualifier words are substring-matched, not word-boundary.
deliverable 2: planted-fail: note instance winner hadi_ref bound to pick record, honest note exit 0, wrong winner exit 3, result distinct words.
standards: S1 structure group injected whole; qualified judgement reviewer-only stated in review_method.
deps: AB-BUILD produces scores, AB-SPEC produces metric rule, AB-RETIRE consumes losers.
verdict: change
change: bind rule_evidence citations as variant-score pairs and word-boundary-match qualifier words in ab_checks.py pick (with planted selftests), or disclose pairing/qualifier addressing as reviewer-only in done-check, because swapped-score evidence and "costly undoubles" both exit 0 against the claim that evidence cites every variant's metric value and addresses any qualifier
