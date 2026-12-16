---
type_id: DATA-FIND
title: "Find data/fact with source"
group: asset
subgroup: readiness
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "ASSET-PLAN row DONE at sha naming claim+cite+consumer_beat AND UNIT-PDF claim text at sha AND BEAT-CREATE consumer beat DONE at sha AND structure standards carry licence_allow and found_provenance_keys; one open instance per cite; scope.beat == consumer_beat"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [asset, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["ASSET-PLAN row with cite @sha","UNIT-PDF claim text @sha","BEAT-CREATE consumer beat @sha","locked transcript @sha (T1/T3/T4)","structure standards{} (licence_allow, found_provenance_keys)"]
output: "fact_record {claim,unit,publisher,accessed,cite,verdict match|correct,value,source_url https,quote,consumer_beat,dataset} claim evidence for the ASSET-PLAN row cite, read by the non-maker reviewer (no consumer_type binding: MG-LABEL/BEAT-TEXT-FILL take text verbatim from the locked transcript and never read this record, r5 broken edge); verdict contradicts is never submittable -> HELD held_on Hadi quoting both texts, narration never edited (T1); copied dataset (dataset:true) carries S4 licence in licence_allow + S5 found_provenance_keys in provenance, checked"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, structure]
instance_fill: [objective, source, scope, target_files, target_paths, may_create_paths, fact_record, consumer_beat, "licence_allow (JSON array minted from S4 comma string, e.g. [\"cc0\",\"cc-by\"]; comma string verbatim refuses --argjson, r7-3)", "found_provenance_keys (JSON array minted from S5 comma string, same derivation)", lead_inbox]
compartment: beat
info_flow: "PDF->assets"
deliverables: [{"kind": "fact_record", "path": "<fact_record>", "check": "jq -e --arg beat <consumer_beat> --argjson licences '<licence_allow>' --argjson provkeys '<found_provenance_keys>' '([.claim,.unit,.publisher,.cite]|all(type==\"string\" and length>0)) and ((.accessed|type==\"string\") and (.accessed|test(\"^[0-9]{4}-[0-9]{2}-[0-9]{2}$\")) and ((try ((.accessed+\"T00:00:00Z\")|fromdateiso8601) catch false)|type==\"number\")) and (.verdict|IN(\"match\",\"correct\")) and .consumer_beat==$beat and (.source_url|test(\"^https://\")) and (.source_url|ascii_downcase|test(\"example\\\\.(com|org|net)\")|not) and ((.value|tostring) as $v | (.quote|index($v)) as $i | $i!=null and ($i==0 or (.quote[$i-1:$i]|test(\"[0-9]\")|not)) and (($i+($v|length))>=(.quote|length) or (.quote[$i+($v|length):$i+($v|length)+1]|test(\"[0-9]\")|not))) and ((.unit) as $u | (.quote|index($u)) as $j | $j!=null and ($j==0 or (.quote[$j-1:$j]|test(\"[A-Za-z]\")|not)) and (($j+($u|length))>=(.quote|length) or (.quote[$j+($u|length):$j+($u|length)+1]|test(\"[A-Za-z]\")|not))) and (.dataset|type==\"boolean\") and (if .dataset then ((.licence as $l | $licences|index($l))!=null and (.provenance|type==\"object\") and (.provenance as $pr | $provkeys|all(. as $k | ($pr[$k]|type==\"string\" and length>0)))) else true end)' <fact_record>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/note_check.py plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require verdict && grep -Eq '^verdict: (match|correct)$' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
2. Find value in a primary source; record claim/unit/publisher/accessed/cite, https URL, verbatim quote with value as token (not substring) plus unit; compare against locked transcript + T3/T4: verdict match|correct only submittable; contradicts -> HELD held_on Hadi quoting both texts, do not seal or submit (T1, never edit narration), deliverable checks refuse contradicts; dataset:true copied dataset carries licence in minted licence_allow + every found_provenance_keys key in provenance or refuse; accessed is an ISO date; value and unit match quote as literal tokens, never regex/substring. (~4 min)
3. Seal; readback by command: git show FETCH_HEAD:<fact_record> | cmp - <fact_record>; note inside target_files with instance + verdict; record stands as claim evidence for the ASSET-PLAN row cite for the non-maker reviewer; no consumer_type binding (MG-LABEL/BEAT-TEXT-FILL read transcript text only). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Fact record check passes; planted example.com, quote without value, empty note, verdict contradicts, value 5.300 vs quote 5x300, unit year vs yearly, accessed x, and dataset:true without licence/provenance keys refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:DATA-FIND@v6 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
