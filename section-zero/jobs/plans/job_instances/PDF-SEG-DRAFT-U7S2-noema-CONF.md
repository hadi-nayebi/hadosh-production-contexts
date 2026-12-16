---
type_id: PDF-SEG-DRAFT
title: Segment draft layout+balloons+effects
group: pdf
subgroup: production
version: 15
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: depends_on PDF-SEG-CONTEXT instance DONE at source sha; context pack header unit/segment equals scope unit/segment; panel_ids fill is a contiguous panel range of segments_file segment <segment>
  and beat_ids fill equals those panels beats (mint derives both from segments_file, never free; a whole-segment instance fills every panel); locked transcript present at transcript_sha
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
output: 'draft file with panel-beat map covering exactly the panel_ids range beats once (bound to segments_file segment panels and context pack header; range instances together cover the segment, the segment
  is never cut), panel_id list equal to panel_ids fill in order, panel count equal to max_panels fill (= panel_ids length, mint-derived, never a layout cap), balloons as {panel_id,text} objects naming their
  own panel, at most the injected visual-standard maximum and verbatim in the transcript pinned by transcript_sha, effect annotation, purpose copied verbatim from a context-pack claim line (bound to the
  pack by check, carried verbatim in panel_brief), panel_brief, and per-panel brief_file <brief_dir>/<panel_id>.txt carrying panel_id + prompt_file <brief_dir>/<panel_id>.prompt.txt as exact tokens and
  prompt_file itself written per panel carrying panel_id + panel_brief + effect verbatim plus the exact no-text line as the stable prompt (producer output for PDF-PANEL-IMAGE; a named-but-absent prompt_file
  refuses — job-4 HELD finding queueR97; prompt composition r-909 finding a, owner major L4xI3=12 queueR101: panel_brief is image-only, no balloon/lettering instruction and no chat-window/speech-bubble/dialogue-bubble
  wording (narrow panel_brief-only ban, r-1016: that wording invited balloon tiles and BLOCKED a panel; census zero false-refuse) — lettering is PDF-SEG-IMAGE stage — and effect carries the named subjects,
  so generation is never invited to invent poster text); balloon shape for PDF-SEG-IMAGE); per-panel axis_labels exact label list (empty when the panel shows no axes; when panel_brief or effect names an
  axis/axes/scale/spread/dimension the list is non-empty (word-boundary trigger, taxes does not fire) and every label appears verbatim in the context pack or locked transcript, never invented; brief_file
  carries the labels verbatim for PDF-SEG-IMAGE lettering, prompt_file carries the exact no-axis-labels line so generation never renders or invents them -- job-4 axis-label divergence r-910, owner major
  L4xI3=12 n-1980: brief named no labels, both sides invented different ones)'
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
- panel_ids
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
ab_role: none
ab_existing: refuse
deliverables:
- kind: panel_beat_map
  path: plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json")); seg=[x for x in json.load(open("plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json"))["segments"]
    if x["id"]=="S2"]; pids=["P3","P4"]; bids=["B068","B068.1"]; sp=[q["id"] for q in seg[0]["panels"]] if len(seg)==1 else []; i=sp.index(pids[0]) if pids and pids[0] in sp else -1; ok=len(seg)==1 and
    bool(pids) and sp[i:i+len(pids)]==pids and [b for q in seg[0]["panels"][i:i+len(pids)] for b in q["beats"]]==bids and [q["panel_id"] for q in d["panels"]]==pids and sorted(b for q in d["panels"] for
    b in q["beat_ids"])==sorted(bids) and len([b for q in d["panels"] for b in q["beat_ids"]])==len(bids); sys.exit(0 if ok else 1)'' && grep -qx ''unit: unit-07'' plans/job_instances/PDF-SEG-CONTEXT-U7S2-ravi-PROD/context_pack.md
    && grep -qx ''segment: S2'' plans/job_instances/PDF-SEG-CONTEXT-U7S2-ravi-PROD/context_pack.md'
