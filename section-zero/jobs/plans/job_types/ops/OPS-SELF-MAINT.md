---
type_id: OPS-SELF-MAINT
title: "Self maintenance of own instruction layer"
group: ops
subgroup: instruction-layer
version: 5
status: draft-for-review
kind: atomic
children: []
owner: main
role: lead
default_lane: lead
ready_when: "producer named in source: OPS-CONDENSE instance DONE at sha, RAVI_MISTAKES/LESSONS row id with recurrence count, SYS-LENS finding, or dated Hadi message id; HELD on maint checker script (live-layer grep) until built — interim deliverable greps the live layer directly; mistake class at 2+ recurrences routes to a gate-build job, this type records only the rule pointing at the gate"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [ops, lead, instruction-layer]
side_chats: [lead, reviewer]
inputs: ["producer record above", "dated Hadi messages", "mistakes/lessons ledger", "target layer file (own root layer only)"]
output: "maint record with verbatim added/removed lines and recurrence measure; own layer only"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "reviewer greps live target layer: every added line present verbatim, every removed line absent, file under injection size limit; pass only if all hold"
film_or_system: system
skills_to_load: []
standards_groups: [structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, maint_record, target_layer, producer_ref, lead_inbox, live_layer_file, ledger_file, archive_path]
compartment: none
info_flow: "ops"
deliverables: [{"kind": "maint", "path": "<maint_record>", "check": "jq -e '(.added|type==\"array\" and length>0 and all(.[];type==\"string\" and length>0)) and (.removed|type==\"array\" and all(.[];type==\"string\" and length>0)) and (.recurrence_measure|test(\"^[A-Za-z0-9_-]+:[0-9]+$\")) and (.producer_ref==\"<producer_ref>\") and (.target_layer==\"<target_layer>\") and (.layer==\"own\")' <maint_record> && jq -r '.added[]' <maint_record> | while IFS= read -r line; do grep -qF -- \"$line\" <live_layer_file> || exit 1; done && jq -r '.removed[]' <maint_record> | while IFS= read -r line; do ! grep -qF -- \"$line\" <live_layer_file> || exit 1; done && test $(wc -c < <live_layer_file>) -lt 20000 && ! grep -Eiq '^(status|version|updated):' <live_layer_file> && python3 -c \"import json,re,sys; m=json.load(open('<maint_record>'))['recurrence_measure']; i,c=m.rsplit(':',1); rows=open('<ledger_file>').read(); sys.exit(0 if re.search(r'^\\|\\s*'+re.escape(i)+r'\\s*\\|.*\\|\\s*'+re.escape(c)+r'\\s*\\|\\s*$',rows,re.M) else 1)\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/ops_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --contains result && grep -Eq '^result: ([^ ]+ ){4,}[^ ]+' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# OPS-SELF-MAINT — Self maintenance of own instruction layer
## 1. Start
Self maintenance of own instruction layer. Ready when: producer named in source: OPS-CONDENSE instance DONE at sha, RAVI_MISTAKES/LESSONS row id with recurrence count, SYS-LENS finding, or dated Hadi message id; mistake class at 2+ recurrences routes to a gate-build job, this type records only the rule pointing at the gate. Boundary: OPS-CONDENSE owns catalog/standards/lessons; this type owns only the lead's own root layer and cron bodies. Teammate layer = proposal file in their inbox, never a direct edit. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer record; Hadi messages; mistakes/lessons ledger; target layer; standards [structure]. Memory files are read-only to agents — never a target.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. Pick one layer (<target_layer>, own only). (~1 min)
3. Archive before any multi-bullet rewrite to <archive_path> (plans/instruction-layer/noema/archive/<layer>-<date>.md); when producer is a superseding ruling, removed[] must be non-empty. (~1 min)
4. Add rule with date + producer_ref via file edit tool; remove the superseded line in the same edit — appending beside a contradicting rule is a defect. (~3 min)
5. Rebuild shared instructions via the layer sync command named in the record (rebuild_cmd); forward change to teammate inbox same run. (~2 min)
6. Write <maint_record> with verbatim added/removed lines; target_files = [<maint_record>, hq note] (root edit itself is outside git — say so); seal, read back record at remote head, re-grep live layer. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- added non-empty verbatim, removed lines absent from live layer, recurrence_measure id AND count match the whole ledger row cells (wrong count and substring id refuse); bullet added/removed lines grep with -- so '- ' rules prove verbatim, layer=own. HELD: live-layer proof until maint checker exists.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:OPS-SELF-MAINT@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
