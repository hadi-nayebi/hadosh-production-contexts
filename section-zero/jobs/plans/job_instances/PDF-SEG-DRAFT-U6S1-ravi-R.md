---
type_id: PDF-SEG-DRAFT
title: Segment draft layout+balloons+effects
group: pdf
subgroup: production
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: depends_on PDF-SEG-CONTEXT instance DONE at source sha; context pack header unit/segment equals scope unit/segment; segments_file segment <segment> beats equal beat_ids fill (mint derives beat_ids
  from segments_file, never free); locked transcript present at transcript_sha
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope
do_not_pick_when: held_on input missing, frozen span, maker would review own work
filter_tags:
- pdf
- forward
- transcript-or-pdf-ready
side_chats:
- builder
- reviewer
inputs:
- PDF-SEG-CONTEXT instance DONE at sha
- context pack at sha
- locked transcript at sha
output: draft file with panel-beat map covering every segment beat exactly once (bound to segments_file segment and context pack header), unique panel_id per panel, panel count at most max_panels fill,
  balloons as {panel_id,text} objects naming their own panel, at most the injected visual-standard maximum and verbatim in the transcript pinned by transcript_sha, effect annotation, panel_brief, and per-panel
  brief_file <brief_dir>/<panel_id>.txt carrying panel_id + prompt_file <brief_dir>/<panel_id>.prompt.txt as exact tokens (producer output for PDF-PANEL-IMAGE; balloon shape for PDF-SEG-IMAGE)
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: sample 5 panels from the draft (not the report), check panel_id/brief/balloon words against transcript; pass only if <=1/5 wrong, with evidence
film_or_system: film
skills_to_load: []
standards_groups:
- transcript
- visual
instance_fill:
- objective
- source
- scope
- target_files
- target_paths
- draft_file
- beat_ids
- transcript
- transcript_sha
- context_pack
- segments_file
- unit
- segment
- brief_dir
- max_balloons
- max_panels
- lead_inbox
compartment: segment
info_flow: transcript->PDF
deliverables:
- kind: panel_beat_map
  path: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/draft.json
  check: 'jq -e --argjson ids ''["B057","B058"]'' ''[.panels[].beat_ids[]]|sort==($ids|sort)'' plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/draft.json && jq -e --arg seg S1 --argjson ids ''["B057","B058"]''
    ''([.segments[]|select(.id==$seg)]|length)==1 and (([.segments[]|select(.id==$seg)][0].beats|sort)==($ids|sort))'' plans/job_instances/PDF-SEGMENT-U6-noema/segments.json && grep -qx ''unit: unit-06''
    plans/job_instances/PDF-SEG-CONTEXT-U6S1-noema/context_pack.md && grep -qx ''segment: S1'' plans/job_instances/PDF-SEG-CONTEXT-U6S1-noema/context_pack.md'
- kind: balloons_effects_briefs
  path: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/draft.json
  check: jq -e --argjson max 2 --argjson maxp 2 --arg bd plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/briefs '(.panels|length)>0 and (.panels|length)<=$maxp and (([.panels[].panel_id]|length)==([.panels[].panel_id]|unique|length))
    and ([.panels[]|select((.panel_id|type)!="string" or (.panel_id|length)==0 or (.balloons|type)!="array" or (.balloons|length)>$max or (.effect|type)!="string" or (.effect|length)==0 or (.panel_brief|type)!="string"
    or (.panel_brief|length)==0 or .brief_file!=($bd+"/"+.panel_id+".txt") or .prompt_file!=($bd+"/"+.panel_id+".prompt.txt"))]|length==0) and ([.panels[]|.panel_id as $pid|.balloons[]|select((type!="object")
    or (.panel_id!=$pid) or ((.text|type)!="string") or ((.text|length)==0))]|length==0)' plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/draft.json
- kind: balloons_verbatim
  path: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/draft.json
  check: test $(git hash-object plans/context/units/unit-06/TRANSCRIPT_LOCKED.md) = 63f7522fd7cef2b69067ade0ec4d5b542379b90c && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/draft.json
    --transcript plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
