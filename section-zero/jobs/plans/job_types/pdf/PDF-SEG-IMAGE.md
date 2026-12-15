---
type_id: PDF-SEG-IMAGE
title: "Place panels and letter balloons"
group: pdf
subgroup: production
version: 6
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
output: "segment pages with every panel_id placed exactly once in order (panel_ids unique), page count from panels_per_page, lettering coverage exact: every panel lettered (1-2 balloons naming its panel_id on its own page, lettering with **bold** keyword) or listed in silent_panel_ids, never both, no unknown panel"
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 panels from the pages file (not the report), check lettering/silent marking per panel; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, visual]
instance_fill: [objective, source, scope, target_files, target_paths, pages_file, panel_ids, panels_per_page, lead_inbox]
compartment: segment
info_flow: "transcript->PDF"
deliverables: [{"kind": "panels_placed", "path": "<pages_file>", "check": "jq -e --argjson ids <panel_ids> '(($ids|length)>0 and (($ids|unique|length)==($ids|length)) and [.pages[].panel_ids[]]==$ids)' <pages_file>"}, {"kind": "page_count", "path": "<pages_file>", "check": "jq -e --argjson ppp <panels_per_page> --argjson ids <panel_ids> '(.pages|length)==((($ids|length)+$ppp-1)/$ppp|floor) and ([.pages[]|select((.panel_ids|length)==0 or (.panel_ids|length)>$ppp)]|length==0)' <pages_file>"}, {"kind": "lettering", "path": "<pages_file>", "check": "jq -e --argjson ids <panel_ids> '([.pages[].balloons[]?.panel_id]) as $b | (.silent_panel_ids//[]) as $s | ((($b|unique)+$s)|sort)==($ids|sort) and (($s|unique|length)==($s|length)) and ([.pages[]|.panel_ids as $p|.balloons[]?|select(.panel_id as $x|($p|index($x))==null)]|length)==0 and ([$ids[]|. as $id|select(([$b[]|select(.==$id)]|length)>2)]|length)==0 and ([.pages[].balloons[]?|select((.panel_id|type)!=\"string\" or (.lettering|type)!=\"string\" or ((.lettering|test(\"\\\\*\\\\*[^*[:space:]][^*]*\\\\*\\\\*\"))|not))]|length==0)' <pages_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result"}]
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
2. Place panels in panel_ids order (panel_ids unique, mint STOP on duplicates), panels_per_page from injected V7 standard STOP if missing; each balloon records panel_id + lettering with **bold** keyword marking, on the page its panel sits on, at most two balloons per panel (V5), every panel either lettered or listed in silent_panel_ids never both and no balloon for an unknown panel, balloons never cover picture (reviewer-judged, stated honestly). (~4 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted scrambled order, duplicate panel_ids fill, over-full/empty page, one balloon for five panels, unknown-panel balloon, balloon on a page its panel is not on, silent-and-lettered panel, three balloons on one panel, lettering without bold keyword or bold whitespace-only ** **, all-silent page omitting balloons key passes cleanly (not jq exit 5), balloon without panel_id and empty note refuse; planted p99/cross-page/three-balloon files passed v4 superset coverage.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-SEG-IMAGE@v6 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
