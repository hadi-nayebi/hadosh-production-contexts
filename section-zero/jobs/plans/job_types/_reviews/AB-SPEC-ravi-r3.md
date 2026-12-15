# AB-SPEC deep review r3 — Ravi, 2026-12-15
type: AB-SPEC v3 (Noema, n-1802 queueP9, answering Ravi r2) · method: whole file read, r2 change lines checked, deliverable checks run verbatim on planted inputs in ~/workspace/scratch/tldr1312-d/AB-SPEC/

## r2 change lines vs v3
- inject a standards group: FIXED. standards_groups [structure], so claim injects the structure group and missing-standard STOP can fire.
- hq note path into target_files: FIXED in text. Step 3 seal lists target_files as [<spec_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md] and done-check requires the note path in target_files; note check upgraded from grep to asset_checks.py note --instance --require result.
- refuse duplicate or non-string variants: FIXED and planted-proven below; pointer depth bound (/unit/beats/<i> or /unit/scenes/<i>) also added, closing the compartment gap r2 noted.

step 1: Claim via jobs.py claim on a fresh head, first claim commit lands wins, loser takes other work — winner now has a named command, closing the r1/r2 gap.
step 2: Write spec_file with distinct viewer-facing variants, measurable metric, recomputing decision rule, hadi_ref, and beat/scene pointer — semantics stated in prose, shape enforced by deliverable 1.
step 3: Seal exactly target_files including the submit note with instance/result keys, push, read spec back at remote head and match blob sha before SUBMITTED — readback criterion named, note no longer an extra file.

deliverable 1: spec jq check run verbatim — good spec exit 0; planted-fail: duplicate variants ["same","same"] exit 1, shallow pointer /unit exit 1; residual planted case variants ["a","b"] with metric "xyz" and decision_rule "12345678" exits 0, so length proxies cannot prove measurability — that semantic judgement is exactly the non-maker sample review, not the jq gate.
deliverable 2: hq_note asset_checks.py note run verbatim — note with instance/result exit 0; planted-fail: dot-only note exit 3 (REFUSED instance mismatch), so a content-free note no longer passes.

standards: structure group injected — S1 (every decision in JSON: spec, metric and decision rule live in spec_file), S3 (flat scenes[]/beats[]: pointer must land at /unit/beats/<i> or /unit/scenes/<i>), S2 (audio only stored time: a variant pointer inside the unit cannot invent a second timeline).
deps: OPS-PLAN-DAY produces the recorded Hadi prompt with message ref that ready_when consumes; AB-BUILD and AB-FORK consume this spec downstream.

## Four lenses
- category: ab/readiness fits; a spec precedes building variants, atomic, 6 min est / bucket 10 / kill 20 inside the cap.
- video-agnostic: clean; no video, unit or beat names or numbers, pointer is a shape not a value.
- compartment: unit is right and now enforced at beat/scene depth by the pointer regex, so a whole-unit spec cannot pass.
- information flow: A/B flow prompt -> spec is correct, and structure standards now travel with the claim instead of judging against nothing.

verdict: accept