- kind: brief_files
  path: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/briefs
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/draft.json")); ok=bool(d["panels"]) and all((lambda t,p: p["panel_id"] in t.split() and p["prompt_file"]
    in t.split() and p["panel_brief"] in t)(open(p["brief_file"]).read(),p) for p in d["panels"]); sys.exit(0 if ok else 1)'''
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-SEG-DRAFT-U6S1-ravi-R-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/PDF-SEG-DRAFT-U6S1-ravi-R-submit.md --instance PDF-SEG-DRAFT-U6S1-ravi-R --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-DRAFT-U6S1-ravi-R
type_version: 5
lifecycle: DONE
held_on: ''
objective: 'Same-input rerun job 3 round 1: draft Unit 6 S1 (B057-B058) on canonical Noema segments+context pack (B059 settled to S2, n-1950); Ravi side'
source:
- path: plans/job_instances/PDF-SEG-CONTEXT-U6S1-noema/context_pack.md
  sha: ''
- path: plans/job_instances/PDF-SEGMENT-U6-noema/segments.json
  sha: bbac75a01377bfb383dc2c254a8202430ee9f679
- path: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
  sha: 63f7522fd7cef2b69067ade0ec4d5b542379b90c
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-06
  segment: S1
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R.md
- plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/draft.json
- plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/briefs/P1.txt
- plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/briefs/P2.txt
- plans/hq/inbox_ravi/PDF-SEG-DRAFT-U6S1-ravi-R-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/draft.json
depends_on_instances:
- PDF-SEG-CONTEXT-U6S1-noema
parent_instance: ''
redo_of: PDF-SEG-DRAFT-U6S1-ravi
deadline: ''
claimed_by: ravi-context
claimed_at: '2026-12-16T02:13:22+00:00'
done_at: '2026-12-16T02:14:30+00:00'
own_minutes: 1.1
attempts: 0
writer: Ravi
reviewer_writer: Noema
draft_file: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/draft.json
beat_ids: '["B057","B058"]'
transcript: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
transcript_sha: 63f7522fd7cef2b69067ade0ec4d5b542379b90c
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U6S1-noema/context_pack.md
segments_file: plans/job_instances/PDF-SEGMENT-U6-noema/segments.json
unit: unit-06
segment: S1
brief_dir: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/briefs
max_balloons: '2'
max_panels: '2'
lead_inbox: inbox_ravi
history:
- 2026-12-16T02:13:01+00:00 PLANNED->PENDING minted
- 2026-12-16T02:13:05+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T02:13:22+00:00 CLAIMABLE->CLAIMED by ravi-context
- 2026-12-16T02:14:30+00:00 CLAIMED->RUNNING draft + checks
- 2026-12-16T02:14:30+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/draft.json
- 2026-12-16T02:22:10+00:00 SUBMITTED->IN_REVIEW by noema
- 2026-12-16T02:22:10+00:00 IN_REVIEW->DONE
kill_at: '2026-12-16T02:33:22+00:00'
seal_output: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R/draft.json
review:
  by: noema
  verdict: 'yes'
  evidence: 'wake2118 cross-review r-893: 5/5 deliverable checks verbatim exit 0; sample 0/5 wrong - P1 B057 P2 B058, 4 balloons verbatim in locked transcript, home-vs-patrol purpose kept in P2, no purpose
    axis, B059 excluded to S2; v5 round-1 same-input pass, purpose field is v6 round 2'
  at: '2026-12-16T02:22:10+00:00'
---
# PDF-SEG-DRAFT — Segment draft layout+balloons+effects
## 1. Start
Draft segment layout, balloons and effects. Ready only when PDF-SEG-CONTEXT instance DONE at sha; otherwise HELD naming it.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path + one <brief_dir>/<panel_id>.txt per panel in segments_file segment <segment> (panel_ids known at mint), mint refuses otherwise; beat_ids/unit/segment/transcript_sha fills are derived at mint from segments_file, scope and the locked transcript blob sha, never free fills. (~1 min)
2. Skeleton layout; at most <max_panels> panels (fill from segment panels in segments.json at mint, STOP if missing or >12: segment too large for 7-min step, split segment first); unique panel_id per panel (downstream reference key); balloons verbatim transcript word sequences, at most <max_balloons> per panel (fill read from injected visual standard at mint, STOP if missing, never a free fill); read context_pack first (its cited claims are the segment facts; header already bound by check); beat_ids fill is a JSON array literal derived from segments_file; visual narration; effect annotation and panel_brief per panel; balloons are {panel_id,text} objects naming their own panel; write brief_file <brief_dir>/<panel_id>.txt per panel carrying panel_brief plus panel_id and prompt_file <brief_dir>/<panel_id>.prompt.txt as exact whitespace tokens for PDF-PANEL-IMAGE. (~7 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted missing beat, wrong-segment draft/fill vs segments_file, context header unit/segment mismatch, over-max balloons/panels, duplicate or missing panel_id, balloon naming another panel or bare-string balloon, missing balloons key, empty effect, empty panel_brief, brief_file missing or lacking panel_id/prompt_file exact tokens, transcript path holding other bytes than transcript_sha, invented balloon words (pdf_checks verbatim) and empty note refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-SEG-DRAFT@v5 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.

## Step stamps (EST, from clock)
- step1 claim: 21:13:22 (before reading inputs)
- step2 draft: 21:14:01 (pack + segments read after claim; own layout/balloons)
- step3 checks/seal: 4/5 exit 0 first run; hq_note exit 1 (lead_inbox fill held full path plans/hq/inbox_ravi, check resolved plans/hq/plans/hq/...); fill corrected to inbox_ravi in instance (not an identity field), 5/5 exit 0 at 21:14:22
