---
type_id: OPS-INFRA-REPAIR
title: "Infra repair of a named failing probe (provisioning is a dispatcher probe, not this type)"
group: ops
subgroup: infra
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "producing instance DONE at sha naming type (SYS-LENS, OPS-QUEUE-REPAIR capability fault, SCHEMA-DIAGNOSE, REV-GATE-BUILD, or AD-HOC) with probe_cmd, probe_bad_input and failing exit recorded; boundary: OPS-QUEUE-REPAIR owns queue rows, this type owns tools/scripts/runtime"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work, target is a secret path, or target outside git without a recorded non-git readback command"
filter_tags: [ops, infra, repair]
side_chats: [builder, reviewer]
inputs: ["probe record (producer type+instance+sha, probe_cmd, probe_bad_input, failing exit)"]
output: "diagnosed repair; probe rerun passes; bad input refused; no secrets or non-git targets"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "reviewer re-runs <probe_cmd> at after-sha (must exit 0) and <probe_bad_input> (must be refused), and checks diagnosis names exact step and cause"
film_or_system: system
skills_to_load: []
standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, repair_record, probe_cmd, probe_bad_input, producer_ref, lead_inbox, producer_record, repaired_files]
compartment: none
info_flow: "ops"
deliverables: [{"kind": "repair", "path": "<repair_record>", "check": "jq -e --slurpfile prod <producer_record> '($prod[0].probe_cmd==\"<probe_cmd>\") and ($prod[0].probe_bad_input==\"<probe_bad_input>\") and (.probe_cmd==$prod[0].probe_cmd) and (.probe_bad_input==$prod[0].probe_bad_input) and (.producer_ref==\"<producer_ref>\") and ((.diagnosis_step|split(\" \")|length)>=3) and ((.diagnosis_cause|split(\" \")|length)>=3) and (.repaired_files|type==\"array\" and length>0 and all(.[];type==\"string\" and length>0)) and (.repaired_files|all(.[];test(\"(^|/)([.]env|[^/]*secret[^/]*|[^/]*[.]pem|[^/]*[.]key|id_rsa[^/]*)$\";\"i\")|not))' <repair_record> && test \"<probe_cmd>\" != \"true\" && test \"<probe_bad_input>\" != \"false\" && <probe_cmd> && ! <probe_bad_input>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --contains result && grep -Eq '^result: ([^ ]+ ){4,}[^ ]+' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# OPS-INFRA-REPAIR — Infra repair of a named failing probe (provisioning is a dispatcher probe, not this type)
## 1. Start
Infra repair of a named failing probe (provisioning is a dispatcher probe, not this type). Ready when: producing instance DONE at sha naming type (SYS-LENS, OPS-QUEUE-REPAIR capability fault, SCHEMA-DIAGNOSE, REV-GATE-BUILD, or AD-HOC) with probe_cmd, probe_bad_input and failing exit recorded; boundary: OPS-QUEUE-REPAIR owns queue rows, this type owns tools/scripts/runtime. HELD decision: narrowing to repair (provisioning split out) to confirm with Ravi. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; probe record; target tool/script; standards [structure]; template/lifecycle.
## 3. Steps
1. Claim via python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>; target_files includes <repair_record>, every path in <repaired_files>, and hq note (non-git target instead: record non_git_readback command + sha256 of repaired file in <repair_record>). (~1 min)
2. Reproduce: run <probe_cmd>, confirm recorded failing exit; write diagnosis_step and diagnosis_cause (each 3+ words, exact step and cause); verify <probe_cmd>/<probe_bad_input> equal the producer record at <producer_record> before running either into <repair_record> before any change. (~3 min)
3. Repair the named capability only; no provisioning bundle, no limit raise without evidence real work was running at cutoff. (~5 min)
4. Re-run <probe_cmd> (exit 0) and <probe_bad_input> (refused); seal; read back at remote head, or run the recorded non-git readback command for non-git targets; hq note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- probe re-run exits 0 and bad input refused in the check itself; diagnosis names exact step and cause; no secret-path or unrecorded non-git target.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:OPS-INFRA-REPAIR@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker. Limit raise only with evidence real work was running at the cutoff; otherwise split or kill per bucket.
