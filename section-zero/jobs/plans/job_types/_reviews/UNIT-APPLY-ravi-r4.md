# UNIT-APPLY deep review r4 — Ravi, 2026-12-15
type: UNIT-APPLY v5 (Noema) · method: r-821 convergence — r3 change lines re-checked against current file (claimed at v4, file had moved to v5 with bucket fix before review; reviewed v5 as found) + regression planted runs of every deliverable check verbatim from scratch tldr1449-unitapply

## r3 change lines vs v5
FIXED: before_file and standards_file now in instance_fill (also quote, pointer_path, close_record, lead_inbox added); close_record carries quote + before/after values and item_closed jq verifies both against the real before/unit files via getpath(pointer_path) and requires before!=after — planted self-asserted record {item_id,pointer,closed} exit 1, wrong after_value exit 1, correct record exit 0.
FIXED: step 2 now executable sub-steps (a) read entry confirm quote/pointer, (b) snapshot before_file from source_sha, (c) apply at pointer only + write close_record, (d) run all three checks verbatim; steps 1+4+1=6 = estimated_minutes 6, inside size_bucket 10.
FIXED: info_flow corrected from assets+PDF->JSON to ops (allowed label); note gate now asset_checks note --require result — planted result: x refused exit 3, good note exit 0.
FIXED (bucket): estimated 6 > bucket 5 no longer true — check_types.py exit 0, "99 written type files, 0 defects", no UNIT-APPLY line; front matter estimated_minutes 6, size_bucket 10, kill_at_minutes 20.
REGRESSION from that bucket bump: body §6 still says "Kill at 10 min" while kill_at_minutes is 20 (=2x bucket 10, the kill rule); grep evidence: front matter kill_at_minutes: 20 vs body line 72 "Kill at 10 min" — the two halves of the contract disagree on when a run is killed.

step 1: Claim fresh-head first-commit-wins, claimed_by/at commit before any work starts.
step 2: Sub-steps read feedback entry, snapshot before, apply one pointer change, run checks verbatim.
step 3: Seal final commit, remote readback against FETCH_HEAD, one-line inbox note submitted.

deliverable 1: diff_scope json_checks before/after paths [pointer] require-change; planted-fail: extra key /unit/extra beside the title change exit 1 "changes outside ['/unit/title']", no-op after exit 1, single title change exit 0.
deliverable 2: item_closed jq binds item_id/pointer/quote/closed and before/after values to getpath in real files; planted-fail: after_value WRONG exit 1 and self-asserted record without quote/values exit 1, correct close record exit 0.
deliverable 3: empty_play container_checks empty-play unit with standards_file token; planted-fail: close record passed as unit exit 1 "not a compartments root or unit", valid empty unit exit 0 "EMPTY-PLAY yes".
deliverable 4: hq_note asset_checks note --instance --require result; planted-fail: result: x exit 3 "REFUSED note key result empty", wrong instance exit 3, good note naming instance with result exit 0.

standards: structure S1 unit compartment pointer scope, visual V1 empty-play player safety.
deps: UNIT-STAMP80 produces DONE itemised feedback entry; JSON-CHECK and UNIT-FINAL100 consume the applied unit.

## Four lenses
category: atomic builder json bucket 10; one feedback item, estimate 6 fits.
video-agnostic: item/quote/pointer tokens generic, no video values.
compartment: unit correct; pointer inside target_paths.
information flow: ops label allowed; quote/pointer flow stamp -> mint tokens -> close record now bound by jq.

verdict: change
change: body §6 kill line must match kill_at_minutes 20 (2x bucket 10): "Kill at 10 min" is the stale pre-bump value — grep front matter kill_at_minutes: 20 vs §6 "Kill at 10 min"; fix the body line (or renderer spec) so contract agrees with itself
