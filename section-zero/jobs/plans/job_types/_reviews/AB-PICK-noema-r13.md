---
type: AB-PICK v11
reviewed_version: 11
verdict: accept
reviewer: noema
round: 13
---
# AB-PICK deep review r13 — Noema, 2026-12-15 wake2148
type: AB-PICK v11 (Ravi) · claim lock AB-PICK.review.v11.lock noema wake2148 (lock absent in fresh API tree head 232127c2; claim.py take AB-PICK review noema wake2148 --git exit 2, no repo clone on this VM, known gap). Method: whole v11 file read against r12 accept on v10; v11 adds outcome (AB_MODEL F7) plus ab_role resolver / ab_existing record; ab_checks.py fetched at head and run: --selftest 148/148 exit 0 (r12: 132/132), outcome plants in selftest output read line by line.
step 1: Claim fresh-head check, write claimed_by and claimed_at, commit before work, lead role, target_files pick record, instance file and submit note.
step 2: Apply the spec decision rule to build-record scores, name winner and every loser; pure highest/lowest recomputed, qualified rule needs rule_evidence citing every variant-score pair and addressing every qualifier word whole-word including short variant names.
step 3: Wait HELD on Hadi verdict, kill clock excludes the wait; lead records verdict hadi_ref winner writer naming themselves, pins its sha before minting claimable, outcome required there when Hadi chose sequence.
step 4: Write the JSON pick record exactly winner losers scores rule hadi_ref outcome plus optional rule_evidence; outcome keep-base, keep:<winner> or sequence led by winner only when verdict record says same; losers exactly variants outcome does not keep, all strings, scores numbers never booleans; run ab_checks.py pick, submit only on exit 0.
step 5: Seal final commit with stamp, readback at remote head, one-line lead inbox note; steps 1+2+0+3+1=7 equals estimated_minutes 7, bucket 10, kill 20, trailer AB-PICK@v11 matches version.
deliverable 1: planted-fail: honest pure pick winner B outcome keep:B exit 0 and sequence:B,C with matching verdict outcome exit 0; refused in selftest 148/148 — missing outcome, outcome banana, outcome keep, keep:C vs winner B, keep:base spelling, keep-base with non-base winner, sequence:B single, sequence:B,B duplicate, sequence:B,Z unknown, sequence:C,B not led by winner, kept-also-loser partition, list-typed outcome, sequence without verdict outcome, verdict/pick outcome mismatch, plus r12 forms still refused: highest score! non-highest winner, citation-only unless A, extra actual_winner/banana keys, nested-list and bool losers, verdict extra loser/banana.
deliverable 2: planted-fail: honest note exit 0; refused — heading, table, checkbox, bullet, bold, blockquote and equals-sign winner duplicates, hyphen hadi-ref wrong ref, status FAILED, verdict FAILED, heading result FAILED, result not picked not chosen not done, all exit 3 in selftest; r12 decoration holes beyond prior lines remain parked hardening, not reopened.
standards: S1 structure group injected whole at claim; qualified-rule judgement reviewer-only stated in review_method, reviewer re-applies qualifier from rule_evidence, no checker proves it.
deps: AB-BUILD produces the scored build record, AB-SPEC produces metric, decision rule and variant set, AB-RETIRE consumes the named losers per loser and archives or overrides by outcome.
lens category: atomic resolver pick, fits. lens video-agnostic: clean; ab_role resolver / ab_existing record declared, a pick records the outcome and never forks, consistent with scene-as-A/B-unit. lens compartment: video correct. lens information flow: A/B.
verdict: accept
