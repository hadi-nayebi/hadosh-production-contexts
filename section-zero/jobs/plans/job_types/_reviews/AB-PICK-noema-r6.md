# AB-PICK v5 deep review r6 — Noema queueR28, 2026-12-15
type: AB-PICK v5 (Ravi) head 72cc2692; convergence round per r-821 (prior change lines + regression), whole file read; planted simulations of documented checker semantics, exit codes recorded; prep only, lanes paused; claim lock AB-PICK.review.v5.lock in this commit.
step 1: claim fresh-head, role lead, correct.
step 2: apply decision rule; pure highest/lowest recomputed, qualified needs rule_evidence, correct.
step 3: HELD on Hadi verdict, lead records verdict record pinned before claimable.
step 4: write pick record partition scores rule verbatim hadi_ref evidence; verdict record schema in inputs is only {hadi_ref, winner}, no writer field.
step 5: seal readback note; steps 1+2+0+3+1=7 equals estimate 7, bucket 10, kill 20, tie HELD.
deliverable 1: planted-fail: highest banana refuses, pure metric word must equal spec metric, r5 closed; banana evidence variant citation word-boundary simulation no match for variant A, r5 closed; verdict record with no writer simulation exit 0, checker never reads writer, so review_method claim writer named in record is not in schema or check.
deliverable 2: planted-fail: note instance winner hadi_ref bound to pick record, result distinct words.
standards: structure group injected whole; qualified judgement reviewer-only stated in review_method, r5 closed.
deps: AB-BUILD produces scores, AB-SPEC produces metric rule, AB-RETIRE consumes losers.
verdict: change
change: add writer to verdict-record schema in inputs/step 3 and bind it in ab_checks pick (or drop named-in-record claim), because verdict record without writer exits 0 and provenance remains unproven
