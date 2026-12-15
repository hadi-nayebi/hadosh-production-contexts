---
type_id: PDF-SEG-DRAFT
title: "Segment draft layout+balloons+effects"
group: pdf
subgroup: production
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-SEG-CONTEXT instance DONE at source sha; context pack and locked transcript present at sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [pdf, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-SEG-CONTEXT instance DONE at sha", "context pack at sha", "locked transcript at sha"]
output: "draft file with panel-beat map covering every segment beat exactly once, unique panel_id per panel, panel count at most max_panels fill, balloons per panel at most the injected visual-standard maximum and verbatim in locked transcript (pdf_checks verbatim), effect annotation and named panel brief per panel (producer output for PDF-PANEL-IMAGE)"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 panels from the draft (not the report), check panel_id/brief/balloon words against transcript; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, visual]
instance_fill: [objective, source, scope, target_files, target_paths, draft_file, beat_ids, transcript, max_balloons, max_panels, lead_inbox]
compartment: segment
info_flow: "transcript->PDF"
deliverables: [{"kind": "panel_beat_map", "path": "<draft_file>", "check": "jq -e --argjson ids <beat_ids> '[.panels[].beat_ids[]]|sort==($ids|sort)' <draft_file>"}, {"kind": "balloons_effects_briefs", "path": "<draft_file>", "check": "jq -e --argjson max <max_balloons> --argjson maxp <max_panels> '(.panels|length)>0 and (.panels|length)<=$maxp and (([.panels[].panel_id]|length)==([.panels[].panel_id]|unique|length)) and ([.panels[]|select((.panel_id|type)!=\"string\" or (.panel_id|length)==0 or (.balloons|type)!=\"array\" or (.balloons|length)>$max or (.effect|type)!=\"string\" or (.effect|length)==0 or (.panel_brief|type)!=\"string\" or (.panel_brief|length)==0)]|length==0)' <draft_file>"}, {"kind": "balloons_verbatim", "path": "<draft_file>", "check": "python3 plans/core/jobs/pdf_checks.py verbatim <draft_file> --transcript <transcript>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result"}]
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
# PDF-SEG-DRAFT — Segment draft layout+balloons+effects
## 1. Start
Draft segment layout, balloons and effects. Ready only when PDF-SEG-CONTEXT instance DONE at sha; otherwise HELD naming it.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise. (~1 min)
2. Skeleton layout; at most <max_panels> panels (fill from segment panels in segments.json at mint, STOP if missing or >12: segment too large for 7-min step, split segment first); unique panel_id per panel (downstream reference key); balloons verbatim transcript word sequences, at most <max_balloons> per panel (fill read from injected visual standard at mint, STOP if missing, never a free fill); beat_ids fill is a JSON array literal; visual narration; effect annotation and panel_brief per panel. (~7 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted missing beat, over-max balloons/panels, duplicate or missing panel_id, missing balloons key, empty effect, empty panel_brief, invented balloon words (pdf_checks verbatim) and empty note refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-SEG-DRAFT@v4 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
