---
type_id: ASSET-PACK-REVIEW
title: "Receiver review per unit pack"
group: asset
subgroup: readiness
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
role: reviewer
default_lane: reviewer
ready_when: "minted by ASSET-PACK parent (terminal child, never depends on parent DONE); every ASSET-REGISTER sibling for this unit DONE at sha; plan @plan_sha, registry @sha, final PDF @pdf_sha present"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [asset, execute, transcript-or-pdf-ready]
side_chats: [reviewer]
inputs: ["ASSET-PACK parent mint","ASSET-REGISTER siblings DONE at sha (rows under review)","ASSET-PLAN rows @plan_sha","registry @sha","final PDF sha"]
output: "sole writer of registry status registered->approved|rejected with reason per row; verdict_record {instance,verdict pass|fail,approved,total,rejected[]}; verdict pass iff every row approved; fail seals HELD pack with named -R redos per rejected row"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [visual]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, registry_file, verdict_record, unit, pdf_sha, plan_sha, row_count, lead_inbox, claimed_by]
compartment: unit
info_flow: "PDF->assets"
deliverables: [{"kind": "registry_status", "path": "<registry_file>", "check": "jq -e --arg unit <unit> --arg pdf <pdf_sha> --arg plan <plan_sha> --argjson n <row_count> '(.entries|length)==$n and all(.entries[]; .unit==$unit and .pdf_sha==$pdf and .plan_sha==$plan and (.status==\"approved\" or .status==\"rejected\") and (.reason|type==\"string\" and length>0) and (.producer_instance|type==\"string\" and length>0))' <registry_file> && for inst in $(jq -r '.entries[]|(.producer_instance, (.register_instance // empty))' <registry_file>); do f=plans/job_instances/$inst.md; test -f \"$f\" || exit 1; maker=$(sed -n 's/^claimed_by: *//p' \"$f\" | head -1 | tr -d '\"'); test -n \"$maker\" && test \"$maker\" != \"<claimed_by>\" || exit 1; done && jq -r '.entries[]|select(.status==\"approved\")|[.asset_path,.asset_sha256]|@tsv' <registry_file> | while IFS=$(printf '\\t') read -r p s; do test \"$(sha256sum \"$p\"|cut -d' ' -f1)\" = \"$s\" || exit 1; done"}, {"kind": "verdict_record", "path": "<verdict_record>", "check": "jq -e --slurpfile reg <registry_file> --arg inst <instance_id> --argjson n <row_count> '.instance==$inst and .total==$n and .approved==([$reg[0].entries[]|select(.status==\"approved\")]|length) and .rejected==[$reg[0].entries[]|select(.status==\"rejected\")|.id] and ((.verdict==\"pass\")==(.approved==.total))' <verdict_record>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/note_check.py plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require verdict,coverage && grep -Eq '^verdict: (pass|fail)$' plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -Eq '^coverage: [0-9]+/<row_count>$' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# ASSET-PACK-REVIEW — Receiver review per unit pack
## 1. Start
Receiver review per unit pack, minted by ASSET-PACK parent as terminal child; ready when every ASSET-REGISTER sibling DONE at sha. This type alone flips registry status; ASSET-REGISTER writing approved is refused at review. Second review only as redo_of, never sibling. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. Non-maker proof: deliverable 1 reads plans/job_instances/<producer_instance>.md (and <register_instance>.md when a row names one) and refuses when its claimed_by equals this instance claimed_by — comparing worker id to instance id proves nothing; recompute sha256 per approved row, open sample assets checking V8 measured dims, V9 provenance keys, V10 content; flip each row approved|rejected with reason. (~6 min)
3. Seal + remote readback; note carries instance/verdict/coverage N/N. On fail: pack HELD held_on named -R redo per rejected row, minted before seal. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- verdict pass/fail evidence; hashes match.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:ASSET-PACK-REVIEW@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
