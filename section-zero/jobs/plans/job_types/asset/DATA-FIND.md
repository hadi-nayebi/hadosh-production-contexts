---
type_id: DATA-FIND
title: "Find data/fact with source"
group: asset
subgroup: readiness
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on ASSET-PLAN instance DONE at sha naming on-screen claim and consumer beat"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [asset, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["ASSET-PLAN instance DONE at sha", "on-screen claim", "consumer beat id"]
output: "fact record with value, source URL not example.com, verbatim quote containing the value, consumer beat; contradiction with Hadi words HELD for Hadi"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, structure]
instance_fill: [objective, source, scope, target_files, target_paths, fact_record, consumer_beat, lead_inbox]
compartment: beat
info_flow: "PDF->assets"
deliverables: [{"kind": "fact_record", "path": "<fact_record>", "check": "jq -e '(.source_url|test(\"example\\.com\")|not) and ((.value|tostring) as $v | (.quote|contains($v))) and (.consumer_beat==\"<consumer_beat>\")' <fact_record>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# DATA-FIND — Find data/fact with source
## 1. Start
Find one data fact with source for one on-screen claim. Ready only when ASSET-PLAN DONE at sha; contradiction with Hadi words HELD for Hadi, never worker-resolved.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. Find value in a primary source; record URL and verbatim quote containing the value. (~4 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Fact record check passes; planted example.com, quote without value and empty note refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:DATA-FIND@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
