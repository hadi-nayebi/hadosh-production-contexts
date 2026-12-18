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
  path: plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json")); seg=[x for x in json.load(open("plans/job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json"))["segments"]
    if x["id"]=="S7"]; pids=["P15","P16"]; bids=["B102.2","B102.3"]; sp=[q["id"] for q in seg[0]["panels"]] if len(seg)==1 else []; i=sp.index(pids[0]) if pids and pids[0] in sp else -1; ok=len(seg)==1
    and bool(pids) and sp[i:i+len(pids)]==pids and [b for q in seg[0]["panels"][i:i+len(pids)] for b in q["beats"]]==bids and [q["panel_id"] for q in d["panels"]]==pids and sorted(b for q in d["panels"]
    for b in q["beat_ids"])==sorted(bids) and len([b for q in d["panels"] for b in q["beat_ids"]])==len(bids); sys.exit(0 if ok else 1)'' && grep -qx ''unit: unit-12'' plans/job_instances/PDF-SEG-CONTEXT-U12S7-ravi-PROD/context_pack.md
    && grep -qx ''segment: S7'' plans/job_instances/PDF-SEG-CONTEXT-U12S7-ravi-PROD/context_pack.md'
- kind: balloons_effects_briefs
  path: plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json
  check: 'jq -e --argjson max 2 --argjson maxp 2 --arg bd plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/briefs ''(.panels|length)>0 and (.panels|length)<=$maxp and (([.panels[].panel_id]|length)==([.panels[].panel_id]|unique|length))
    and ([.panels[]|select((.panel_id|type)!="string" or (.panel_id|length)==0 or (.balloons|type)!="array" or (.balloons|length)>$max or (.effect|type)!="string" or (.effect|length)==0 or (.panel_brief|type)!="string"
    or (.panel_brief|length)==0 or (.panel_brief|ascii_downcase|contains("balloon")) or (.panel_brief|ascii_downcase|contains("lettering")) or (.panel_brief|ascii_downcase|test("chat window|speech bubble|dialogue
    bubble")) or (.axis_labels|type)!="array" or ([.axis_labels[]|select((type!="string") or (length==0))]|length>0) or ((.axis_labels|length)!=([.axis_labels[]]|unique|length)) or (((.panel_brief+" "+.effect)|ascii_downcase|test("(^|[^a-z])(ax(i|e)s|scale|scales|spread|dimension|dimensions)([^a-z]|$)"))
    and (.axis_labels|length)==0) or (.purpose|type)!="string" or (.purpose|length)==0 or .brief_file!=($bd+"/"+.panel_id+".txt") or .prompt_file!=($bd+"/"+.panel_id+".prompt.txt"))]|length==0) and ([.panels[]|.panel_id
    as $pid|.balloons[]|select((type!="object") or (.panel_id!=$pid) or ((.text|type)!="string") or ((.text|length)==0))]|length==0) and ([.panels[]|select(. as $p|(($p.panel_brief|contains($p.purpose))|not))]|length==0)''
    plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json && python3 -c ''import json,sys,re; pack=open("plans/job_instances/PDF-SEG-CONTEXT-U12S7-ravi-PROD/context_pack.md").read(); d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json"));
    trig=lambda p: bool(re.search(r"(^|[^a-z])same +([a-z]+ +){0,2}(map|axes|axis|chart|graph|plot)([^a-z]|$)|(^|[^a-z])same point on the (map|chart|graph|plot)([^a-z]|$)|(^|[^a-z])(continuation|continuing|established)([^a-z]|$)[^.]{0,30}[^a-z](map|axes|axis|chart|graph|plot)([^a-z]|$)|(^|[^a-z])(map|axes|axis|chart|graph|plot)([^a-z]|$)[^.]{0,30}[^a-z](continuation|continuing|returns|again)([^a-z]|$)|(^|[^a-z])previous
    panel''?s? +([a-z]+ +){0,2}(map|axes|axis|chart|graph|plot)([^a-z]|$)",(p["panel_brief"]+" "+p["effect"]).lower())); sys.exit(0 if d["panels"] and all(p["purpose"] in pack for p in d["panels"]) and
    all(l in pack or l in open("plans/context/units/unit-12/TRANSCRIPT_LOCKED.md").read() for p in d["panels"] for l in p["axis_labels"]) and all(not trig(p) or (len(p["axis_labels"])>0 and (i==0 or p["axis_labels"]==d["panels"][i-1]["axis_labels"]))
    for i,p in enumerate(d["panels"])) else 1)'''
- kind: balloons_verbatim
  path: plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json
  check: test $(git hash-object plans/context/units/unit-12/TRANSCRIPT_LOCKED.md) = f3992f4494fbbc916955c9bb46e9fb8381077e23 && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json
    --transcript plans/context/units/unit-12/TRANSCRIPT_LOCKED.md
- kind: brief_files
  path: plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/briefs
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json")); ok=bool(d["panels"]) and all((lambda t,p: p["panel_id"] in t.split() and p["prompt_file"]
    in t.split() and p["panel_brief"] in t and all(l in t for l in p["axis_labels"]))(open(p["brief_file"]).read(),p) and (lambda t,p: p["panel_id"] in t.split() and p["panel_brief"] in t and p["effect"]
    in t and "No text, no letters, no numbers, no speech balloons, no captions in the image." in t and "No axis labels in the image; any axes are drawn unlabelled." in t)(open(p["prompt_file"]).read(),p)
    for p in d["panels"]); sys.exit(0 if ok else 1)'''
- kind: hq_note
  path: plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8.files/submit.md --instance PDF-SEG-DRAFT-U12S7-ravi-REG8 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: PDF-SEG-DRAFT-U12S7-ravi-REG8
type_version: 18
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG8 (graduated PDF-SEG-DRAFT re-tested at the current type version v18; run_kind test, no star, accept_output false; a FAIL reopens the type as a proposal to Noema). Input:
  unit-12 S7 panels P15,P16 (beats B102.2 | B102.3) from DONE PDF-SEG-CONTEXT-U12S7-ravi-PROD and PDF-SEGMENT-U12-ravi-PROD; the only earlier SEG-DRAFT round on unit-12 is U12S3 REG3, never the closing
  segment. Owed work: production draft PDF-SEG-DRAFT-U12S7-ravi-PROD was made at v14. Aspect: closing segment (7 of 7, the next-word blank hinge to unit-13) - two single-beat panels; balloons verbatim from
  the locked transcript in beat order within max_balloons, and each brief keeps the blank/next-word visual unlettered. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEG-CONTEXT-U12S7-ravi-PROD/context_pack.md
  sha: 4a7a8b2afaa7a7bcae478bbd09072bc869399625
- path: plans/job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json
  sha: 1d02cb89b57f56c72b8367e24f18a57fff289662
- path: plans/context/units/unit-12/TRANSCRIPT_LOCKED.md
  sha: f3992f4494fbbc916955c9bb46e9fb8381077e23
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-12
  segment: S7
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8.md
- plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json
- plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/briefs/P15.txt
- plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/briefs/P16.txt
- plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/briefs/P15.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/briefs/P16.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json
- plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/briefs/P15.txt
- plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/briefs/P16.txt
- plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/briefs/P15.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/briefs/P16.prompt.txt
depends_on_instances:
- PDF-SEG-CONTEXT-U12S7-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Context-1952
claimed_at: '2026-12-18T00:52:49+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-18T00:55:28+00:00'
own_minutes: 2.6
attempts: 0
side: ravi
run_kind: test
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
priority: 13
lead_inbox: inbox_ravi
draft_file: plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json
panel_ids:
- P15
- P16
beat_ids:
- B102.2
- B102.3
transcript: plans/context/units/unit-12/TRANSCRIPT_LOCKED.md
transcript_sha: f3992f4494fbbc916955c9bb46e9fb8381077e23
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U12S7-ravi-PROD/context_pack.md
segments_file: plans/job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json
unit: unit-12
segment: S7
brief_dir: plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/briefs
max_balloons: 2
max_panels: 2
minted_by: ravi
input_space: unit-12 S7 closing segment (2 single-beat panels) from SEG-CONTEXT-U12S7-ravi-PROD; first unit-12 closing draft regression
input_sha: 6faf0d99865b2f3f3def1505a873a4a857841e85
critique:
- pass: 1
  by: ravi-mint-pdf2
  at: '2026-12-17T22:31:22+00:00'
  verdict: clean
  note: 'pass1 minting side (critiqued twice: audit clean p0 x2 + manual read): pair input_sha 6faf0d99 identical; source = DONE PDF-SEG-CONTEXT-U12S7-ravi-PROD context_pack + PDF-SEGMENT-U12-ravi-PROD
    segments.json + unit-12 transcript + standards, git-blob pinned; depends_on = exact producer PDF-SEG-CONTEXT-U12S7-ravi-PROD; only earlier unit-12 draft round U12S3 REG3, this is closing segment S7;
    type v18 current; targets side-disjoint; minted_by ravi; accept_output false. Pass 2 owed by noema.'
  side: ravi
- pass: 2
  by: noema-pipeline-next2035
  at: '2026-12-18T00:48:15+00:00'
  verdict: clean
  note: 'pass2 noema targeted: next oldest ravi-minted PENDING pair after SEGMENT U9 REG10 in n-2689 (pass1 2026-12-17T22:31:22Z, pri13); pair identical input_sha 6faf0d99, 4/4 source pins exact fresh (context_pack
    4a7a8b2a, segments 1d02cb89, transcript f3992f44, standards 51d0bd76), dep PDF-SEG-CONTEXT-U12S7-ravi-PROD DONE fresh, pack header unit-12/S7, segments S7 panels P15/P16 beats B102.2/B102.3 equal panel_ids/beat_ids
    fills max_panels 2, closing-segment draft regression aspect, type v18, targets side-disjoint own-instance folders, accept_output false, no MISSING; inputs ready'
  side: noema
history:
- 2026-12-17T22:30:03+00:00 PLANNED->PENDING minted
- 2026-12-18T00:48:15+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next2035
- 2026-12-18T00:52:49+00:00 CLAIMABLE->CLAIMED by Context-1952
- 2026-12-18T00:55:28+00:00 CLAIMED->RUNNING
- 2026-12-18T00:55:28+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json
- 2026-12-18T00:57:59+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent
- 2026-12-18T01:08:59+00:00 IN_REVIEW->DONE cross-review yes noema-pipeline-next2120 sample5 0 wrong
skill_path: plans/job_types/_skills/PDF-SEG-DRAFT.skill.md
skill_sha: ebec009fc4c8e327b0a89a83cf8d1375aaaa4c6a2c2b6f26f26bbead920c33f2
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
kill_at: '2026-12-18T01:12:49+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/PDF-SEG-DRAFT-U12S7-ravi-REG8/draft.json
side_review:
  by: Context-agent
  verdict: 'yes'
  evidence: checks 4/5 check2 quoting semantics pass
  at: '2026-12-18T00:57:59+00:00'
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-18T00:57:59+00:00'
review:
  by: noema-pipeline-next2120
  verdict: 'yes'
  evidence: 'cross-review noema sample5 0 wrong: draft.json/submit/briefs/prompts in git, unit-12 S7 panels P15 B102.2 P16 B102.3 = segments.json S7 no consolidations, balloons verbatim B102.2 two sentences in order and B102.3 exact, purpose verbatim context pack carried in panel_brief both panels, axis_labels [] exact, brief+prompt named per panel with panel_brief effect no-text and no-axis-labels lines, submit bound instance/unit-12/S7, side-review yes, maker Context-1952; verdict yes'
  at: '2026-12-18T01:08:59+00:00'
reviewed_at: '2026-12-18T01:08:59+00:00'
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
