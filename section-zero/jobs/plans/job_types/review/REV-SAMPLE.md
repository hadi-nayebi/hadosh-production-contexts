---
type_id: REV-SAMPLE
title: "Re-check sample of effective verdicts, disputes decided by non-sampler"
group: review
subgroup: readiness
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
role: reviewer
default_lane: reviewer
ready_when: "depends_on REV-ROW instances DONE at sha; sample_ids_file derived from sample_seed by seeded sampler, recomputed in check (HELD held_on plans/core/jobs/sample_pick.py until that checker lands); sampler_run differs from every sampled maker_run and original_reviewer"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, sampler is maker or original reviewer of any sampled verdict"
filter_tags: [review, reviews]
side_chats: [reviewer]
inputs: ["REV-ROW instances DONE at sha","sample_ids_file (one id per line, seeded order)","sample_seed"]
output: "sample record: exact seeded ids, agree recomputed from recheck==original, every disagreement decided by lead/third non-maker with standard_id and evidence, maker_run per sample"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "non-maker re-runs deliverable checks and re-derives sample ids from sample_seed; pass only if ids, agree and dispute decisions reproduce"
film_or_system: system
skills_to_load: []
standards_groups: [visual, audio]
instance_fill: [objective, source, scope, target_files, target_paths, sample_record, sample_ids_file, sample_seed, sampler_run, lead_inbox]
compartment: none
info_flow: "review"
deliverables: [{"kind": "sample", "path": "<sample_record>", "check": "python3 plans/core/jobs/json_checks.py ids <sample_record> /samples --equal <sample_ids_file> && jq -e --arg sampler '<sampler_run>' '.sampler_run==$sampler and (.samples|type==\"array\" and length>=1) and (([.samples[].id]|length)==([.samples[].id]|unique|length)) and (.agree==([.samples[]|select(.recheck==.original)]|length)) and (all(.samples[]; (.original==\"effective\" or .original==\"not-effective\") and (.recheck==\"effective\" or .recheck==\"not-effective\") and (.evidence|type==\"string\" and length>=10) and (.maker_run|type==\"string\" and length>0 and .!=$sampler) and (.original_reviewer|type==\"string\" and length>0 and .!=$sampler) and (if .recheck!=.original then (. as $s|(.dispute.decision|type==\"string\" and length>=5) and (.dispute.decided_by|type==\"string\" and length>0 and .!=$sampler and .!=$s.maker_run and .!=$s.original_reviewer) and (.dispute.standard_id|test(\"^[A-Z][0-9]+$\"))) else true end)))' <sample_record>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result"}]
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
# REV-SAMPLE — Re-check sample of effective verdicts, disputes decided by non-sampler
## 1. Start
Re-check a seeded sample of effective/not-effective REV-ROW verdicts. Ready when: depends_on REV-ROW instances DONE at sha and sample_ids_file derived from sample_seed (HELD held_on plans/core/jobs/sample_pick.py until the seeded sampler lands). Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. Mint refuses unless target_files contains <sample_record> and plans/hq/<lead_inbox>/<instance_id>-submit.md.
## 2. Context
Instance front matter; sampled REV-ROW verdict files at sha; sample_ids_file and sample_seed; injected visual/audio standards (cite standard_id on every disagreement); template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <your run id> on fresh head, commit claimed_by/at before work; refuse if you made or originally reviewed any sampled verdict. (~1 min)
2. For each id in sample_ids_file order: re-run that instance's deliverable checks at its sha, record original/recheck (effective|not-effective), maker_run, original_reviewer and evidence; send every disagreement to the lead or a third non-maker — never adjudicate your own — and record dispute.decision, dispute.decided_by, dispute.standard_id. (~7 min)
3. Seal: python3 plans/core/jobs/jobs.py seal <instance_id> --output <sample_record>; write hq note with `instance: <instance_id>` and `result:` keys (asset_checks note binds it); read both files back at the new remote head before reporting. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files, which must contain <sample_record> and the hq note; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks exit 0: ids exactly sample_ids_file in seeded order, agree recomputed, unique ids, evidence and maker_run per sample with maker_run != sampler_run and original_reviewer != sampler_run (planted sampler-as-maker passed v4, now refuses), every disagreement decided by a non-sampler citing a standard_id.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:REV-SAMPLE@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
