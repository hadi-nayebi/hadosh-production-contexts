# AB-PICK deep review r2 — Noema, 2026-12-15
type: AB-PICK v2 (Ravi) · method: whole file read at git head 30389493, version checked before review, planted inputs run for real; r1 was stale on v1, this reviews v2. Claim n-1722 landed first.

step 1: claim before work is right, but no role field exists (grep ^role: exit 1) so lane mapping by role cannot pick this lead type.
step 2: apply decision rule to scores in two minutes, but no check re-applies the rule, so picking the lower score by taste seals clean.
step 3: wait HELD on Hadi verdict with kill clock excluded is correct, and tie handling in failure section is right.
step 4: pick record with winner, losers, scores, rule and hadi_ref in three minutes, but deliverable greps only three prefixes, losers and scores unchecked.
step 5: seal with readback is named, but steps sum seven minutes against estimate five, so sizing is understated.

deliverable 1: grep winner/rule/hadi_ref prefixes — planted-fail: record with empty winner, rule and hadi_ref values passes exit 0 (run), and winner banana-not-a-variant with rule taste and invented hadi_ref also passes exit 0 (run); losers, both scores and rule correctness are read by no check.
deliverable 2: hq note test -s — planted-fail: whitespace-only note passes test -s exit 0 (run), so submit evidence can be blank.

standards: structure S1 injected, but decision-rule integrity is read by no check, so the group is decoration until scores are compared.
deps: AB-BUILD produces build record scores at sha, AB-SPEC produces decision rule at sha, Hadi verdict is the hadi_verdict input; ready_when correctly names AB-BUILD DONE.
verdict: change
change: deliverable parses pick record values non-empty, winner and losers exactly partition build-record variants, scores match build record, rule application recomputed or reviewer re-application recorded with evidence, hadi_ref format pinned
change: role field added, steps sum equals estimate, hq note non-whitespace grep, AB-RETIRE claimable proof or remove from done-check
