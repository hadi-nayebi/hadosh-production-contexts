---
type_id: PDF-SEG-DRAFT
title: Segment draft layout+balloons+effects
group: pdf
subgroup: production
version: 18
status: draft-for-review
graduated_version: 15
graduated_at: '2026-12-16T18:14:57+00:00'
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
side_chats:
- builder
- reviewer
filter_tags:
- pdf
- forward
- transcript-or-pdf-ready
ready_when: depends_on PDF-SEG-CONTEXT instance DONE at source sha; context pack header unit/segment equals scope unit/segment; panel_ids fill is a contiguous panel range of segments_file segment <segment>
  and beat_ids fill equals those panels beats (mint derives both from segments_file, never free; a whole-segment instance fills every panel); locked transcript present at transcript_sha
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: held_on input missing, frozen span, maker would review own work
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
  axis/axes/scale/spread/dimension the list is non-empty (word-boundary trigger, taxes does not fire) and every label appears verbatim in the context pack or locked transcript, never invented; a panel whose
  brief/effect says same/continuation/established map, axes, chart, graph or plot as a previous panel carries that panel axis_labels exactly, non-empty, checker-bound (C082 same map same labels, second
  sighting major, deviation top10 r-1099; r17 word-boundary trigger so roadmap/photograph/paragraph/plotting and same-arrow wording never fire, and a first panel continuing a map from a previous segment/range
  carries non-empty labels bound verbatim to context pack or transcript, since the previous draft is not opened by this check); brief_file carries the labels verbatim for PDF-SEG-IMAGE lettering, prompt_file
  carries the exact no-axis-labels line so generation never renders or invents them -- job-4 axis-label divergence r-910, owner major L4xI3=12 n-1980: brief named no labels, both sides invented different
  ones); readout cards and in-panel labels named in the context pack or approved reference are never dropped (calibration fix 3, SCORE-U4S1): every readout/label is carried verbatim in axis_labels or brief_file
  for PDF-SEG-IMAGE overlay lettering, and a draft omitting a named readout is a reject'
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: sample 5 panels from the draft (not the report), check panel_id/brief/balloon words against transcript; pass only if <=1/5 wrong, with evidence; plus every readout card/label named in context
  pack or approved reference present verbatim in axis_labels/brief_file (dropped readout = reject); on a calibration round over approved-unit context expected verdict PASS, a FAIL is a type fault or a finding
  for Hadi (D31)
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
info_flow: transcript->PDF
compartment: segment
ab_role: none
ab_existing: refuse
deliverables:
- kind: panel_beat_map
  path: plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json")); seg=[x for x in json.load(open("plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json"))["segments"]
    if x["id"]=="S1"]; pids=["P1","P2"]; bids=["B066","B067"]; sp=[q["id"] for q in seg[0]["panels"]] if len(seg)==1 else []; i=sp.index(pids[0]) if pids and pids[0] in sp else -1; ok=len(seg)==1 and bool(pids)
    and sp[i:i+len(pids)]==pids and [b for q in seg[0]["panels"][i:i+len(pids)] for b in q["beats"]]==bids and [q["panel_id"] for q in d["panels"]]==pids and sorted(b for q in d["panels"] for b in q["beat_ids"])==sorted(bids)
    and len([b for q in d["panels"] for b in q["beat_ids"]])==len(bids); sys.exit(0 if ok else 1)'' && grep -qx ''unit: unit-07'' plans/job_instances/PDF-SEG-CONTEXT-U7S1-ravi-R4/context_pack.md && grep
    -qx ''segment: S1'' plans/job_instances/PDF-SEG-CONTEXT-U7S1-ravi-R4/context_pack.md'