- kind: balloons_effects_briefs
  path: plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json
  check: jq -e --argjson max 2 --argjson maxp 2 --arg bd plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/briefs '(.panels|length)>0 and (.panels|length)<=$maxp and (([.panels[].panel_id]|length)==([.panels[].panel_id]|unique|length))
    and ([.panels[]|select((.panel_id|type)!="string" or (.panel_id|length)==0 or (.balloons|type)!="array" or (.balloons|length)>$max or (.effect|type)!="string" or (.effect|length)==0 or (.panel_brief|type)!="string"
    or (.panel_brief|length)==0 or (.panel_brief|ascii_downcase|contains("balloon")) or (.panel_brief|ascii_downcase|contains("lettering")) or (.panel_brief|ascii_downcase|test("chat window|speech bubble|dialogue
    bubble")) or (.axis_labels|type)!="array" or ([.axis_labels[]|select((type!="string") or (length==0))]|length>0) or ((.axis_labels|length)!=([.axis_labels[]]|unique|length)) or (((.panel_brief+" "+.effect)|ascii_downcase|test("(^|[^a-z])(ax(i|e)s|scale|scales|spread|dimension|dimensions)([^a-z]|$)"))
    and (.axis_labels|length)==0) or (.purpose|type)!="string" or (.purpose|length)==0 or .brief_file!=($bd+"/"+.panel_id+".txt") or .prompt_file!=($bd+"/"+.panel_id+".prompt.txt"))]|length==0) and ([.panels[]|.panel_id
    as $pid|.balloons[]|select((type!="object") or (.panel_id!=$pid) or ((.text|type)!="string") or ((.text|length)==0))]|length==0) and ([.panels[]|select(. as $p|(($p.panel_brief|contains($p.purpose))|not))]|length==0)'
    plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json && python3 -c 'import json,sys; pack=open("plans/job_instances/PDF-SEG-CONTEXT-U7S2-ravi-PROD/context_pack.md").read(); d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json"));
    sys.exit(0 if d["panels"] and all(p["purpose"] in pack for p in d["panels"]) and all(l in open("plans/job_instances/PDF-SEG-CONTEXT-U7S2-ravi-PROD/context_pack.md").read() or l in open("plans/context/units/unit-07/TRANSCRIPT_LOCKED.md").read()
    for p in d["panels"] for l in p["axis_labels"]) else 1)'
- kind: balloons_verbatim
  path: plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json
  check: test $(git hash-object plans/context/units/unit-07/TRANSCRIPT_LOCKED.md) = b7665d70ee2bad3d31558c253ffbe3f121569a40 && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json
    --transcript plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
- kind: brief_files
  path: plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/briefs
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json")); ok=bool(d["panels"]) and all((lambda t,p: p["panel_id"] in t.split() and p["prompt_file"]
    in t.split() and p["panel_brief"] in t and all(l in t for l in p["axis_labels"]))(open(p["brief_file"]).read(),p) and (lambda t,p: p["panel_id"] in t.split() and p["panel_brief"] in t and p["effect"]
    in t and "No text, no letters, no numbers, no speech balloons, no captions in the image." in t and "No axis labels in the image; any axes are drawn unlabelled." in t)(open(p["prompt_file"]).read(),p)
    for p in d["panels"]); sys.exit(0 if ok else 1)'''
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-SEG-DRAFT-U7S2-noema-CONF-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-SEG-DRAFT-U7S2-noema-CONF-submit.md --instance PDF-SEG-DRAFT-U7S2-noema-CONF --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-DRAFT-U7S2-noema-CONF
type_version: 15
lifecycle: DONE
held_on: ''
objective: 'PDF-SEG-DRAFT v15 confirmation round, noema side copy-minted same input queueR273 answering r-1067: unit-07 S2 P3,P4 B068,B068.1; both sides run v15, cross-review, then production unblocks'
source:
- path: plans/job_instances/PDF-SEG-CONTEXT-U7S2-ravi-PROD/context_pack.md
  sha: 1bb4e65f2b436d24bf866943033b6d54fd50c987
- path: plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
  sha: 535f10160e38109cd945ade668d23895e5c42672
- path: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
  sha: b7665d70ee2bad3d31558c253ffbe3f121569a40
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-07
  segment: S2
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF.md
- plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json
- plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/briefs/P3.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/briefs/P3.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/briefs/P4.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/briefs/P4.prompt.txt
- plans/hq/inbox_noema/PDF-SEG-DRAFT-U7S2-noema-CONF-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json
depends_on_instances:
- PDF-SEG-CONTEXT-U7S2-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
done_at: '2026-12-16T18:02:36+00:00'
own_minutes: 1.3
attempts: 1
writer: Noema
reviewer_writer: Ravi
panel_ids:
- P3
- P4
beat_ids:
- B068
- B068.1
transcript: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
transcript_sha: b7665d70ee2bad3d31558c253ffbe3f121569a40
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U7S2-ravi-PROD/context_pack.md
segments_file: plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
unit: unit-07
segment: S2
max_balloons: 2
max_panels: 2
lead_inbox: inbox_noema
draft_file: plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json
brief_dir: plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/briefs
side: noema
run_kind: test
priority: 1
history:
- 2026-12-16T17:47:17+00:00 PLANNED->PENDING minted
- 2026-12-16T17:47:27+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T17:49:45+00:00 CLAIMABLE->CLAIMED by Forward-1245
- '2026-12-16T17:51:32+00:00 CLAIMED->BLOCKED step3 seal refused: deliverable brief_files path plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/briefs is a directory with 4 files and 5/5 deliverable checks
  exit 0, but jobs.py seal requires os.path.isfile for every non-note deliverable (same defect BLOCKED ravi twin Context-1244); fix seal to accept non-empty dir, then reactivate --change'
- '2026-12-16T17:55:32+00:00 BLOCKED->CLAIMABLE attempt 1: seal-directory fix landed in jobs.py _deliverable_present (tldr1247, r-1072): non-empty briefs dir now seals; deliverables already 5/5 exit 0 at
  BLOCKED, reactivate to CLAIMABLE for lane reseal, no content change'
- 2026-12-16T18:01:17+00:00 CLAIMABLE->CLAIMED by Execute-1258
- 2026-12-16T18:02:36+00:00 CLAIMED->RUNNING
- 2026-12-16T18:02:36+00:00 RUNNING->SUBMITTED output /home/hatch/workspace/goals/noema-joining-ravi-s-section-zero-studio/hidden_files/execute-20261216-1258/repo/section-zero/jobs/plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json
- 2026-12-16T18:14:57+00:00 SUBMITTED->IN_REVIEW by ravi-xrev1314
- 2026-12-16T18:14:57+00:00 IN_REVIEW->DONE
held_since: '2026-12-16T17:51:32+00:00'
attempt_history:
- id: PDF-SEG-DRAFT-U7S2-noema-CONF
  by: Forward-1245
  at: '2026-12-16T17:55:32+00:00'
  verdict: killed/reactivated
  cause: 'seal-directory fix landed in jobs.py _deliverable_present (tldr1247, r-1072): non-empty briefs dir now seals; deliverables already 5/5 exit 0 at BLOCKED, reactivate to CLAIMABLE for lane reseal,
    no content change'
changes:
- 'seal-directory fix landed in jobs.py _deliverable_present (tldr1247, r-1072): non-empty briefs dir now seals; deliverables already 5/5 exit 0 at BLOCKED, reactivate to CLAIMABLE for lane reseal, no content
  change'
claimed_by: Execute-1258
claimed_at: '2026-12-16T18:01:17+00:00'
kill_at: '2026-12-16T18:21:17+00:00'
chain_strikes: 0
skill_path: plans/job_types/_skills/PDF-SEG-DRAFT.skill.md
skill_sha: ccdc00e60b3e56a45b334c285066358996be43e82e5445186477325f0a6bdf6a
seal_output: /home/hatch/workspace/goals/noema-joining-ravi-s-section-zero-studio/hidden_files/execute-20261216-1258/repo/section-zero/jobs/plans/job_instances/PDF-SEG-DRAFT-U7S2-noema-CONF/draft.json
reviewed_at: '2026-12-16T18:14:57+00:00'
review_wait_minutes: 12.3
review:
  by: ravi-xrev1314
  verdict: 'yes'
  evidence: '5/5 deliverable checks exit 0 on fresh FETCH_HEAD bytes (cmp identical); P3/P4 panel_ids, beats B068/B068.1, purpose and briefs match context pack + locked transcript; prompt files carry no-text/no-axis-label
    lines. Divergence vs ravi-CONF: P4 axis_labels noema [floor area, age, what it''s built from] vs ravi [] — noema''s is correct (P4 is the same 3D map); second sighting of _later/PDF-SEG-DRAFT same-map-labels
    line (U7S1 R4 P2), escalate to owner'
  at: '2026-12-16T18:14:57+00:00'
---
# PDF-SEG-DRAFT — Segment draft layout+balloons+effects
## 1. Start
Draft segment layout, balloons and effects. Ready only when PDF-SEG-CONTEXT instance DONE at sha; otherwise HELD naming it.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path + one <brief_dir>/<panel_id>.txt AND one <brief_dir>/<panel_id>.prompt.txt per panel in segments_file segment <segment> (panel_ids known at mint; deliverable 4 path is the <brief_dir> directory, so each prompt_file must be named in target_files itself or commit_check submit refuses it as an extra file outside the identity-locked target_files — r10), mint refuses otherwise; panel_ids fill is a contiguous range of segments_file segment <segment> panels (whole segment unless the panel count cannot be drafted inside the size bucket, then contiguous ranges across instances sized to the bucket — layout numbers never shape the story, Hadi 21:07), beat_ids fill is those panels beats in segments order, max_panels fill is panel_ids length, unit/segment/transcript_sha derived at mint from segments_file, scope and the locked transcript blob sha, never free fills. (~1 min)
2. Skeleton layout; exactly the <panel_ids> panels in order (<max_panels> = panel_ids length; a range instance drafts only its range and seals partial-segment coverage honestly, range instances together cover the segment, never cut the scene or segment); panel_id per panel from panel_ids (downstream reference key); balloons verbatim transcript word sequences, at most <max_balloons> per panel (fill read from injected visual standard at mint, STOP if missing, never a free fill); read context_pack first (its cited claims are the segment facts; header already bound by check); beat_ids fill is a JSON array literal derived from segments_file; visual narration; effect annotation, axis_labels per panel (exact labels for any axes the panel shows, each copied verbatim from context pack or locked transcript, empty list when no axes; labels are lettered at PDF-SEG-IMAGE stage from brief_file, never rendered by generation -- brief naming axes with no exact labels is how both job-4 sides invented different ones, r-910), purpose (copied verbatim from a context-pack claim line, bound to the pack by deliverable 2 check; panel_brief carries it verbatim so the image brief cannot drop it — job-3 finding r-889) and panel_brief per panel (image brief only: no balloon placement or lettering instruction in panel_brief, and no chat window / speech bubble / dialogue bubble wording in panel_brief (deliverable 2 refuses it; that phrasing invited balloon tiles, r-1016) — balloons/lettering are PDF-SEG-IMAGE stage, and a brief naming them invites the image model to invent poster text, r-909); balloons are {panel_id,text} objects naming their own panel; write brief_file <brief_dir>/<panel_id>.txt per panel carrying panel_brief plus panel_id and prompt_file <brief_dir>/<panel_id>.prompt.txt as exact whitespace tokens, and write prompt_file itself per panel carrying panel_id plus panel_brief verbatim plus effect verbatim (effect names the panel subjects the brief may only imply) plus the exact lines "No text, no letters, no numbers, no speech balloons, no captions in the image." and "No axis labels in the image; any axes are drawn unlabelled."; brief_file also carries every axis_label verbatim — never copy balloon text into the prompt; that file is the stable prompt PDF-PANEL-IMAGE generates from and sha-pins; naming it without writing it, or without effect/no-text line, refuses at seal (brief_files check opens it). (~7 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted missing beat, panel_ids not a contiguous range of the segment or beat_ids not those panels beats, draft panel list not equal to panel_ids, wrong-segment draft/fill vs segments_file, context header unit/segment mismatch, over-max balloons, panel count not equal to max_panels, duplicate or missing panel_id, balloon naming another panel or bare-string balloon, missing balloons key, empty effect, empty panel_brief, missing/empty purpose, purpose invented (absent from context pack), purpose not carried in panel_brief, brief_file missing or lacking panel_id/prompt_file exact tokens, prompt_file absent/empty or lacking panel_id/panel_brief/effect verbatim or the exact no-text line, panel_brief naming balloons/lettering or chat window/speech bubble/dialogue bubble, axis_labels missing/not a list/duplicate/empty-string, brief or effect naming an axis/scale/spread/dimension with empty axis_labels, scale-worded panel with empty labels, taxes false-positive, axis label absent from context pack and transcript (invented label), brief_file lacking an axis_label verbatim, prompt_file lacking the exact no-axis-labels line, transcript path holding other bytes than transcript_sha, invented balloon words (pdf_checks verbatim) and empty note refuse.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-SEG-DRAFT@v15 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
