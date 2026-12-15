---
type_id: AB-RETIRE
title: "Retire loser alternate"
group: ab
subgroup: readiness
version: 6
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on AB-PICK instance DONE at sha naming loser"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [ab, forward]
side_chats: [builder, reviewer]
inputs: ["AB-PICK DONE at sha"]
output: "loser unreachable from pointers; dependents and evidence record complete"
estimated_minutes: 4
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "sample 5 claims; pass <=1/5 wrong with evidence"
film_or_system: system
skills_to_load: []
standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, pointer_file, loser_id, winner_id, pick_record, pick_sha, loser_file, loser_sha256, archive_file, record_file, lead_inbox]
compartment: unit
info_flow: "A/B"
deliverables: [{"kind": "loser_unreachable", "path": "<pointer_file>", "check": "bash -c \"jq -e --arg loser '<loser_id>' --arg winner '<winner_id>' '([..|strings|select(contains(\\$loser))]|length==0) and ([..|strings|select(.==\\$winner)]|length>=1)' <pointer_file> && jq -e --arg loser '<loser_id>' --arg winner '<winner_id>' '.winner==\\$winner and (.losers|index(\\$loser))!=null' <pick_record>\""}, {"kind": "record", "path": "<record_file>", "check": "bash -c \"jq -e --arg loser '<loser_id>' --arg winner '<winner_id>' --arg pick '<pick_sha>' '(.loser_id==\\$loser) and (.winner_id==\\$winner) and (.pick_sha==\\$pick) and (.pick_sha|type==\\\"string\\\" and test(\\\"^[0-9a-f]{40}$\\\")) and (.dependents|type==\\\"array\\\" and all(.[];type==\\\"string\\\" and length>0)) and (.evidence|type==\\\"array\\\" and length>0 and all(.[];type==\\\"string\\\" and length>0)) and ((.dependents|length)==0 or ([.evidence[]|select(test(\\\"(^|[^0-9a-f])[0-9a-f]{40}([^0-9a-f]|$)\\\") and (test(\\$pick)|not))]|length)>0)' <record_file> && echo '<loser_sha256>  <archive_file>' | sha256sum -c -\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
writer: Noema
reviewer_writer: Ravi
---
# AB-RETIRE — Retire loser alternate
## 1. Start
Retire loser alternate. Ready when: depends_on AB-PICK instance DONE at sha naming loser. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; AB-PICK record at pick_sha (pick_sha = 40-hex git commit sha of the DONE AB-PICK instance, never a sha256); pointer file; dependents of the loser; structure standards (S1 S2 S3). Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <run id>` on a fresh head; only the worker whose claim commit lands first proceeds, the loser takes other work. (~1 min)
2. Retire: remove every pointer to <loser_id> (id or path) from <pointer_file> leaving <winner_id> reachable; move <loser_file> to <archive_file> under may_create_paths (archive, never delete; sha256 must still equal <loser_sha256>); invalidate each dependent with the existing `python3 plans/core/jobs/jobs.py invalidate <dependent_instance> --reason <retirement reason>` (transitive dependents marked INVALIDATED; do not hand-edit dependent instances), landed via the OPS-INSTANCE-CREATE fan-out as its own commit BEFORE the seal, outside target_files, and its 40-hex commit sha is named in record evidence[] (machine-checked when dependents is non-empty); write <record_file> {loser_id, winner_id, pick_sha, dependents[], evidence[]}. (~2 min)
3. Seal: commit exactly target_files ([<pointer_file>, <record_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md] plus <archive_file> under may_create_paths, note carrying `instance: <instance_id>` and `result:` keys), push, read <pointer_file> back at the new remote head and confirm its blob sha equals the local one before reporting SUBMITTED. (~1 min)
## 4. Done-check
- Commit touches exactly target_files (+may_create_paths CREATE only for <archive_file>); no string in <pointer_file> contains <loser_id>, <winner_id> still present, loser/winner bound to <pick_record>; record carries loser_id, winner_id, pick_sha, dependents and non-empty evidence strings, with record pick_sha bound to the minted <pick_sha> token and a bounded 40-hex fan-out commit sha distinct from pick_sha in evidence[] whenever dependents is non-empty (planted evidence [pick_sha], evidence [64-hex sha256] and record pick_sha != minted passed v5, now refuse; fabricated random 40-hex is reviewer-sample territory); archived loser sha256 unchanged; target_files contains the hq note path.
## 5. Report + git stamp
Trailers Job-Type:AB-RETIRE@v6 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