- kind: balloons_effects_briefs
  path: plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json
  check: 'jq -e --argjson max 2 --argjson maxp 2 --arg bd plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/briefs ''(.panels|length)>0 and (.panels|length)<=$maxp and (([.panels[].panel_id]|length)==([.panels[].panel_id]|unique|length))
    and ([.panels[]|select((.panel_id|type)!="string" or (.panel_id|length)==0 or (.balloons|type)!="array" or (.balloons|length)>$max or (.effect|type)!="string" or (.effect|length)==0 or (.panel_brief|type)!="string"
    or (.panel_brief|length)==0 or (.panel_brief|ascii_downcase|contains("balloon")) or (.panel_brief|ascii_downcase|contains("lettering")) or (.panel_brief|ascii_downcase|test("chat window|speech bubble|dialogue
    bubble")) or (.axis_labels|type)!="array" or ([.axis_labels[]|select((type!="string") or (length==0))]|length>0) or ((.axis_labels|length)!=([.axis_labels[]]|unique|length)) or (((.panel_brief+" "+.effect)|ascii_downcase|test("(^|[^a-z])(ax(i|e)s|scale|scales|spread|dimension|dimensions)([^a-z]|$)"))
    and (.axis_labels|length)==0) or (.purpose|type)!="string" or (.purpose|length)==0 or .brief_file!=($bd+"/"+.panel_id+".txt") or .prompt_file!=($bd+"/"+.panel_id+".prompt.txt"))]|length==0) and ([.panels[]|.panel_id
    as $pid|.balloons[]|select((type!="object") or (.panel_id!=$pid) or ((.text|type)!="string") or ((.text|length)==0))]|length==0) and ([.panels[]|select(. as $p|(($p.panel_brief|contains($p.purpose))|not))]|length==0)''
    plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json && python3 -c ''import json,sys,re; pack=open("plans/job_instances/PDF-SEG-CONTEXT-U7S1-ravi-R4/context_pack.md").read(); d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json"));
    trig=lambda p: bool(re.search(r"(^|[^a-z])same +([a-z]+ +){0,2}(map|axes|axis|chart|graph|plot)([^a-z]|$)|(^|[^a-z])same point on the (map|chart|graph|plot)([^a-z]|$)|(^|[^a-z])(continuation|continuing|established)([^a-z]|$)[^.]{0,30}[^a-z](map|axes|axis|chart|graph|plot)([^a-z]|$)|(^|[^a-z])(map|axes|axis|chart|graph|plot)([^a-z]|$)[^.]{0,30}[^a-z](continuation|continuing|returns|again)([^a-z]|$)|(^|[^a-z])previous
    panel''?s? +([a-z]+ +){0,2}(map|axes|axis|chart|graph|plot)([^a-z]|$)",(p["panel_brief"]+" "+p["effect"]).lower())); sys.exit(0 if d["panels"] and all(p["purpose"] in pack for p in d["panels"]) and
    all(l in pack or l in open("plans/context/units/unit-07/TRANSCRIPT_LOCKED.md").read() for p in d["panels"] for l in p["axis_labels"]) and all(not trig(p) or (len(p["axis_labels"])>0 and (i==0 or p["axis_labels"]==d["panels"][i-1]["axis_labels"]))
    for i,p in enumerate(d["panels"])) else 1)'''
- kind: balloons_verbatim
  path: plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json
  check: test $(git hash-object plans/context/units/unit-07/TRANSCRIPT_LOCKED.md) = b7665d70ee2bad3d31558c253ffbe3f121569a40 && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json
    --transcript plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
- kind: brief_files
  path: plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/briefs
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json")); ok=bool(d["panels"]) and all((lambda t,p: p["panel_id"] in t.split() and p["prompt_file"]
    in t.split() and p["panel_brief"] in t and all(l in t for l in p["axis_labels"]))(open(p["brief_file"]).read(),p) and (lambda t,p: p["panel_id"] in t.split() and p["panel_brief"] in t and p["effect"]
    in t and "No text, no letters, no numbers, no speech balloons, no captions in the image." in t and "No axis labels in the image; any axes are drawn unlabelled." in t)(open(p["prompt_file"]).read(),p)
    for p in d["panels"]); sys.exit(0 if ok else 1)'''
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-SEG-DRAFT-U7S1-noema-REG1-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-SEG-DRAFT-U7S1-noema-REG1-submit.md --instance PDF-SEG-DRAFT-U7S1-noema-REG1 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: PDF-SEG-DRAFT-U7S1-noema-REG1
type_version: 18
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round (Hadi 2026-12-16 23:38-23:42, graduated type re-tested): run_kind test, earns no star, accept_output false - output NOT accepted into production unless a lead re-checks; a FAIL
  reopens the type (proposal to Noema, not settled). PDF-SEG-DRAFT v18 draft unit-07 S1 panels P1,P2 (B066,B067) from PDF-SEG-CONTEXT-U7S1-ravi-R4 context pack. Owed work: unit-07 S1 has no production draft
  - only test drafts PDF-SEG-DRAFT-U7S1-ravi-R4/noema-R4 at v14 DONE; S2-S4 have production drafts. Objective: first production-grade draft of S1 at current v18 (axis_labels/readout rules) from the existing
  DONE R4 context pack.'
source:
- path: plans/job_instances/PDF-SEG-CONTEXT-U7S1-ravi-R4/context_pack.md
  sha: bcfa223099f6726319f85183fdc949cfdb61a2e7
- path: plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
  sha: 535f10160e38109cd945ade668d23895e5c42672
- path: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
  sha: b7665d70ee2bad3d31558c253ffbe3f121569a40
- path: plans/context/STANDARDS.draft.json
  sha: 639904e5b24e71e594499f938ae8cc6baafe6cb3
scope:
  video: section-zero
  unit: unit-07
  segment: S1
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1.md
- plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json
- plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/briefs/P1.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/briefs/P2.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/briefs/P1.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/briefs/P2.prompt.txt
- plans/hq/inbox_noema/PDF-SEG-DRAFT-U7S1-noema-REG1-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json
depends_on_instances:
- PDF-SEG-CONTEXT-U7S1-ravi-R4
parent_instance: ''
redo_of: ''
deadline: ''
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-18T09:34:35+00:00'
own_minutes: 6
attempts: 3
side: noema
run_kind: test
accept_output: false
hadi_exception: 'Hadi 2026-12-16 23:38-23:42: mint next two test rounds for ALL 14 PDF-system types, both sides, graduated included, at once'
priority: 13
lead_inbox: inbox_noema
draft_file: plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json
panel_ids:
- P1
- P2
beat_ids:
- B066
- B067
transcript: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
transcript_sha: b7665d70ee2bad3d31558c253ffbe3f121569a40
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U7S1-ravi-R4/context_pack.md
segments_file: plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
unit: unit-07
segment: S1
brief_dir: plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/briefs
max_balloons: 2
max_panels: 2
input_sha: 20337a5f8bb6add9b2888bed6d819e0abe3e7b45
history:
- 2026-12-17T04:57:53+00:00 PLANNED->PENDING minted
- 2026-12-17T05:00:38+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-17T05:51:15+00:00 CLAIMABLE->CLAIMED by Production-0050
- '2026-12-17T05:51:54+00:00 CLAIMED->BLOCKED step2 halted: claim output failed runtime safety check; worker did not execute work introduced by that output; agent/main to reactivate with a changed, verified
  instruction path'
- '2026-12-17T06:02:20+00:00 BLOCKED->CLAIMABLE attempt 1: A-175: lane_wake --claim now writes the injection to a file and prints a compact receipt (path+sha256); the 0050 halt was the safety check on 36
  KB instruction-dense claim stdout; 0053 same path via file finished DONE'
- '2026-12-17T06:18:29+00:00 CLAIMABLE->HELD A-175 repin: reactivate 06:02Z pinned STANDARDS.draft.json to transient unlanded blob 3622f907 (jobcommit rule 21 refused); held to re-reactivate onto landed
  443b3db'
- '2026-12-17T06:18:30+00:00 HELD->CLAIMABLE attempt 2: A-175 repin: STANDARDS.draft.json pin moved from unlanded 3622f907 to landed 443b3db; claim receipt fix (lane_wake 174/174) is the instruction-path
  change'
- 2026-12-17T07:31:41+00:00 CLAIMABLE->CLAIMED by Reviews-0208
- 2026-12-17T08:42:34+00:00 CLAIMED->KILLED passed kill_at 2026-12-17T07:51:41+00:00 (20 min)
- '2026-12-18T08:39:50+00:00 KILLED->CLAIMABLE inputs ready reactivate noema-pipeline-next0290 attempts 2->3 claim fields cleared, pair PDF-SEG-DRAFT-U7S1-ravi-REG1 DONE identical input_sha, skill_sha injected-body
  verified equal both copies, dep SEG-CONTEXT U7S1-ravi-R4 DONE, volatile STANDARDS.draft repin 443b3db78fb0->639904e5b24e; change named at kill: different worker claims within kill window, never merge
  partial (expired claim Reviews-0208, no seal)'
- 2026-12-18T09:34:35+00:00 CLAIMABLE->CLAIMED by noema-pipeline-next0350
- 2026-12-18T09:34:35+00:00 CLAIMED->RUNNING
- 2026-12-18T09:34:35+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json
- ? 2026-12-18T11:15:52+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-pipeline-next0470 non-maker, seal sampled 5 claims 0 wrong
  : pair ravi-REG1 DONE identical input_sha 20337a5f8bb6; draft panels P1/P2 beats B066/B067 equal segments_file S1, balloons 2/2 verbatim locked transcript naming own panel; axis_labels floor area + age
    both panels; purpose verbatim context pack carried in panel_brief; brief/prompt files carry panel_id, brief, effect, exact no-text and no-axis-labels lines
- '2026-12-18T11:18:28+00:00 IN_REVIEW->IN_REVIEW review reassigned ravi-cross-review -> fallback-lane: review deadline 30m exceeded: submitted 2026-12-18T09:34:35+00:00, age 104m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-18T11:19:49+00:00 IN_REVIEW->DONE
run_by_other_side: ravi-Production after 50m claim deadline
paired_makers:
- Production
- Context
attempt_history:
- id: PDF-SEG-DRAFT-U7S1-noema-REG1
  by: Production-0050
  at: '2026-12-17T06:02:20+00:00'
  verdict: killed/reactivated
  cause: 'A-175: lane_wake --claim now writes the injection to a file and prints a compact receipt (path+sha256); the 0050 halt was the safety check on 36 KB instruction-dense claim stdout; 0053 same path
    via file finished DONE'
- id: PDF-SEG-DRAFT-U7S1-noema-REG1
  by: ''
  at: '2026-12-17T06:18:30+00:00'
  verdict: killed/reactivated
  cause: 'A-175 repin: STANDARDS.draft.json pin moved from unlanded 3622f907 to landed 443b3db; claim receipt fix (lane_wake 174/174) is the instruction-path change'
changes:
- 'A-175: lane_wake --claim now writes the injection to a file and prints a compact receipt (path+sha256); the 0050 halt was the safety check on 36 KB instruction-dense claim stdout; 0053 same path via
  file finished DONE'
- 'A-175 repin: STANDARDS.draft.json pin moved from unlanded 3622f907 to landed 443b3db; claim receipt fix (lane_wake 174/174) is the instruction-path change'
chain_strikes: 0
held_count: 1
claimed_by: noema-pipeline-next0350
claimed_at: '2026-12-18T09:34:35+00:00'
kill_at: '2026-12-18T09:54:35+00:00'
skill_path: plans/job_types/_skills/PDF-SEG-DRAFT.skill.md
skill_sha: ebec009fc4c8e327b0a89a83cf8d1375aaaa4c6a2c2b6f26f26bbead920c33f2
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
claimed_head: 9e2cedf5873057bbcc875f267afa6ee6fbddd6e9
seal_output: plans/job_instances/PDF-SEG-DRAFT-U7S1-noema-REG1/draft.json
side_review:
  by: noema-pipeline-next0470
  verdict: 'yes'
  evidence: pair ravi-REG1 DONE identical input_sha 20337a5f8bb6; draft panels P1/P2 beats B066/B067 equal segments_file S1, balloons 2/2 verbatim locked transcript naming own panel; axis_labels floor area
    + age both panels; purpose verbatim context pack carried in panel_brief; brief/prompt files carry panel_id, brief, effect, exact no-text and no-axis-labels lines
  at: '2026-12-18T11:15:52+00:00'
side_reviews:
- by: noema-pipeline-next0470
  verdict: 'yes'
  at: '2026-12-18T11:15:52+00:00'
killed_count: 1
critique:
- pass: 1
  by: Production
  at: '2026-12-18T08:42:50+00:00'
  verdict: flagged
  note: 'Production 0340 pass1: audit C3 pair ravi-REG1 DONE pins STANDARDS.draft.json adc2efa6 vs noema 639904e5 (not same input; 03:39Z reactivate repinned only noema copy), C9 pinned v18 < current v19
    (objective says current v18), C45 minted_by/writer None so pass2 non-minting cannot bind; context/segments/transcript shas match pair, dep SEG-CONTEXT-U7S1-ravi-R4 DONE, held_on empty exact'
  side: ravi
reassigned_from: ravi-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-18T09:34:35+00:00, age 104m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-18T11:18:28+00:00'
reviewed_at: '2026-12-18T11:19:49+00:00'
reviewed_by_fallback: testb after ?m deadline
review_wait_minutes: 105.2
review:
  by: ravi-TestB-agent
  verdict: 'yes'
  evidence: 'TestB 0617: checks 4/5 quoting A-153, balloons verbatim, partner identical, side_review yes IN_REVIEW'
  at: '2026-12-18T11:19:49+00:00'
---

# PDF-SEG-DRAFT — Segment draft layout+balloons+effects

## 1. Start
Draft segment layout, balloons and effects. Ready only when PDF-SEG-CONTEXT instance DONE at sha; otherwise HELD naming it.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.

## 3. Steps (stamp each step's start time in the job file)
1. Verify claim (1 min): picker already claimed this instance for you; confirm claimed_by names you, never claim or commit a claim yourself.
2. Skeleton layout; exactly the <panel_ids> panels in order (<max_panels> = panel_ids length; a range instance drafts only its range and seals partial-segment coverage honestly, range instances together cover the segment, never cut the scene or segment); panel_id per panel from panel_ids (downstream reference key); balloons verbatim transcript word sequences, at most <max_balloons> per panel (fill read from injected visual standard at mint, STOP if missing, never a free fill); read context_pack first (its cited claims are the segment facts; header already bound by check); beat_ids fill is a JSON array literal derived from segments_file; visual narration; effect annotation, axis_labels per panel (exact labels for any axes the panel shows, each copied verbatim from context pack or locked transcript, empty list when no axes; labels are lettered at PDF-SEG-IMAGE stage from brief_file, never rendered by generation -- brief naming axes with no exact labels is how both job-4 sides invented different ones, r-910; a panel continuing the same map/axes/chart/graph/plot as a previous panel carries that panel's axis_labels exactly and non-empty, and a first panel continuing a map from a previous segment/range carries the established labels non-empty copied verbatim from context pack or transcript -- deliverable 2 refuses empty or differing labels, C082/r17), purpose (copied verbatim from a context-pack claim line, bound to the pack by deliverable 2 check; panel_brief carries it verbatim so the image brief cannot drop it — job-3 finding r-889) and panel_brief per panel (image brief only: no balloon placement or lettering instruction in panel_brief, and no chat window / speech bubble / dialogue bubble wording in panel_brief (deliverable 2 refuses it; that phrasing invited balloon tiles, r-1016) — balloons/lettering are PDF-SEG-IMAGE stage, and a brief naming them invites the image model to invent poster text, r-909); balloons are {panel_id,text} objects naming their own panel; write brief_file <brief_dir>/<panel_id>.txt per panel carrying panel_brief plus panel_id and prompt_file <brief_dir>/<panel_id>.prompt.txt as exact whitespace tokens, and write prompt_file itself per panel carrying panel_id plus panel_brief verbatim plus effect verbatim (effect names the panel subjects the brief may only imply) plus the exact lines "No text, no letters, no numbers, no speech balloons, no captions in the image." and "No axis labels in the image; any axes are drawn unlabelled."; brief_file also carries every axis_label verbatim — never copy balloon text into the prompt; that file is the stable prompt PDF-PANEL-IMAGE generates from and sha-pins; naming it without writing it, or without effect/no-text line, refuses at seal (brief_files check opens it). (~7 min)
3. Seal (1 min): Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min).

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted missing beat, panel_ids not a contiguous range of the segment or beat_ids not those panels beats, draft panel list not equal to panel_ids, wrong-segment draft/fill vs segments_file, context header unit/segment mismatch, over-max balloons, panel count not equal to max_panels, duplicate or missing panel_id, balloon naming another panel or bare-string balloon, missing balloons key, empty effect, empty panel_brief, missing/empty purpose, purpose invented (absent from context pack), purpose not carried in panel_brief, brief_file missing or lacking panel_id/prompt_file exact tokens, prompt_file absent/empty or lacking panel_id/panel_brief/effect verbatim or the exact no-text line, panel_brief naming balloons/lettering or chat window/speech bubble/dialogue bubble, axis_labels missing/not a list/duplicate/empty-string, brief or effect naming an axis/scale/spread/dimension with empty axis_labels, scale-worded panel with empty labels, taxes false-positive, axis label absent from context pack and transcript (invented label), same/continuation/established-map panel with empty or differing axis_labels from the previous panel, or first such panel with empty labels (C082, word-boundary trigger r17), brief_file lacking an axis_label verbatim, prompt_file lacking the exact no-axis-labels line, transcript path holding other bytes than transcript_sha, invented balloon words (pdf_checks verbatim) and empty note refuse.
- Calibration plants: readout card/label named in context pack or approved reference dropped from axis_labels and brief_file refuses at review; approved-unit CAL context passes or FAIL recorded as type fault/finding for Hadi (D31).

## 5. Report + git stamp
Subject: `<instance_id> segment draft (layout, balloons, readouts carried)`
Trailers: `Job-Type: PDF-SEG-DRAFT@v18` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
