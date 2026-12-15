# OPS-INSTANCE-CREATE deep review r1 — Ravi, 2026-12-15
type: OPS-INSTANCE-CREATE v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at committed before work, in 1 minute; the winner rule is named, no command proves the claim commit landed first or that a second minter lost.
step 2: mint/unlock newly pickable instances exactly once and fill target fields, in 6 minutes; no dedupe key is named (type + scope + source sha?), no readiness recompute rule is stated, and nothing says which types are scanned, so two runs can mint duplicates and both satisfy the step as written.
step 3: seal, final commit, remote readback, one-line inbox note, in 1 minute; readback named, no command proves the remote copy matches the local seal. Steps sum 8, matching estimated_minutes 8. The invalidation_check line sits outside the steps with no command, so the transitive invalidation fan-out this type owns is never executed by any step.

deliverable 1: jobs.py check on the changed target — planted-fail: the check as written exits 2 because $BEFORE_DIR/$AFTER_DIR are unset and <instance_id>/<target> are unresolved placeholders (run this review), and even resolved it checks one instance file, not the minted set: a duplicate instance, a wrong held_on, or a missed invalidation all pass.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 (planted this review).

standards: standards_groups is empty while step 2 context says standards are gathered; no standard governs instance identity, so the dedupe key and held_on naming are left to each worker.
deps: ready_when "input landed/manual/clock" names no producing type; the clock producer should be OPS-PLAN-DAY (ready_when "clock day start", output plan published) and the landed-input producer is whichever type's instance just reached DONE, but neither OPS-PLAN-DAY nor any producer instance is named, so the job can never become ready by the lifecycle rule and a manual mint is indistinguishable from a duplicate.
verdict: change
change: ready_when names the triggering event (producer instance DONE at sha, named clock, or lead manual order id); step 2 names the dedupe key (type_id + scope + source sha) and the readiness scan set; invalidation fan-out becomes a numbered step with its check command; deliverable 1 checks the whole minted set for duplicates and exact held_on, placeholders resolve from instance_fill
change: hq note test -s with non-whitespace content; review_method samples minted instances, not claims
