---
type_id: PDF-SEG-IMAGE
title: "Place panels and letter balloons"
group: pdf
subgroup: production
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-PANEL-IMAGE instances DONE at shas for every panel in segment"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [pdf, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-PANEL-IMAGE instances DONE at shas", "panels_per_page standard"]
output: "segment pages with every panel_id placed exactly once in order, page count from panels_per_page, lettering present per balloon (pages[].balloons[].lettering non-empty)"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, visual]
instance_fill: [objective, source, scope, target_files, target_paths, pages_file, panel_ids, panels_per_page, lead_inbox]
compartment: segment
info_flow: "transcript->PDF"
deliverables: [{"kind": "panels_placed", "path": "<pages_file>", "check": "jq -e --argjson ids <panel_ids> '($ids|length)>0 and [.pages[].panel_ids[]]==$ids' <pages_file>"}, {"kind": "page_count", "path": "<pages_file>", "check": "jq -e --argjson ppp <panels_per_page> --argjson ids <panel_ids> '(.pages|length)==((($ids|length)+$ppp-1)/$ppp|floor) and ([.pages[]|select((.panel_ids|length)==0 or (.panel_ids|length)>$ppp)]|length==0)' <pages_file>"}, {"kind": "lettering", "path": "<pages_file>", "check": "jq -e '([.pages[].balloons[]?]|length)>0 and ([.pages[].balloons[]|select((.lettering|type)!=\"string\" or (.lettering|length)==0)]|length==0)' <pages_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result"}]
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
# PDF-SEG-IMAGE — Place panels and letter balloons
## 1. Start
Place panels and letter balloons. Ready when: PDF-PANEL-IMAGE. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise. (~1 min)
2. Place panels in panel_ids order (JSON array literal fill); panels_per_page read from injected V7 standard at claim, STOP if missing, never a free fill; dyslexic-friendly lettering keywords bold, lettering recorded per balloon; balloons never cover picture. (~4 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted out-of-order, duplicate, missing or empty panel_ids, page over panels_per_page, empty page, missing lettering and empty note refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-SEG-IMAGE@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
