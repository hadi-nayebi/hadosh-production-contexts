---
type_id: PDF-SEG-IMAGE
title: "Place panels and letter balloons"
group: pdf
subgroup: readiness
version: 2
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
output: "segment pages with every panel_id placed exactly once, page count from panels_per_page, lettering present per balloon"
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
deliverables: [{"kind": "panels_placed", "path": "<pages_file>", "check": "jq -e --argjson ids <panel_ids> '[.pages[].panel_ids[]]|sort==($ids|sort)' <pages_file>"}, {"kind": "page_count", "path": "<pages_file>", "check": "jq -e --argjson ppp <panels_per_page> --argjson ids <panel_ids> '(.pages|length)==((($ids|length)+$ppp-1)/$ppp|floor)' <pages_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. place panels; dyslexic-friendly lettering keywords bold; balloons never cover picture. (~4 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- segment pages complete; lettering checks pass.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-SEG-IMAGE@v2 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
