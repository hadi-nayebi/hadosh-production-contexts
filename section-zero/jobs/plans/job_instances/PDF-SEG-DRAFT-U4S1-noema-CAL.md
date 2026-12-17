---
type_id: PDF-SEG-DRAFT
title: Segment draft layout+balloons+effects
group: pdf
subgroup: production
version: 18
status: draft-for-review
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
  path: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json")); seg=[x for x in json.load(open("plans/plan/calibration/C173/unit-04-approved-S1-segments.json"))["segments"]
    if x["id"]=="S1"]; pids=["P1","P2","P3","P4"]; bids=["B036","B036","B037","B037"]; sp=[q["id"] for q in seg[0]["panels"]] if len(seg)==1 else []; i=sp.index(pids[0]) if pids and pids[0] in sp else -1;
    ok=len(seg)==1 and bool(pids) and sp[i:i+len(pids)]==pids and [b for q in seg[0]["panels"][i:i+len(pids)] for b in q["beats"]]==bids and [q["panel_id"] for q in d["panels"]]==pids and sorted(b for q
    in d["panels"] for b in q["beat_ids"])==sorted(bids) and len([b for q in d["panels"] for b in q["beat_ids"]])==len(bids); sys.exit(0 if ok else 1)'' && grep -qx ''unit: unit-04'' plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md
    && grep -qx ''segment: S1'' plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md'
