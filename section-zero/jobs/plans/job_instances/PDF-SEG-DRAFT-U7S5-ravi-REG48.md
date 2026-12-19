---
type_id: PDF-SEG-DRAFT
title: Segment draft layout+balloons+effects
group: pdf
subgroup: production
version: 20
style_examples: true
status: draft-for-review
graduated_version: 18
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
  path: plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json")); seg=[x for x in json.load(open("plans/job_instances/PDF-SEGMENT-U7-pool-PROD/segments.json"))["segments"]
    if x["id"]=="S5"]; pids=["P10","P11","P12","P13"]; bids=["B078","B081","B082","B079"]; sp=[q["id"] for q in seg[0]["panels"]] if len(seg)==1 else []; i=sp.index(pids[0]) if pids and pids[0] in sp else
    -1; ok=len(seg)==1 and bool(pids) and sp[i:i+len(pids)]==pids and [b for q in seg[0]["panels"][i:i+len(pids)] for b in q["beats"]]==bids and [q["panel_id"] for q in d["panels"]]==pids and sorted(b for
    q in d["panels"] for b in q["beat_ids"])==sorted(bids) and len([b for q in d["panels"] for b in q["beat_ids"]])==len(bids); sys.exit(0 if ok else 1)'' && grep -qx ''unit: unit-07'' plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md
    && grep -qx ''segment: S5'' plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md'
