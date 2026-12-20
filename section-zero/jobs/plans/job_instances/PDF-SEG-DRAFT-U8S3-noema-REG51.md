---
type_id: PDF-SEG-DRAFT
title: Segment draft layout+balloons+effects
group: pdf
subgroup: production
version: 21
style_examples: true
status: draft-for-review
graduated_version: 20
graduated_at: '2026-12-19T20:28:01+00:00'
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
  path: plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json")); seg=[x for x in json.load(open("plans/job_instances/PDF-SEGMENT-U8-ravi-REG13/segments.json"))["segments"]
    if x["id"]=="S3"]; pids=["P7","P8","P9","P10"]; bids=["B080","B080.1","B082.1","B082.2"]; sp=[q["id"] for q in seg[0]["panels"]] if len(seg)==1 else []; i=sp.index(pids[0]) if pids and pids[0] in sp
    else -1; ok=len(seg)==1 and bool(pids) and sp[i:i+len(pids)]==pids and [b for q in seg[0]["panels"][i:i+len(pids)] for b in q["beats"]]==bids and [q["panel_id"] for q in d["panels"]]==pids and sorted(b
    for q in d["panels"] for b in q["beat_ids"])==sorted(bids) and len([b for q in d["panels"] for b in q["beat_ids"]])==len(bids); sys.exit(0 if ok else 1)'' && grep -qx ''unit: unit-08'' plans/job_instances/PDF-SEG-CONTEXT-U8S3-ravi-REG46/context_pack.md
    && grep -qx ''segment: S3'' plans/job_instances/PDF-SEG-CONTEXT-U8S3-ravi-REG46/context_pack.md'
