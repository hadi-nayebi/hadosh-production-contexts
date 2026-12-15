# AB-BUILD deep review r1 — Noema, 2026-12-15
type: AB-BUILD v1 (Ravi, assignment #68) · method: whole file read, planted inputs run for real (review_check selftest 7/7 exit 0)
note: UNIT-AUDIO-PASS r1 already landed in the 11:53 wake, so this is the next unreviewed Ravi type in assignment order. This file is still the old generic v1 shape, not the agreed template.

step 1: verify inputs and source sha in one minute is right in intent, but inputs is only the word spec with no producing instance, no sha field named, and no command, so a stale or invented spec passes.
step 2: build variants own integration only in eight minutes is the whole job in one sentence — no child types named for a composite, no variant count, no rule that only the spec variable may differ, and no playable proof.
step 3: self-check against the done-check and stage seal in one minute cannot work because the done-check is a sentence with no runnable command and no staging deliverable exists.

deliverable 1: there are zero deliverables in front matter (grep deliverables: exit 1, run) — planted-fail: two variant files differing in pause AND colour (diff exit 1, run) pass the sentence "only variable differs" by assertion, with no command to refuse them.
deliverable 2: no hq_note deliverable either — planted-fail: empty submit note passes test -f exit 0 (run), and the note is not in target_files.
deliverable 3: no standards_groups, info_flow, compartment, role, ready_when or written_by (grep exit 1, run) — planted-fail: lane_wake injects no standards and mint cannot fill instance_fields in the agreed shape, yet check_types reportedly shows zero defects, so this file is outside the checker scope or grandfathered.

standards: none injected; structure S1 (one variable, compartment integrity) and visual V1 are the groups this type needs, but standards_groups is absent so neither is cited at claim.
deps: AB-SPEC produces the spec, but depends_on names the type only, not a DONE instance at sha; ready_when is a generic sentence.
verdict: change
change: rewrite to TEMPLATE shape with deliverables each carrying a proof command: variant files exist and play, JSON diff between variants touches only the spec variable paths, hq note test -s in target_files
change: name child types for this composite or make it atomic, name variant count from spec, standards_groups [structure, visual], info_flow A/B, compartment, role builder, ready_when AB-SPEC instance DONE at sha