- kind: balloons_effects_briefs
  path: plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json
  check: 'jq -e --argjson max 2 --argjson maxp 4 --arg bd plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs ''(.panels|length)>0 and (.panels|length)<=$maxp and (([.panels[].panel_id]|length)==([.panels[].panel_id]|unique|length))
    and ([.panels[]|select((.panel_id|type)!="string" or (.panel_id|length)==0 or (.balloons|type)!="array" or (.balloons|length)>$max or (.effect|type)!="string" or (.effect|length)==0 or (.panel_brief|type)!="string"
    or (.panel_brief|length)==0 or (.panel_brief|ascii_downcase|contains("balloon")) or (.panel_brief|ascii_downcase|contains("lettering")) or (.panel_brief|ascii_downcase|test("chat window|speech bubble|dialogue
    bubble")) or (.axis_labels|type)!="array" or ([.axis_labels[]|select((type!="string") or (length==0))]|length>0) or ((.axis_labels|length)!=([.axis_labels[]]|unique|length)) or (((.panel_brief+" "+.effect)|ascii_downcase|test("(^|[^a-z])(ax(i|e)s|scale|scales|spread|dimension|dimensions)([^a-z]|$)"))
    and (.axis_labels|length)==0) or (.purpose|type)!="string" or (.purpose|length)==0 or .brief_file!=($bd+"/"+.panel_id+".txt") or .prompt_file!=($bd+"/"+.panel_id+".prompt.txt"))]|length==0) and ([.panels[]|.panel_id
    as $pid|.balloons[]|select((type!="object") or (.panel_id!=$pid) or ((.text|type)!="string") or ((.text|length)==0))]|length==0) and ([.panels[]|select(. as $p|(($p.panel_brief|contains($p.purpose))|not))]|length==0)''
    plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json && python3 -c ''import json,sys,re; pack=open("plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md").read(); d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json"));
    trig=lambda p: bool(re.search(r"(^|[^a-z])same +([a-z]+ +){0,2}(map|axes|axis|chart|graph|plot)([^a-z]|$)|(^|[^a-z])same point on the (map|chart|graph|plot)([^a-z]|$)|(^|[^a-z])(continuation|continuing|established)([^a-z]|$)[^.]{0,30}[^a-z](map|axes|axis|chart|graph|plot)([^a-z]|$)|(^|[^a-z])(map|axes|axis|chart|graph|plot)([^a-z]|$)[^.]{0,30}[^a-z](continuation|continuing|returns|again)([^a-z]|$)|(^|[^a-z])previous
    panel(\x27s|s)? +([a-z]+ +){0,2}(map|axes|axis|chart|graph|plot)([^a-z]|$)",(p["panel_brief"]+" "+p["effect"]).lower())); sys.exit(0 if d["panels"] and all(p["purpose"] in pack for p in d["panels"])
    and all(l in pack or l in open("plans/context/units/unit-07/TRANSCRIPT_LOCKED.md").read() for p in d["panels"] for l in p["axis_labels"]) and all(not trig(p) or (len(p["axis_labels"])>0 and (i==0 or
    p["axis_labels"]==d["panels"][i-1]["axis_labels"])) for i,p in enumerate(d["panels"])) else 1)'''
- kind: balloons_verbatim
  path: plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json
  check: test $(git hash-object plans/context/units/unit-07/TRANSCRIPT_LOCKED.md) = b7665d70ee2bad3d31558c253ffbe3f121569a40 && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json
    --transcript plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
- kind: brief_files
  path: plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json")); ok=bool(d["panels"]) and all((lambda t,p: p["panel_id"] in t.split() and p["prompt_file"]
    in t.split() and p["panel_brief"] in t and all(l in t for l in p["axis_labels"]))(open(p["brief_file"]).read(),p) and (lambda t,p: p["panel_id"] in t.split() and p["panel_brief"] in t and p["effect"]
    in t and "No text, no letters, no numbers, no speech balloons, no captions in the image." in t and "No axis labels in the image; any axes are drawn unlabelled." in t)(open(p["prompt_file"]).read(),p)
    for p in d["panels"]); sys.exit(0 if ok else 1)'''
- kind: hq_note
  path: plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48.files/submit.md --instance PDF-SEG-DRAFT-U7S5-ravi-REG48 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: PDF-SEG-DRAFT-U7S5-ravi-REG48
type_version: 20
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG48 (graduated PDF-SEG-DRAFT re-tested at current type version v20; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input: unit-07
  S5 panels P10,P11,P12,P13 beats B078,B081,B082,B079 from DONE PDF-SEG-CONTEXT-U7S5-ravi-REG44 context pack (same pack both sides) and DONE PDF-SEGMENT-U7-pool-PROD segments.json. Why this fill: REG21
  covered unit-07 S2 draft and REG22 unit-07 S3 draft; unit-07 S5 is the next segment whose context producer REG44 is DONE both sides and which has no prior draft pair at v20 (S4 draft exists only as old
  pool production under prior segmentation). Aspect: size, age, and speed join them each with a direction of its own; the directions regroup into families - wood and stone from nature, boats houses and
  bricks things people make, size age and speed how we describe them; patrol, sport, and transport gather as things people do; together these directions make our concept space with room for many more, exactly
  as locked B078/B081/B082/B079; no S4 material repeated as new, no Unit 8 sphere material invented. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md
  sha: 8961e06145209bb8581330a258185c3a8438517a
- path: plans/job_instances/PDF-SEGMENT-U7-pool-PROD/segments.json
  sha: 8f82a9dd42967a5e01122cf718d75eabe4d29a76
- path: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
  sha: b7665d70ee2bad3d31558c253ffbe3f121569a40
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-07
  segment: S5
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48.md
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P10.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P10.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P11.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P11.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P12.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P12.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P13.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P13.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P10.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P10.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P11.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P11.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P12.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P12.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P13.txt
- plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs/P13.prompt.txt
depends_on_instances:
- PDF-SEG-CONTEXT-U7S5-ravi-REG44
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-1655
claimed_at: '2026-12-19T21:55:46+00:00'
maker_run: TestB-1655
held_since: ''
held_minutes: 0
done_at: '2026-12-19T21:59:18+00:00'
own_minutes: 3.5
attempts: 0
side: ravi
run_kind: test
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
priority: 10
lead_inbox: inbox_ravi
draft_file: plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json
panel_ids:
- P10
- P11
- P12
- P13
beat_ids:
- B078
- B081
- B082
- B079
transcript: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
transcript_sha: b7665d70ee2bad3d31558c253ffbe3f121569a40
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U7S5-ravi-REG44/context_pack.md
segments_file: plans/job_instances/PDF-SEGMENT-U7-pool-PROD/segments.json
unit: unit-07
segment: S5
brief_dir: plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/briefs
max_balloons: 2
max_panels: 4
input_space: unit-07 S5 concept-space families segment (PDF-SEG-CONTEXT-U7S5-ravi-REG44 pack); first unit-07 S5 draft pair at v20
skill_path: plans/job_types/_skills/PDF-SEG-DRAFT.skill.md
step_stamps_missing: true
standards_file: plans/context/STANDARDS.draft.json
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
panel_list: plans/job_instances/PDF-SEGMENT-U7-pool-PROD/segments.json
segments_sha: 8f82a9dd42967a5e01122cf718d75eabe4d29a76
input_sha: 831d1f2f41642acc555ebc55f1982de288205c0c
skill_sha: ebec009fc4c8e327b0a89a83cf8d1375aaaa4c6a2c2b6f26f26bbead920c33f2
critique:
- pass: 1
  by: ravi-mint1644
  at: '2026-12-19T21:45:20+00:00'
  verdict: clean
  note: 'pass1 checked twice (create-criticize-update x2): (1) unit-07 S5 panels P10-P13 beats B078/B081/B082/B079 exact in DONE pool-PROD segments 8f82a9dd, DONE REG44 context pack 8961e061 both sides,
    transcript b7665d70 standards 02ed877b pins blob-exact fresh FETCH_HEAD 92061598, first U7S5 draft pair at v20 distinct from REG21 U7S2/REG22 U7S3, objective matches locked regroup/concept-space, priority10
    held_on empty. (2) recheck: pair input_sha 831d1f2f skill_sha ebec009f identical, mint_critique audit p0 clean both exit0, targets side-disjoint briefs P10-P13, accept_output false; pass2 owed non-minting
    side, leave PENDING (Noema stopped 16:42: pass2 = independent non-maker Ravi worker via fallback/machinery update, never wait Noema)'
  side: ravi
- pass: 2
  by: ravi-critic1646
  at: '2026-12-19T21:55:13+00:00'
  verdict: clean
  note: 'pass2 distinct-stream single-lead (Hadi 2026-12-19 16:42 Noema stopped): mint_critique audit clean exit0 both copies, pair inputs/pins/objective as pass1 verified (U7S5 P10-P13, REG44 context,
    transcript/standards pins), critic distinct from minter ravi, pass1 ravi-mint1644 and input maker context-1246; side label alone no longer refuses'
  side: ravi
minted_by: ravi
history:
- 2026-12-19T21:44:17+00:00 PLANNED->PENDING minted
- 2026-12-19T21:55:42+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-19T21:55:46+00:00 CLAIMABLE->CLAIMED by TestB-1655
- 2026-12-19T21:59:18+00:00 CLAIMED->RUNNING
- 2026-12-19T21:59:18+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json
- 2026-12-19T22:01:35+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
- 2026-12-19T22:12:47+00:00 IN_REVIEW->DONE
- 2026-12-19T22:37:05+00:00 DONE->DONE side-review re-stamp yes by ravi-sprint1725 over gate-invalid evidence
kill_at: '2026-12-19T22:15:46+00:00'
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
seal_output: plans/job_instances/PDF-SEG-DRAFT-U7S5-ravi-REG48/draft.json
side_review:
  by: ravi-sprint1725
  verdict: 'yes'
  evidence: 'sampled 5 claims vs transcript blob b7665d70ee2b and context pack 8961e0614520, 0/5 wrong: (1) P10 B078 balloon verbatim Size age speed; (2) P11 B081 balloons verbatim regroup; (3) P12 B082
    balloons verbatim; (4) P13 B079 balloons verbatim; (5) panel/beat map P10-P13 = B078 B081 B082 B079, briefs present'
  at: '2026-12-19T22:37:05+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-19T22:01:35+00:00'
- by: TestB-agent
  verdict: 'yes'
  evidence: 'sampled claims: (1) P10 balloon B078 verbatim Size age speed, (2) P11 balloon B081 verbatim regroup, (3) axis_labels [] on panels, (4) purpose pack-verbatim concept space, (5) briefs match
    beats B078 B081; wrong-count 0/5; cites/blob/sha draft.json checked, checks 5/5'
  at: '2026-12-19T22:01:35+00:00'
  superseded_at: '2026-12-19T22:37:05+00:00'
  superseded_reason: evidence failed sample-5 gate, unlandable (n-3181)
- by: ravi-sprint1725
  verdict: 'yes'
  at: '2026-12-19T22:37:05+00:00'
reviewed_at: '2026-12-19T22:12:47+00:00'
review_wait_minutes: 13.5
review:
  by: ravi-Production-agent
  verdict: 'yes'
  evidence: sampled (1) P10 B078 (2) P11 B081 (3) P12 B082 (4) P13 B079 (5) verbatim balloons briefs; wrong 0/5; cites @b7665d70ee2b blobs resolved
  at: '2026-12-19T22:12:47+00:00'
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
- Deliverable check 2 shell-parses under bash -n verbatim after fills (v20: apostrophe in the previous-panel regex escaped as \x27 inside the single-quoted python3 -c; REG11 both copies bash -n exit 2 on the v19 string).

## 5. Report + git stamp
Subject: `<instance_id> segment draft (layout, balloons, readouts carried)`
Trailers: `Job-Type: PDF-SEG-DRAFT@v20` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
