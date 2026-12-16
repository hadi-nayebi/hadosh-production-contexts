---
type_id: PDF-SEG-DRAFT
title: "Segment draft layout+balloons+effects"
group: pdf
subgroup: production
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on PDF-SEG-CONTEXT instance DONE at source sha; context pack header unit/segment equals scope unit/segment; segments_file segment <segment> beats equal beat_ids fill (mint derives beat_ids from segments_file, never free); locked transcript present at transcript_sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [pdf, forward, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["PDF-SEG-CONTEXT instance DONE at sha", "context pack at sha", "locked transcript at sha"]
output: "draft file with panel-beat map covering every segment beat exactly once (bound to segments_file segment and context pack header), unique panel_id per panel, panel count at most max_panels fill, balloons as {panel_id,text} objects naming their own panel, at most the injected visual-standard maximum and verbatim in the transcript pinned by transcript_sha, effect annotation, purpose naming what the panel serves from the context pack (carried verbatim in panel_brief), panel_brief, and per-panel brief_file <brief_dir>/<panel_id>.txt carrying panel_id + prompt_file <brief_dir>/<panel_id>.prompt.txt as exact tokens (producer output for PDF-PANEL-IMAGE; balloon shape for PDF-SEG-IMAGE)"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 panels from the draft (not the report), check panel_id/brief/balloon words against transcript; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, visual]
instance_fill: [objective, source, scope, target_files, target_paths, draft_file, beat_ids, transcript, transcript_sha, context_pack, segments_file, unit, segment, brief_dir, max_balloons, max_panels, lead_inbox]
compartment: segment
info_flow: "transcript->PDF"
deliverables: [{"kind": "panel_beat_map", "path": "<draft_file>", "check": "jq -e --argjson ids <beat_ids> '[.panels[].beat_ids[]]|sort==($ids|sort)' <draft_file> && jq -e --arg seg <segment> --argjson ids <beat_ids> '([.segments[]|select(.id==$seg)]|length)==1 and (([.segments[]|select(.id==$seg)][0].beats|sort)==($ids|sort))' <segments_file> && grep -qx 'unit: <unit>' <context_pack> && grep -qx 'segment: <segment>' <context_pack>"}, {"kind": "balloons_effects_briefs", "path": "<draft_file>", "check": "jq -e --argjson max <max_balloons> --argjson maxp <max_panels> --arg bd <brief_dir> '(.panels|length)>0 and (.panels|length)<=$maxp and (([.panels[].panel_id]|length)==([.panels[].panel_id]|unique|length)) and ([.panels[]|select((.panel_id|type)!=\"string\" or (.panel_id|length)==0 or (.balloons|type)!=\"array\" or (.balloons|length)>$max or (.effect|type)!=\"string\" or (.effect|length)==0 or (.panel_brief|type)!=\"string\" or (.panel_brief|length)==0 or (.purpose|type)!=\"string\" or (.purpose|length)==0 or .brief_file!=($bd+\"/\"+.panel_id+\".txt\") or .prompt_file!=($bd+\"/\"+.panel_id+\".prompt.txt\"))]|length==0) and ([.panels[]|.panel_id as $pid|.balloons[]|select((type!=\"object\") or (.panel_id!=$pid) or ((.text|type)!=\"string\") or ((.text|length)==0))]|length==0) and ([.panels[]|select(. as $p|(($p.panel_brief|contains($p.purpose))|not))]|length==0)' <draft_file>"}, {"kind": "balloons_verbatim", "path": "<draft_file>", "check": "test $(git hash-object <transcript>) = <transcript_sha> && python3 plans/core/jobs/pdf_checks.py verbatim <draft_file> --transcript <transcript>"}, {"kind": "brief_files", "path": "<brief_dir>", "check": "python3 -c 'import json,sys; d=json.load(open(\"<draft_file>\")); ok=bool(d[\"panels\"]) and all((lambda t,p: p[\"panel_id\"] in t.split() and p[\"prompt_file\"] in t.split() and p[\"panel_brief\"] in t)(open(p[\"brief_file\"]).read(),p) for p in d[\"panels\"]); sys.exit(0 if ok else 1)'"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result"}]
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
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path + one <brief_dir>/<panel_id>.txt per panel in segments_file segment <segment> (panel_ids known at mint), mint refuses otherwise; beat_ids/unit/segment/transcript_sha fills are derived at mint from segments_file, scope and the locked transcript blob sha, never free fills. (~1 min)
2. Skeleton layout; at most <max_panels> panels (fill from segment panels in segments.json at mint, STOP if missing; if >12 split the DRAFT WORK into panel ranges across instances, never cut the scene or segment (Hadi 21:07: layout numbers never shape the story; v7 wording, r-891)); unique panel_id per panel (downstream reference key); balloons verbatim transcript word sequences, at most <max_balloons> per panel (fill read from injected visual standard at mint, STOP if missing, never a free fill); read context_pack first (its cited claims are the segment facts; header already bound by check); beat_ids fill is a JSON array literal derived from segments_file; visual narration; effect annotation, purpose (what the panel serves, from the context pack; panel_brief carries it verbatim so the image brief cannot drop it — job-3 finding r-889) and panel_brief per panel; balloons are {panel_id,text} objects naming their own panel; write brief_file <brief_dir>/<panel_id>.txt per panel carrying panel_brief plus panel_id and prompt_file <brief_dir>/<panel_id>.prompt.txt as exact whitespace tokens for PDF-PANEL-IMAGE. (~7 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted missing beat, wrong-segment draft/fill vs segments_file, context header unit/segment mismatch, over-max balloons/panels, duplicate or missing panel_id, balloon naming another panel or bare-string balloon, missing balloons key, empty effect, empty panel_brief, missing/empty purpose, purpose not carried in panel_brief, brief_file missing or lacking panel_id/prompt_file exact tokens, transcript path holding other bytes than transcript_sha, invented balloon words (pdf_checks verbatim) and empty note refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-SEG-DRAFT@v6 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
