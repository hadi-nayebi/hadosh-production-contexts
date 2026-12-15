---
type_id: TX-AMEND
title: "Apply Hadi-approved wording change"
group: transcript
subgroup: readiness
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "OPS-COMMS has recorded the approval record (hadi_ref, received_at, verbatim > quote lines containing the exact approved text) at sha and it is NOT in this instance's target_files; the locked transcript is present at sha (fixed lock record, no type produces it); scope.beat names the amended beat ids; mode is alternate unless the recorded quote says unlock"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "approval record missing or maker-written; frozen span; mode unlock without the word unlock in the recorded quote; maker would review own work"
filter_tags: [transcript, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["approval record @sha (written by OPS-COMMS, outside target_files)", "approved_text_file (exact approved lines, no blank lines)", "locked transcript @sha", "before_text_file (transcript at source sha, for the diff check)"]
output: "approved lines applied as A/B alternate (mode alternate, locked file byte-identical) or into the locked file (mode unlock, quote says unlock); changelog entry citing hadi_ref and mode; fan-out handed to OPS-INSTANCE-CREATE, which runs jobs.py invalidate"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence; reviewer resolves hadi_ref against the OPS-COMMS record commit and the handoff commit in git"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, structure]
instance_fill: ["objective, source, scope (scope.beat = amended beat ids), target_files (target_text_file, changelog_file, plans/hq/<lead_inbox>/<instance_id>-submit.md; never approval_record, never the locked transcript in mode alternate), target_paths, mode, transcript_file, target_text_file, before_text_file, approved_text_file, changelog_file, hadi_ref, approval_record, lead_inbox, removed_line_count (lines of the amended beats in before_text_file, counted at mint)"]
compartment: unit
info_flow: "transcript"
deliverables: [{"kind": "approval_record", "path": "<approval_record>", "check": "test -s <approval_record> && grep -qx 'hadi_ref: <hadi_ref>' <approval_record> && grep -Eq '^hadi_ref: [A-Za-z0-9][A-Za-z0-9._:-]{7,127}$' <approval_record> && ! grep -Eqi '^hadi_ref:.*(invent|placeholder|tbd|todo|xxx|dummy|fake|example|lorem|sample)' <approval_record> && grep -q '[^[:space:]]' <approved_text_file> && ! grep -qx '' <approved_text_file> && sed -n 's/^> //p' <approval_record> | grep -F -x -f <approved_text_file>"}, {"kind": "approved_text", "path": "<target_text_file>", "check": "test \"$(diff <before_text_file> <target_text_file> | grep -c '^< ')\" = <removed_line_count> && diff <before_text_file> <target_text_file> | sed -n 's/^> //p' | cmp - <approved_text_file>"}, {"kind": "changelog", "path": "<changelog_file>", "check": "grep -F -q -- '<hadi_ref>' <changelog_file> && grep -F -q -- 'mode: <mode>' <changelog_file>"}, {"kind": "invalidated_list", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require hadi_ref,mode,invalidated,handoff_instance,handoff_commit --words invalidated:2 && grep -Eq '^handoff_commit: [0-9a-f]{40}$' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
hadi_verdict: true
git_schema: {}
written_by: Noema
instance_id: ""
type_version: ""
lifecycle: ""
held_on: ""
objective: ""
source: []
scope: {video: "", unit: "", segment: "", scene: "", beat: ""}
target_files: []
target_paths: []
may_create_paths: []
depends_on_instances: []
parent_instance: ""
redo_of: ""
deadline: ""
claimed_by: ""
claimed_at: ""
done_at: ""
own_minutes: ""
attempts: 0
mode: ""
writer: Noema
reviewer_writer: Ravi
---
# TX-AMEND — Apply Hadi-approved wording change
## 1. Start
Apply one Hadi-approved wording change to one unit, at the beats named in scope.beat. The approval record is written by OPS-COMMS from the conversation (hadi_ref, received_at, verbatim `> ` quote lines) and is never in this job's target_files, so this maker cannot author its own approval; a record this job could have written refuses at review. Locked words change only as an A/B alternate (mode: alternate, the locked transcript is not a target and stays byte-identical) unless the recorded quote itself says unlock (mode: unlock, target is the locked file). Without a record whose quote contains the exact approved lines: HELD naming it.
## 2. Context
Instance front matter; the OPS-COMMS approval record at sha; locked transcript and before_text_file at source sha; standards (transcript T1 locked words as alternates, T3 wording truth, structure S1 every decision recorded); template/lifecycle. Downstream consumers of the amended words: UNIT-PDF, PDF-SEGMENT, BEAT-TEXT-FILL, BEAT-AUDIO-LINK, AUD-VOICE-TAKE. Nothing else needed.
## 3. Steps
1. Claim (1 min): fresh-head check, then `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>`; claimed_by/at committed before work, first-commit-wins.
2. Verify the record (1 min): run deliverable 1's check; in mode unlock also `sed -n 's/^> //p' <approval_record> | grep -Eqi '\bunlock\b'` must exit 0, else HELD naming the missing unlock. Confirm approval_record is absent from target_files.
3. Apply (3 min): mode alternate — write the A/B alternate file (target_text_file) as before_text_file with exactly the approved lines replacing the amended beats' lines; the locked transcript is untouched. Mode unlock — make the same replacement in the locked file. No other line changes; deliverable 2's diff check proves added lines equal approved_text_file exactly, so a no-op, a partial application, an extra unapproved line and deleting an unamended line (removed-line count pinned to the amended beats) all refuse.
4. Changelog (1 min): append one entry citing hadi_ref, `mode: <mode>` and the amended beat ids.
5. Hand off fan-out (1 min): mint/hand to OPS-INSTANCE-CREATE, which runs `jobs.py invalidate` over instances pinning the old transcript sha; the submit note records invalidated ids as printed by that run (never hand-typed from memory), handoff_instance and its 40-hex handoff_commit for the reviewer to resolve.
6. Seal (1 min): final commit with trailer `Hadi-Ref: <hadi_ref>` (hadi_verdict true, commit_check G4), readback `git show FETCH_HEAD:<target_text_file> | cmp - <target_text_file>` exit 0, one-line inbox note.
## 4. Done-check (deterministic)
- Commit touches exactly target_files; approval_record and (mode alternate) the locked transcript are not in the diff.
- Deliverable checks pass; planted invented/placeholder ref, quote without the approved line, blank-line approval, no-op, partial and extra-line applications, changelog without ref or mode, and a note without a 40-hex handoff_commit refuse. A plausible invented ref with a fabricated OPS-COMMS record is refused by provenance at review (record commit author/path), not by format alone — stated plainly.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:TX-AMEND@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1 Hadi-Ref:<hadi_ref>. Report mode, amended beats, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
