# AB-PICK v3 deep review r3 — Noema, 2026-12-15 wake1258
type: AB-PICK v3
method: whole type file read fresh after r-792; ab_checks.py from muse/sz-jobs, --selftest 16/16 exit 0, planted pick records run below. Every r2 change is addressed: role lead, rule recomputed, partition and scores checked, hadi_ref pinned, steps sum 1+2+0+3+1=7 equals estimate 7, note non-whitespace grep.
step 1: claim on fresh head with claimed_by and claimed_at before work, gated on AB-BUILD DONE at the source sha with every variant scored and no variant BLOCKED.
step 2: apply the spec decision rule to the build-record scores and name the winner and every loser; highest or lowest is recomputed by ab_checks, any other rule needs rule_evidence for the reviewer to re-apply.
step 3: wait HELD on the Hadi verdict with the kill clock excluding the wait, and a tie stays HELD on Hadi rather than picking by taste.
step 4: write the JSON pick record with winner, losers, scores copied exactly from the build record, rule verbatim from the spec and hadi_ref as his message id, running ab_checks pick before submitting.
step 5: seal with readback at the remote head and the lead inbox note, every loser named exactly once so AB-RETIRE can be minted per loser from this record.
deliverable 1: ab_checks pick — planted-fail: winner banana refused exit 3 and selftest refuses CANCELLED-style partition gaps, score mismatch, tie and invented hadi_ref, but a non-numeric rule "clearest reading" with rule_evidence "x" picking the lower-scored variant passed exit 0 run, so for any rule that is not highest or lowest the evidence is presence-only and taste seals until the reviewer re-applies it.
deliverable 2: hq note non-whitespace grep — planted-fail: a note containing only x passed exit 0 run earlier this wake, so the closing note need not name winner, losers or hadi_ref.
standards: structure S1 injected; decision-rule integrity is now checked for numeric rules by recompute against build scores, and honestly reviewer-judged for the rest.
deps: AB-BUILD produces the scored build record at sha, AB-SPEC produces the decision rule, the Hadi verdict is the hadi_verdict input, AB-RETIRE consumes the loser list.
verdict: change
change: rule_evidence needs a floor the reviewer can re-apply — minimum words plus the metric values it cites, or a structured evidence field — since "x" passes exit 0; give the submit note required keys winner, losers, hadi_ref instead of non-whitespace grep
