---
type_id: TX-AMEND
title: "Apply Hadi-approved wording change"
group: transcript
subgroup: readiness
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "OPS-COMMS has recorded the approval record (hadi_ref, received_at, verbatim > quote lines equal to the exact approved text, plus at most one lone unlock marker line) at approval_sha (40-hex commit sha in source, record bytes cmp-equal to git show approval_sha:approval_record) and it is NOT in this instance's target_files; the locked transcript is present at sha (fixed lock record, no type produces it); scope.beat names the amended beat ids, which form one contiguous span in before_text_file minted as amended_start_line (1-based first line) + removed_line_count (span length) — non-contiguous amended beats are never minted as one instance, split instead; mode is alternate unless the recorded quote says unlock"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "approval record missing or maker-written; frozen span; mode unlock without the word unlock in the recorded quote; maker would review own work"
filter_tags: [transcript, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["approval record @approval_sha (written by OPS-COMMS, outside target_files, bytes verified against git show)", "approved_text_file (exact approved lines = quote lines minus lone unlock marker, no blank lines)", "before_changelog_file (changelog at source sha, for the new-entry count)", "locked transcript @sha", "before_text_file (transcript at source sha, for the splice check)", "amended span minted at mint: amended_start_line + removed_line_count naming the one contiguous span of before_text_file the approved lines replace"]
output: "approved lines applied as A/B alternate (mode alternate, locked file byte-identical) or into the locked file (mode unlock, quote says unlock); changelog entry citing hadi_ref and mode; fan-out handed to OPS-INSTANCE-CREATE, which runs jobs.py invalidate"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence; reviewer resolves hadi_ref against the OPS-COMMS record commit and the handoff commit in git"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, structure]
instance_fill: ["objective, source, scope (scope.beat = amended beat ids), target_files (target_text_file, changelog_file, plans/hq/<lead_inbox>/<instance_id>-submit.md; never approval_record, never the locked transcript in mode alternate), target_paths, mode, transcript_file, target_text_file, before_text_file, approved_text_file, changelog_file, hadi_ref, approval_record, lead_inbox, amended_start_line (1-based first line of the amended beats' one contiguous span in before_text_file, counted at mint), removed_line_count (span length in lines, counted at mint), approval_sha (40-hex OPS-COMMS record commit), before_changelog_file, amended_beat_ids (comma-joined scope.beat ids, exact string)"]
compartment: unit
info_flow: "transcript"
deliverables: [{"kind": "approval_record", "path": "<approval_record>", "check": "test \"$(printf %s <approval_sha> | grep -Ec '^[0-9a-f]{40}$')\" = 1 && git show <approval_sha>:<approval_record> | cmp - <approval_record> && test -s <approval_record> && grep -qx 'hadi_ref: <hadi_ref>' <approval_record> && grep -Eq '^hadi_ref: [A-Za-z0-9][A-Za-z0-9._:-]{7,127}$' <approval_record> && ! grep -Eqi '^hadi_ref:.*(invent|placeholder|tbd|todo|xxx|dummy|fake|example|lorem|sample)' <approval_record> && grep -q '[^[:space:]]' <approved_text_file> && ! grep -qx '' <approved_text_file> && git show <approval_sha>:<approval_record> | sed -n 's/^> //p' | grep -vx 'unlock' | cmp - <approved_text_file> && test \"$(git show <approval_sha>:<approval_record> | sed -n 's/^> //p' | grep -cx 'unlock')\" -le 1 && { test \"<mode>\" = alternate || { test \"<mode>\" = unlock && git show <approval_sha>:<approval_record> | sed -n 's/^> //p' | grep -qx 'unlock'; }; }"}, {"kind": "approved_text", "path": "<target_text_file>", "check": "python3 plans/core/jobs/transcript_checks.py splice --before <before_text_file> --target <target_text_file> --approved <approved_text_file> --start-line <amended_start_line> --removed-count <removed_line_count>"}, {"kind": "changelog", "path": "<changelog_file>", "check": "test \"$(grep -F -c -x '## <hadi_ref> mode: <mode> beats: <amended_beat_ids>' <changelog_file>)\" = \"$(( $(grep -F -c -x '## <hadi_ref> mode: <mode> beats: <amended_beat_ids>' <before_changelog_file>) + 1 ))\""}, {"kind": "invalidated_list", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require hadi_ref,mode,invalidated,handoff_instance,handoff_commit,new_transcript_sha --words invalidated:2 && grep -Eq '^handoff_commit: [0-9a-f]{40}$' plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -qx 'mode: <mode>' plans/hq/<lead_inbox>/<instance_id>-submit.md && test \"$(sed -n 's/^new_transcript_sha: //p' plans/hq/<lead_inbox>/<instance_id>-submit.md)\" = \"$(git hash-object <target_text_file>)\" && hc=$(sed -n 's/^handoff_commit: //p' plans/hq/<lead_inbox>/<instance_id>-submit.md) && git cat-file -e \"$hc^{commit}\" && hi=$(sed -n 's/^handoff_instance: //p' plans/hq/<lead_inbox>/<instance_id>-submit.md) && git show \"$hc:section-zero/jobs/plans/job_instances/$hi.md\" | grep -qx 'type_id: OPS-INSTANCE-CREATE' && inv=$(sed -n 's/^invalidated: //p' plans/hq/<lead_inbox>/<instance_id>-submit.md) && { test \"$inv\" = 'none (no consumers)' || { ok=1; for id in $(printf %s \"$inv\" | tr ',' ' '); do grep -qx 'lifecycle: INVALIDATED' \"plans/job_instances/$id.md\" || ok=0; done; test \"$ok\" = 1; }; }"}]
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
2. Verify the record (1 min): run deliverable 1's check (approval_sha 40-hex, record bytes cmp-equal to git show <approval_sha>:<approval_record>, quote lines minus lone unlock marker cmp-equal to approved_text_file — a maker-written record+approved pair that differs from the record at approval_sha refuses); deliverable 1 itself binds mode: mode unlock refuses unless the quote carries exactly the lone unlock marker line (at most one), so no instruction-only grep stands between a locked transcript and an unrecorded unlock (r7-1). Confirm approval_record is absent from target_files.
3. Apply (3 min): mode alternate — write the A/B alternate file (target_text_file) as before_text_file with exactly the approved lines replacing the amended beats' lines; the locked transcript is untouched. Mode unlock — make the same replacement in the locked file. No other line changes; deliverable 2's splice check proves target_text_file equals before_text_file with exactly the minted span (amended_start_line, removed_line_count lines) replaced by approved_text_file, so a no-op, a partial application, an extra unapproved line, deleting an unamended line, an equal-count replacement of the wrong lines, and inserting the approved lines at the wrong position all refuse (r5).
4. Changelog (1 min): append exactly one entry whose heading line is exactly `## <hadi_ref> mode: <mode> beats: <amended_beat_ids>`; deliverable 3 counts that exact heading before/after, so an old entry with the same ref/mode cannot satisfy it.
5. Hand off fan-out (1 min): mint/hand to OPS-INSTANCE-CREATE, which runs `jobs.py invalidate` over instances pinning the old transcript sha; the submit note records invalidated as comma-joined instance ids exactly as printed by that run (or exactly `none (no consumers)`), handoff_instance, its 40-hex handoff_commit, mode, and new_transcript_sha = git hash-object of target_text_file; deliverable 4 resolves the handoff commit and instance in git, binds new_transcript_sha to the target bytes, and requires every listed invalidated id to be lifecycle INVALIDATED in its instance file.
6. Seal (1 min): final commit with trailer `Hadi-Ref: <hadi_ref>` (hadi_verdict true, commit_check G4), readback `git show FETCH_HEAD:<target_text_file> | cmp - <target_text_file>` exit 0, one-line inbox note.
## 4. Done-check (deterministic)
- Commit touches exactly target_files; approval_record and (mode alternate) the locked transcript are not in the diff.
- Deliverable checks pass; planted invented/placeholder ref, non-40-hex approval_sha, maker-written record/approved pair differing from git show at approval_sha, quote lines not cmp-equal to approved_text_file, blank-line approval, no-op, partial and extra-line applications, equal-count wrong-lines replacement (unamended lines removed, old amended lines kept, approved lines added) and wrong-position insertion (splice check), changelog unchanged with an old same-ref entry (heading count not +1), and a note without a 40-hex handoff_commit refuse. A plausible invented ref with a fabricated OPS-COMMS record is refused by provenance at review (record commit author/path), not by format alone — stated plainly.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:TX-AMEND@v7 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1 Hadi-Ref:<hadi_ref>. Report mode, amended beats, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
