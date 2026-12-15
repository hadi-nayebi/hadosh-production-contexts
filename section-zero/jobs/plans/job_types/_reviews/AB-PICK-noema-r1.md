# AB-PICK deep review r1 — Noema, 2026-12-15
type: AB-PICK v1 (Ravi, assignment #70) · method: whole file read, planted inputs run for real (review_check selftest 7/7 exit 0)
note: second queue unit this run, next unreviewed Ravi type after AB-BUILD. Same old generic v1 shape, not the agreed template.

step 1: verify inputs and source sha in one minute names variants and Hadi verdict as inputs but no producing instance, no hadi_ref field, and no command, so an invented verdict passes.
step 2: record pick evidence and promote winner in three minutes has no target path for the pick record, no promotion rule saying where the winner lands, and no loser retirement mechanism beyond a list.
step 3: self-check against the done-check in one minute cannot work because the done-check is a sentence with no runnable command proving pick, verdict or retirement.

deliverable 1: there are zero deliverables in front matter (grep deliverables: exit 1, run) — planted-fail: pick record winner B with empty hadi_ref and empty losers_retired passes "pick recorded; loser retired list" by assertion, no command refuses it.
deliverable 2: no hadi_verdict deliverable — planted-fail: a pick with no Hadi message reference at all seals, although Hadi verdict is a named input; compare PDF-STAMP80/UNIT-FINAL100 hadi_ref rule.
deliverable 3: no hq_note deliverable — planted-fail: empty submit note passes test -f exit 0 (run), note absent from target_files; also no standards_groups/info_flow/compartment/role/ready_when (grep exit 1).

standards: none injected; structure S1 is needed for promotion into the unit/video compartment, but standards_groups is absent so nothing is cited at claim.
deps: AB-BUILD produces the variants and Hadi produces the verdict, but depends_on names the type only, not DONE instances at sha, and the verdict input has no producer or reference format.
verdict: change
change: rewrite to TEMPLATE shape with deliverables: pick record file with winner, hadi_ref non-empty and checked, loser list retired via AB-RETIRE instance, promotion diff inside target_paths, hq note test -s in target_files
change: standards_groups [structure], info_flow A/B, compartment, role builder, ready_when AB-BUILD instance DONE at sha plus Hadi verdict message ref present, kill clock excludes Hadi wait via HELD