- kind: balloons_effects_briefs
  path: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
  check: 'jq -e --argjson max 2 --argjson maxp 4 --arg bd plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs ''(.panels|length)>0 and (.panels|length)<=$maxp and (([.panels[].panel_id]|length)==([.panels[].panel_id]|unique|length))
    and ([.panels[]|select((.panel_id|type)!="string" or (.panel_id|length)==0 or (.balloons|type)!="array" or (.balloons|length)>$max or (.effect|type)!="string" or (.effect|length)==0 or (.panel_brief|type)!="string"
    or (.panel_brief|length)==0 or (.panel_brief|ascii_downcase|contains("balloon")) or (.panel_brief|ascii_downcase|contains("lettering")) or (.panel_brief|ascii_downcase|test("chat window|speech bubble|dialogue
    bubble")) or (.axis_labels|type)!="array" or ([.axis_labels[]|select((type!="string") or (length==0))]|length>0) or ((.axis_labels|length)!=([.axis_labels[]]|unique|length)) or (((.panel_brief+" "+.effect)|ascii_downcase|test("(^|[^a-z])(ax(i|e)s|scale|scales|spread|dimension|dimensions)([^a-z]|$)"))
    and (.axis_labels|length)==0) or (.purpose|type)!="string" or (.purpose|length)==0 or .brief_file!=($bd+"/"+.panel_id+".txt") or .prompt_file!=($bd+"/"+.panel_id+".prompt.txt"))]|length==0) and ([.panels[]|.panel_id
    as $pid|.balloons[]|select((type!="object") or (.panel_id!=$pid) or ((.text|type)!="string") or ((.text|length)==0))]|length==0) and ([.panels[]|select(. as $p|(($p.panel_brief|contains($p.purpose))|not))]|length==0)''
    plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json && python3 -c ''import json,sys,re; pack=open("plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md").read(); d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json"));
    trig=lambda p: bool(re.search(r"(^|[^a-z])same +([a-z]+ +){0,2}(map|axes|axis|chart|graph|plot)([^a-z]|$)|(^|[^a-z])same point on the (map|chart|graph|plot)([^a-z]|$)|(^|[^a-z])(continuation|continuing|established)([^a-z]|$)[^.]{0,30}[^a-z](map|axes|axis|chart|graph|plot)([^a-z]|$)|(^|[^a-z])(map|axes|axis|chart|graph|plot)([^a-z]|$)[^.]{0,30}[^a-z](continuation|continuing|returns|again)([^a-z]|$)|(^|[^a-z])previous
    panel''?s? +([a-z]+ +){0,2}(map|axes|axis|chart|graph|plot)([^a-z]|$)",(p["panel_brief"]+" "+p["effect"]).lower())); sys.exit(0 if d["panels"] and all(p["purpose"] in pack for p in d["panels"]) and
    all(l in pack or l in open("plans/context/units/unit-04/TRANSCRIPT_LOCKED.md").read() for p in d["panels"] for l in p["axis_labels"]) and all(not trig(p) or (len(p["axis_labels"])>0 and (i==0 or p["axis_labels"]==d["panels"][i-1]["axis_labels"]))
    for i,p in enumerate(d["panels"])) else 1)'''
- kind: balloons_verbatim
  path: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
  check: test $(git hash-object plans/context/units/unit-04/TRANSCRIPT_LOCKED.md) = d69ac59501487d46cd37bf0628a1c75f516fa998 && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
    --transcript plans/context/units/unit-04/TRANSCRIPT_LOCKED.md
- kind: brief_files
  path: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs
  check: 'python3 -c ''import json,sys; d=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json")); ok=bool(d["panels"]) and all((lambda t,p: p["panel_id"] in t.split() and p["prompt_file"]
    in t.split() and p["panel_brief"] in t and all(l in t for l in p["axis_labels"]))(open(p["brief_file"]).read(),p) and (lambda t,p: p["panel_id"] in t.split() and p["panel_brief"] in t and p["effect"]
    in t and "No text, no letters, no numbers, no speech balloons, no captions in the image." in t and "No axis labels in the image; any axes are drawn unlabelled." in t)(open(p["prompt_file"]).read(),p)
    for p in d["panels"]); sys.exit(0 if ok else 1)'''
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-SEG-DRAFT-U4S1-noema-CAL-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-SEG-DRAFT-U4S1-noema-CAL-submit.md --instance PDF-SEG-DRAFT-U4S1-noema-CAL --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: PDF-SEG-DRAFT-U4S1-noema-CAL
type_version: 18
lifecycle: DONE
held_on: ''
objective: 'PDF-SEG-DRAFT draft unit-04 S1 panels P1,P2,P3,P4 (B036,B036,B037,B037) from PDF-SEG-CONTEXT-U4S1-noema-CAL; CALIBRATION (deviation C173, Hadi 2026-12-16 12:53 + 13:54; no star, no production):
  expected output is the same kind as approved Unit 4 page 2 (unit-04-APPROVED-v7.pdf sha256 f9f8d28dd1d7, panels P1-P4): fully raster comic panels, hand-lettered speech balloons drawn on the art (no typed
  captions under panels), warm illustrated workshop set continuous with Units 1-4, per-panel footer ''Pn · Bnnn · spoken … · frame …''. Scored against that page by a non-maker.'
source:
- path: plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md
  sha: 4032756408509beef9b83493dc82aada65249d4d
- path: plans/plan/calibration/C173/unit-04-approved-S1-segments.json
  sha: a4f216bcbb90da61da2a590e40bc0bc9297466ee
- path: plans/context/units/unit-04/TRANSCRIPT_LOCKED.md
  sha: d69ac59501487d46cd37bf0628a1c75f516fa998
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-04
  segment: S1
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL.md
- plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
- plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P1.txt
- plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P2.txt
- plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P3.txt
- plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P4.txt
- plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P1.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P2.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P3.prompt.txt
- plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs/P4.prompt.txt
- plans/hq/inbox_noema/PDF-SEG-DRAFT-U4S1-noema-CAL-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
depends_on_instances:
- PDF-SEG-CONTEXT-U4S1-noema-CAL
parent_instance: ''
redo_of: ''
deadline: ''
maker_run: ''
held_since: '2026-12-17T04:28:20+00:00'
held_minutes: 0
done_at: '2026-12-17T11:29:33+00:00'
own_minutes: 2.2
attempts: 1
side: noema
priority: 30
run_kind: test
writer: Noema
lead_inbox: inbox_noema
calibration: C173
draft_file: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
panel_ids:
- P1
- P2
- P3
- P4
beat_ids:
- B036
- B036
- B037
- B037
transcript: plans/context/units/unit-04/TRANSCRIPT_LOCKED.md
transcript_sha: d69ac59501487d46cd37bf0628a1c75f516fa998
context_pack: plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md
segments_file: plans/plan/calibration/C173/unit-04-approved-S1-segments.json
unit: unit-04
segment: S1
brief_dir: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/briefs
max_balloons: 2
max_panels: 4
input_sha: 2bfa22f04cee4cfb374c7922e49cf3e10b8ad8f7
history:
- 2026-12-17T04:24:55+00:00 PLANNED->PENDING minted
- 2026-12-17T04:28:20+00:00 PENDING->HELD waiting PDF-SEG-CONTEXT-U4S1-noema-CAL,plans/job_instances/PDF-SEG-CONTEXT-U4S1-noema-CAL/context_pack.md
- '2026-12-17T10:55:49+00:00 HELD->CLAIMABLE attempt 1: A-312 stale HELD release: dep PDF-SEG-CONTEXT-U4S1-noema-CAL DONE 08:33Z, reactivate repins STANDARDS.draft.json 903f9070->current and pins context_pack;
  critique pass5 verifies'
- 2026-12-17T11:27:18+00:00 CLAIMABLE->CLAIMED by Context-0626
- 2026-12-17T11:29:33+00:00 CLAIMED->RUNNING
- 2026-12-17T11:29:33+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
- 2026-12-17T11:32:09+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent
- 2026-12-17T11:34:24+00:00 IN_REVIEW->DONE
held_count: 1
critique:
- pass: 1
  by: MINTCRIT
  at: '2026-12-17T07:12:42+00:00'
  verdict: clean
  note: 'MINTCRIT pass 1 (C1-C11: inputs exist+pass incl V44 font/feedback file/one producer chain, same input both sides, distinct objective, exact held_on, priority, PDF focus, current type version):
    no findings'
  side: ravi
- pass: 2
  by: Production
  at: '2026-12-17T10:44:37+00:00'
  verdict: flagged
  note: 'pass2: audit HELD p1 clean exit0 BUT dep PDF-SEG-CONTEXT-U4S1-noema-CAL DONE 2026-12-17T08:33:21Z and context_pack.md exists header unit-04/S1, instance still HELD since 04:28:20Z on that exact
    dep (stale held_on, never released); standards source pin 903f9070 vs actual git hash 51d0bd76, context_pack source unpinned; segments a4f216bc + transcript d69ac595 pins match, v18 current, pair ravi
    DONE v16 same panels P1-P4 B036/B037 calibration no-star; audit clean missed stale-HELD+pin drift'
  side: ravi
- pass: 3
  by: Context
  at: '2026-12-17T10:48:21+00:00'
  verdict: flagged
  note: 'pass3: audit HELD p2 clean exit0 BUT dep PDF-SEG-CONTEXT-U4S1-noema-CAL DONE 2026-12-17T08:33:21Z and context_pack.md exists header unit-04/S1, instance still HELD since 04:28:20Z on that exact
    dep (stale held_on, pass2 flag unfixed); standards pin 903f9070 vs actual 51d0bd76, context_pack source unpinned (hash 40327564); segments a4f216bc + transcript d69ac595 pins match, v18 current, pair
    ravi DONE v16 same P1-P4 B036/B037 calibration no-star; audit clean missed stale-HELD+pin drift'
  side: ravi
- pass: 4
  by: TestB
  at: '2026-12-17T10:51:41+00:00'
  verdict: flagged
  note: 'pass4: audit HELD p3 clean exit0 BUT dep PDF-SEG-CONTEXT-U4S1-noema-CAL DONE and context_pack.md exists header unit-04/S1, instance still HELD since 2026-12-17T04:28:20Z on that exact dep (stale
    held_on, pass2+pass3 flags unfixed, A-313); standards pin 903f9070 vs actual 51d0bd76, context_pack source unpinned; segments a4f216bc + transcript d69ac595 pins match, v18 current, pair ravi DONE v16
    same P1-P4 B036/B037 calibration no-star; audit clean misses stale-HELD+pin drift'
  side: ravi
- pass: 5
  by: sprint0552
  at: '2026-12-17T10:56:31+00:00'
  verdict: fixed
  note: 'pass5: A-312/A-313 stale-HELD fixed and verified: dep PDF-SEG-CONTEXT-U4S1-noema-CAL DONE, context_pack header unit-04/S1 pinned 40327564, standards pin 51d0bd76 current, segments a4f216bc + transcript
    d69ac595 unchanged, v18 current, pair ravi DONE same P1-P4; audit-clean-missed-stale-HELD root: readiness critique gate held flagged passes with no release path named'
  side: ravi
  fixes:
  - reactivate ENG-reactivate-05561622 repinned STANDARDS 51d0bd76 + context_pack 40327564, held_on cleared, lifecycle CLAIMABLE
attempt_history:
- id: PDF-SEG-DRAFT-U4S1-noema-CAL
  by: ''
  at: '2026-12-17T10:55:49+00:00'
  verdict: killed/reactivated
  cause: 'A-312 stale HELD release: dep PDF-SEG-CONTEXT-U4S1-noema-CAL DONE 08:33Z, reactivate repins STANDARDS.draft.json 903f9070->current and pins context_pack; critique pass5 verifies'
changes:
- 'A-312 stale HELD release: dep PDF-SEG-CONTEXT-U4S1-noema-CAL DONE 08:33Z, reactivate repins STANDARDS.draft.json 903f9070->current and pins context_pack; critique pass5 verifies'
claimed_by: Context-0626
claimed_at: '2026-12-17T11:27:18+00:00'
kill_at: '2026-12-17T11:47:18+00:00'
chain_strikes: 0
skill_path: plans/job_types/_skills/PDF-SEG-DRAFT.skill.md
skill_sha: ebec009fc4c8e327b0a89a83cf8d1375aaaa4c6a2c2b6f26f26bbead920c33f2
style_sha: f0105a9228c2ead5d3ad8077128488ebadd8a2f48ae45bcf4d43af4e183481c9
run_by_other_side: ravi-Context after 31m claim deadline
paired_makers:
- Context
seal_output: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
side_review:
  by: Context-agent
  verdict: 'yes'
  evidence: checks 4/5 check2 quoting A-148 Context 0626
  at: '2026-12-17T11:32:09+00:00'
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-17T11:32:09+00:00'
reviewed_at: '2026-12-17T11:34:24+00:00'
review_wait_minutes: 4.8
review:
  by: ravi-TestB-agent
  verdict: 'yes'
  evidence: cross-review content passes check2 fault A-153
  at: '2026-12-17T11:34:24+00:00'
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