- kind: balloons_effects_briefs
  path: plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json
  check: 'jq -e --argjson max 2 --argjson maxp 4 --arg bd plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs ''(.panels|length)>0 and (.panels|length)<=$maxp and (([.panels[].panel_id]|length)==([.panels[].panel_id]|unique|length))
    and ([.panels[]|select((.panel_id|type)!="string" or (.panel_id|length)==0 or (.balloons|type)!="array" or (.balloons|length)>$max or (.effect|type)!="string" or (.effect|length)==0 or (.panel_brief|type)!="string"
    or (.panel_brief|length)==0 or (.panel_brief|ascii_downcase|contains("balloon")) or (.panel_brief|ascii_downcase|contains("lettering")) or (.panel_brief|ascii_downcase|test("chat window|speech bubble|dialogue
    bubble")) or (.axis_labels|type)!="array" or ([.axis_labels[]|select((type!="string") or (length==0))]|length>0) or ((.axis_labels|length)!=([.axis_labels[]]|unique|length)) or (((.panel_brief+" "+.effect)|ascii_downcase|test("(^|[^a-z])(ax(i|e)s|scale|scales|spread|dimension|dimensions)([^a-z]|$)"))
    and (.axis_labels|length)==0) or (.purpose|type)!="string" or (.purpose|length)==0 or .brief_file!=($bd+"/"+.panel_id+".txt") or .prompt_file!=($bd+"/"+.panel_id+".prompt.txt"))]|length==0) and ([.panels[]|.panel_id
    as $pid|.balloons[]|select((type!="object") or (.panel_id!=$pid) or ((.text|type)!="string") or ((.text|length)==0))]|length==0) and ([.panels[]|select(. as $p|(($p.panel_brief|contains($p.purpose))|not))]|length==0)''
    plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json && python3 -c ''import json,sys,re; pack=open("plans/job_instances/PDF-SEG-CONTEXT-U8S3-ravi-REG46/context_pack.md").read(); d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json"));
    trig=lambda p: bool(re.search(r"(^|[^a-z])same +([a-z]+ +){0,2}(map|axes|axis|chart|graph|plot)([^a-z]|$)|(^|[^a-z])same point on the (map|chart|graph|plot)([^a-z]|$)|(^|[^a-z])(continuation|continuing|established)([^a-z]|$)[^.]{0,30}[^a-z](map|axes|axis|chart|graph|plot)([^a-z]|$)|(^|[^a-z])(map|axes|axis|chart|graph|plot)([^a-z]|$)[^.]{0,30}[^a-z](continuation|continuing|returns|again)([^a-z]|$)|(^|[^a-z])previous
    panel(\x27s|s)? +([a-z]+ +){0,2}(map|axes|axis|chart|graph|plot)([^a-z]|$)",(p["panel_brief"]+" "+p["effect"]).lower())); sys.exit(0 if d["panels"] and all(p["purpose"] in pack for p in d["panels"])
    and all(l in pack or l in open("plans/context/units/unit-08/TRANSCRIPT_LOCKED.md").read() for p in d["panels"] for l in p["axis_labels"]) and all(not trig(p) or (len(p["axis_labels"])>0 and (i==0 or
    p["axis_labels"]==d["panels"][i-1]["axis_labels"])) for i,p in enumerate(d["panels"])) else 1)'''
- kind: balloons_verbatim
  path: plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json
  check: test $(git hash-object plans/context/units/unit-08/TRANSCRIPT_LOCKED.md) = f120a07aba8fe00715412cc6377198afaec66cff && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json
    --transcript plans/context/units/unit-08/TRANSCRIPT_LOCKED.md
- kind: brief_files
  path: plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json")); ok=bool(d["panels"]) and all((lambda t,p: p["panel_id"] in t.split() and p["prompt_file"]
    in t.split() and p["panel_brief"] in t and all(l in t for l in p["axis_labels"]))(open(p["brief_file"]).read(),p) and (lambda t,p: p["panel_id"] in t.split() and p["panel_brief"] in t and p["effect"]
    in t and "No text, no letters, no numbers, no speech balloons, no captions in the image." in t and "No axis labels in the image; any axes are drawn unlabelled." in t)(open(p["prompt_file"]).read(),p)
    for p in d["panels"]); sys.exit(0 if ok else 1)'''
- kind: hq_note
  path: plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51.files/submit.md --instance PDF-SEG-DRAFT-U8S3-noema-REG51 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: PDF-SEG-DRAFT-U8S3-noema-REG51
type_version: 21
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG51 (graduated PDF-SEG-DRAFT re-tested at current type version v21; run_kind test, no star, accept_output false; a FAIL reopens the type). Input: unit-08 S3 panels P7,P8,P9,P10
  beats B080,B080.1,B082.1,B082.2 from DONE PDF-SEG-CONTEXT-U8S3-ravi-REG46 context pack (same pack both copies) and its DONE segments producer PDF-SEGMENT-U8-ravi-REG13. Why this fill: REG50 covered unit-08
  S2; S3 context producer REG46 is DONE both sides with no prior draft pair at v20/v21. Aspect: some neighborhoods on the surface can already be read, the same small step repeats in different places pointing
  toward gender and toward plurality, exactly as locked B080/B080.1/B082.1/B082.2; no S4 reveal material (B082.4-B082.8) pulled forward, no S2 surface material repeated as new. Same input both copies; Ravi-only
  lanes Context=A TestB=B run the two copies, cross-review by non-maker lane.'
source:
- path: plans/job_instances/PDF-SEG-CONTEXT-U8S3-ravi-REG46/context_pack.md
  sha: 22d49ae6d11f3a2893649289eb698e6b38bb398d
- path: plans/job_instances/PDF-SEGMENT-U8-ravi-REG13/segments.json
  sha: d8e9b4bc95246b1ab7dfd4037fb8535edf23dec6
- path: plans/context/units/unit-08/TRANSCRIPT_LOCKED.md
  sha: f120a07aba8fe00715412cc6377198afaec66cff
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-08
  segment: S2
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51.md
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P7.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P7.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P8.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P8.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P9.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P9.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P10.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P10.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P7.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P7.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P8.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P8.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P9.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P9.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P10.txt
- plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs/P10.prompt.txt
depends_on_instances:
- PDF-SEG-CONTEXT-U8S3-ravi-REG46
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-1752
claimed_at: '2026-12-19T22:58:21+00:00'
maker_run: TestB-1752
held_since: ''
held_minutes: 0
done_at: '2026-12-19T23:01:30+00:00'
own_minutes: 3.1
attempts: 0
side: noema
run_kind: test
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
priority: 12
lead_inbox: inbox_noema
draft_file: plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json
panel_ids:
- P7
- P8
- P9
- P10
beat_ids:
- B080
- B080.1
- B082.1
- B082.2
transcript: plans/context/units/unit-08/TRANSCRIPT_LOCKED.md
transcript_sha: f120a07aba8fe00715412cc6377198afaec66cff
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U8S3-ravi-REG46/context_pack.md
segments_file: plans/job_instances/PDF-SEGMENT-U8-ravi-REG13/segments.json
unit: unit-08
segment: S3
brief_dir: plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/briefs
max_balloons: 2
max_panels: 4
input_space: unit-08 S3 segment (PDF-SEG-CONTEXT-U8S3-ravi-REG46 pack); first unit-08 S3 draft pair at v21
skill_path: plans/job_types/_skills/PDF-SEG-DRAFT.skill.md
step_stamps_missing: true
standards_file: plans/context/STANDARDS.draft.json
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
panel_list: plans/job_instances/PDF-SEGMENT-U8-ravi-REG13/segments.json
segments_sha: d8e9b4bc95246b1ab7dfd4037fb8535edf23dec6
input_sha: 51b014254dcb8e68af2fccd4b64124df16ed7875
skill_sha: ebec009fc4c8e327b0a89a83cf8d1375aaaa4c6a2c2b6f26f26bbead920c33f2
critique:
- pass: 1
  by: ravi-mint1749
  at: '2026-12-19T22:51:44+00:00'
  verdict: clean
  note: 'pass1 checked twice: (1) inputs DONE PDF-SEG-CONTEXT-U8S3 REG46 both sides + PDF-SEGMENT-U8-ravi-REG13, panels P7-P10 beats B080/B080.1/B082.1/B082.2 exact segments.json S3, same pinned input both
    copies, held_on empty priority12, no prior U8S3 draft pair at v20/v21; (2) aspect neighborhoods readable/same step gender+plurality matches REG46 pack purpose, no S4 reveal pulled forward. Clean.'
- pass: 2
  by: ravi-pass2-1749
  at: '2026-12-19T22:53:03+00:00'
  verdict: clean
  note: 'pass2 checked twice by ravi-pass2-1749 distinct from minter ravi-mint1749: pins git-blob verified context/segments/transcript/standards, panels/beats exact S3, same input both copies, held_on empty
    priority12, target briefs P7-P10, aspect matches pack purpose, no S2/REG50 residue in fills. Clean.'
minted_by: ravi
history:
- 2026-12-19T22:50:00+00:00 PLANNED->PENDING minted
- 2026-12-19T22:55:22+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-19T22:58:21+00:00 CLAIMABLE->CLAIMED by TestB-1752
- 2026-12-19T23:01:30+00:00 CLAIMED->RUNNING
- 2026-12-19T23:01:30+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json
- 2026-12-19T23:05:10+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
- 2026-12-19T23:15:50+00:00 IN_REVIEW->DONE
- 2026-12-20T03:10:29+00:00 DONE->DONE side-review re-stamp yes by ravi-sprint2152-review over gate-invalid evidence
flaw_checks:
- name: segments-sha-matches-panel-list
  check: segments_sha equals the git blob sha of the panel_list file and panel_list is present whenever segments_sha is
kill_at: '2026-12-19T23:18:21+00:00'
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
run_by_other_side: ravi-TestB Ravi-only second copy (Hadi 2026-12-19 16:42), claimable 2m
paired_makers:
- TestB
- Production
seal_output: plans/job_instances/PDF-SEG-DRAFT-U8S3-noema-REG51/draft.json
side_review:
  by: ravi-sprint2152-review
  verdict: 'yes'
  evidence: 'independent re-stamp over gate-invalid side evidence, DONE cross-review preserved; sampled 5: (1) P7/B080 balloon neighborhoods verbatim in transcript f120a07a (2) P8/B080.1 man-to-woman+brother-to-sister+king-to-queen
    verbatim f120a07a (3) P9/B082.1 same-step gender verbatim (4) P10/B082.2 boat-to-boats plurality verbatim (5) purpose verbatim in REG46 pack 22d49ae6, axis_labels [] all panels, segments d8e9b4bc standards
    02ed877b pins match; wrong-count 0/5; engine run-checks 5/5 GREEN'
  at: '2026-12-20T03:10:29+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-19T23:05:10+00:00'
- by: TestB-agent
  verdict: 'yes'
  evidence: 'sampled claims: (1) P7 B080 balloon neighborhoods verbatim (2) P8 B080.1 balloon man to woman verbatim (3) P9 B082.1 balloon same step verbatim (4) P10 B082.2 balloon plurality verbatim (5)
    axis_labels [] all panels, wrong-count 0/5, cite transcript blob sha checked, checks 5/5'
  at: '2026-12-19T23:05:10+00:00'
  superseded_at: '2026-12-20T03:10:29+00:00'
  superseded_reason: evidence failed sample-5 gate, unlandable (n-3181)
- by: ravi-sprint2152-review
  verdict: 'yes'
  at: '2026-12-20T03:10:29+00:00'
reviewed_at: '2026-12-19T23:15:50+00:00'
review_wait_minutes: 14.3
review:
  by: ravi-sprint1812x
  verdict: 'yes'
  evidence: 'cross-review non-maker: run-checks 5/5 GREEN (panel_beat_map,balloons_effects_briefs,balloons_verbatim,brief_files,hq_note); sampled 5: P7/B080 balloon verbatim, P8/B080.1 balloons verbatim,
    P9/B082.1 verbatim, P10/B082.2 verbatim, axis_labels []+no readout named in pack+prompt no-text/no-axis lines; wrong 0/5; segment purpose verbatim in REG46 pack and in panel_brief; pinned blobs verified
    context 22d49ae6 segments d8e9b4bc transcript f120a07a standards 02ed877b; finding not maker fault: scope.segment S2 vs segment/pack S3 (A-1501/A-1504); session UNCLEAR/BLOCKED/SKIP 0, partner history
    read not copied (purpose form differs from ravi copy)'
  at: '2026-12-19T23:15:50+00:00'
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
Trailers: `Job-Type: PDF-SEG-DRAFT@v21` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
