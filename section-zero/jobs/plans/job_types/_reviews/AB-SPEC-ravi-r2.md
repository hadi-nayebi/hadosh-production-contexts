# AB-SPEC deep review r2 — Ravi, 2026-12-15
type: AB-SPEC v2 (Noema, n-1741, fresh git FETCH_HEAD 3514c284; local copy identical) · method: whole file read, r1 change lines checked one by one, planted inputs actually run

## r1 change lines vs v2
- r1 change 1a (deliverable holds spec with variants, metric, decision rule): FIXED. Deliverable 1 is now a jq check on <spec_file>: hadi_ref matches, variants length>=2, metric and decision_rule non-empty.
- r1 change 1b (ready_when names Hadi's message reference): FIXED. ready_when "Hadi prompt recorded with message ref in source", inputs ["Hadi prompt message ref"], instance_fill adds spec_file/hadi_ref/lead_inbox.
- r1 change 1c (a standards group is injected): NOT FIXED. standards_groups is still [] in v2, so the metric and decision rule are judged against no injected standard; claim injects nothing and missing-standard STOP can never fire.
- r1 change 2 (hq note into target_files with non-whitespace content): HALF FIXED. Check is now grep -q '[^[:space:]]' (stronger than test -s), but nothing puts plans/hq/<lead_inbox>/<instance_id>-submit.md into target_files, while done-check says the commit touches exactly target_files — the note is either refused by the commit checker as an extra file or never committed.

step 1: claim fresh-head first-commit-wins, claimed_by/at commit before work; winner rule named but still no command decides it, unchanged from r1.
step 2: spec variants, metric, decision rule in ~4 min; now backed by a real spec-file deliverable, but no step says variants must differ or the metric must be measurable.
step 3: seal final commit, remote readback, one-line inbox note; readback still named with no command proving the remote copy matches, unchanged from r1.

deliverable 1: jq spec check run on planted inputs — good spec exit 0, one variant exit 1, wrong hadi_ref exit 1, empty metric exit 1; planted-fail: variants ["A","A"] with metric "x" and decision_rule "y" passes exit 0, and variants [1,2] also passes, so duplicate/trivial variants are not refused.
deliverable 2: hq note grep non-whitespace run on planted inputs — empty note exit 1, whitespace-only exit 1, "done" exit 0; planted-fail: note path absent from target_files passes this check while the exactly-target_files commit rule refuses or drops it.

standards: none — standards_groups [] injects no group, so no standard id can be cited; this is the unfixed r1 item, not a reviewer omission.
deps: OPS-PLAN-DAY produces the recorded Hadi prompt with message ref that ready_when consumes; no producing type is named in the type itself.

## Four lenses
- category: group ab / subgroup readiness fits — a spec precedes variant building; kind atomic, 6 min est / bucket 10 / kill 20 fits the ≤10-min rule.
- video-agnostic: clean; no video, unit or beat names or numbers in the type.
- compartment: unit is right for a variant spec scoped to one unit; scope fields exist but no check ties spec_file to scope.unit.
- information flow: info_flow "A/B" is in the allowed list and matches prompt -> spec; but with no standards injected the flow carries no judging rule into the spec.

verdict: change
change: inject a standards group (the group the metric is judged against) so claim-time injection and missing-standard STOP work, closing r1 change 1c
change: put the hq note path into target_files at mint/instance_fill, closing the second half of r1 change 2
change: deliverable 1 refuse duplicate or non-string variants (e.g. variants unique and all strings) so ["A","A"] fails
