---
type_id: DATA-FIND
title: "Find data/fact with source"
group: asset
subgroup: readiness
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "ASSET-PLAN row DONE at sha naming claim+cite+consumer_beat AND UNIT-PDF claim text at sha AND BEAT-CREATE consumer beat DONE at sha; one open instance per cite; scope.beat == consumer_beat"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [asset, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["ASSET-PLAN row with cite @sha","UNIT-PDF claim text @sha","BEAT-CREATE consumer beat @sha","locked transcript @sha (T1/T3/T4)"]
output: "fact_record {claim,unit,publisher,accessed,cite,verdict match|correct|contradicts,value,source_url https,quote,consumer_beat} consumed by MG-LABEL or BEAT-TEXT-FILL named in record consumer; verdict contradicts -> HELD held_on Hadi quoting both texts, narration never edited (T1); copied dataset carries S4 licence + S5 provenance keys"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, fact_record, consumer_beat, consumer_type, lead_inbox]
compartment: beat
info_flow: "PDF->assets"
deliverables: [{"kind": "fact_record", "path": "<fact_record>", "check": "jq -e --arg beat <consumer_beat> --arg consumer <consumer_type> '([.claim,.unit,.publisher,.accessed,.cite]|all(type==\"string\" and length>0)) and (.verdict|IN(\"match\",\"correct\",\"contradicts\")) and .consumer_beat==$beat and .consumer==$consumer and (.source_url|test(\"^https://\")) and (.source_url|ascii_downcase|test(\"example\\\\.(com|org|net)\")|not) and ((.value|tostring) as $v | (.quote|test(\"(^|[^0-9])\"+$v+\"([^0-9]|$)\"))) and ((.unit) as $u | (.quote|contains($u)))' <fact_record>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/note_check.py plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require verdict && grep -Eq '^verdict: (match|correct|contradicts)$' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
2. Find value in a primary source; record claim/unit/publisher/accessed/cite, https URL, verbatim quote with value as token (not substring) plus unit; compare against locked transcript + T3/T4: verdict match|correct|contradicts, contradicts -> HELD held_on Hadi quoting both texts (T1, never edit narration); copied dataset: S4 licence_allow + S5 provenance keys or refuse. (~4 min)
3. Seal; readback by command: git show FETCH_HEAD:<fact_record> | cmp - <fact_record>; note inside target_files with instance + verdict; hand record to named consumer (MG-LABEL/BEAT-TEXT-FILL). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Fact record check passes; planted example.com, quote without value and empty note refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:DATA-FIND@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
