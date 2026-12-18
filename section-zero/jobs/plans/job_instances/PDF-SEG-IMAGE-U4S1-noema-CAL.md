---
type_id: PDF-SEG-IMAGE
title: Place panels and letter balloons
group: pdf
subgroup: production
version: 12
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
ready_when: depends_on PDF-PANEL-IMAGE instances DONE at shas for every panel in segment and PDF-SEG-DRAFT instance DONE at sha (draft_file balloons + axis_labels); panel_ids/image_files/provenance_files
  fills copied at mint in draft panels[] order from those instances, never free
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: held_on input missing, frozen span, maker would review own work
inputs:
- PDF-PANEL-IMAGE instances DONE at shas (image_file + provenance_file per panel)
- PDF-SEG-DRAFT draft_file DONE at sha (balloons {panel_id,text} + per-panel axis_labels)
- locked transcript at transcript_sha
- panels_per_page + image_min_px + image_min_std standards
output: 'segment pages file carrying segment, panel_ids and panel_count bound to draft panels[] order for the consumer sum, panel_images[] labelling each panel_id with its image_file/provenance_file/prompt_sha/image_sha
  in panel_ids order, image_sha bound to the placed image bytes and to the provenance record image_sha line so a swapped image cannot seal under correct provenance, every panel placed exactly once in order
  with its produced image re-read (dims/content/still-ext) and provenance re-checked against the draft prompt_file for that panel, page count from panels_per_page, lettering exactly the draft balloons with
  **bold** markup added (verbatim in pinned transcript), axis_labels lettered exactly as the draft per-panel axis_labels (never invented at lettering; empty list letters none), silent panels are draft panels
  with no balloons; overlay arrangement and aesthetic cohesion are owned here (D39, Noema queueR297): balloons, labels and readouts are registered overlay assets bound by panel_id and text in the pages
  file and named with sha in the submit note, placed in the approved arrangement over the plate, never baked into it and never carrying old background (halo); judged on three axes scored separately, never
  averaged: composition (plate, PDF-PANEL-IMAGE), arrangement/overlay (here, vs approved composite), aesthetic cohesion (here, vs single-image generation)'
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: 'sample 5 panels from the pages file (not the report), check lettering/silent marking per panel; pass only if <=1/5 wrong, with evidence; plus three-axis verdicts scored separately, never
  averaged (D39): composition kept, arrangement/overlay vs the approved composite, aesthetic cohesion vs single-image generation; arrangement or cohesion fail is a reject naming panel and axis; on a calibration
  round over approved-unit context the expected verdict is PASS on all axes, a FAIL is a type fault or a finding for Hadi, never an averaged score'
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
- pages_file
- segment
- panel_ids
- image_files
- provenance_files
- draft_file
- transcript
- transcript_sha
- panels_per_page
- image_min_w
- image_min_h
- image_min_std
- lead_inbox
info_flow: transcript->PDF
compartment: segment
ab_role: none
ab_existing: refuse
deliverables:
- kind: panels_placed
  path: plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL/pages.json
  check: 'jq -e --argjson ids ''["P1", "P2", "P3", "P4"]'' ''(($ids|length)>0 and (($ids|unique|length)==($ids|length)) and [.pages[].panel_ids[]]==$ids)'' plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL/pages.json
    && jq -e --argjson ids ''["P1", "P2", "P3", "P4"]'' ''([.panels[].panel_id]==$ids)'' plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json && python3 -c ''import subprocess,sys; ids=["P1", "P2",
    "P3", "P4"]; imgs=["plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.png", "plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.png", "plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.png",
    "plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.png"]; provs=["plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.provenance.txt",
    "plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.provenance.txt"]; cmds=[lambda f:["python3","plans/core/jobs/asset_checks.py","dims",f,"--min-w","1920","--min-h","1080"],lambda
    f:["python3","plans/core/jobs/asset_checks.py","content",f,"--min-std","12"],lambda f:["python3","plans/core/jobs/asset_checks.py","still-ext",f]]; ok=len(ids)>0 and len(ids)==len(imgs)==len(provs)
    and all(subprocess.run(c(f)).returncode==0 for f in imgs for c in cmds) and all(subprocess.run(["python3","plans/core/jobs/asset_checks.py","provenance",f,"--require","prompt,model,seed_or_id,plan_row,cite"]).returncode==0
    for f in provs); import hashlib,json; pg=json.load(open("plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL/pages.json")); dr=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json"));
    pi=pg.get("panel_images",[]); ok=ok and len(set(imgs))==len(imgs) and len(set(provs))==len(provs) and [x.get("panel_id") for x in pi]==ids and [x.get("image_file") for x in pi]==imgs and [x.get("provenance_file")
    for x in pi]==provs and all(x.get("prompt_sha")==hashlib.sha256(open(dp["prompt_file"],"rb").read()).hexdigest() and ("prompt_sha: "+x["prompt_sha"]) in open(x["provenance_file"]).read() and x.get("image_sha")==hashlib.sha256(open(x["image_file"],"rb").read()).hexdigest()
    and ("image_sha: "+x["image_sha"]) in open(x["provenance_file"]).read() for x,dp in zip(pi,dr["panels"])); sys.exit(0 if ok else 1)'''
- kind: page_count
  path: plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL/pages.json
  check: jq -e --argjson ppp 4 --argjson ids '["P1", "P2", "P3", "P4"]' --arg seg S1 '(.segment==$seg) and (.panel_ids==$ids) and (.panel_count==($ids|length)) and (.pages|length)==((($ids|length)+$ppp-1)/$ppp|floor)
    and ([.pages[]|select((.panel_ids|length)==0 or (.panel_ids|length)>$ppp)]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL/pages.json
- kind: lettering
  path: plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL/pages.json
  check: jq -e --argjson ids '["P1", "P2", "P3", "P4"]' '([.pages[].balloons[]?.panel_id]) as $b | (.silent_panel_ids//[]) as $s | ((($b|unique)+$s)|sort)==($ids|sort) and (($s|unique|length)==($s|length))
    and ([.pages[]|.panel_ids as $p|.balloons[]?|select(.panel_id as $x|($p|index($x))==null)]|length)==0 and ([$ids[]|. as $id|select(([$b[]|select(.==$id)]|length)>2)]|length)==0 and ([.pages[].balloons[]?|select((.panel_id|type)!="string"
    or (.lettering|type)!="string" or ((.lettering|test("\\*\\*[^*[:space:]][^*]*\\*\\*"))|not))]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL/pages.json && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
    '([$draft[0].panels[]|.panel_id as $p|.balloons[]|[$p,.text]]|sort)==([.pages[].balloons[]?|[.panel_id,(.lettering|gsub("\\*\\*";""))]]|sort)' plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL/pages.json
    && test $(git hash-object plans/context/units/unit-04/TRANSCRIPT_LOCKED.md) = d69ac59501487d46cd37bf0628a1c75f516fa998 && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
    --transcript plans/context/units/unit-04/TRANSCRIPT_LOCKED.md && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json '([.pages[].axis_labels[]?|{panel_id,labels}]|sort_by(.panel_id))==([$draft[0].panels[]|{panel_id,labels:(.axis_labels//[])}]|sort_by(.panel_id))'
    plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL/pages.json
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-SEG-IMAGE-U4S1-noema-CAL-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-SEG-IMAGE-U4S1-noema-CAL-submit.md --instance PDF-SEG-IMAGE-U4S1-noema-CAL --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: PDF-SEG-IMAGE-U4S1-noema-CAL
type_version: 12
lifecycle: INVALIDATED
held_on: PDF-SEG-DRAFT-U4S1-noema-CAL,PDF-PANEL-IMAGE-U4S1P1-noema-CAL,PDF-PANEL-IMAGE-U4S1P2-noema-CAL,PDF-PANEL-IMAGE-U4S1P3-noema-CAL,PDF-PANEL-IMAGE-U4S1P4-noema-CAL,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json,plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.provenance.txt
objective: 'PDF-SEG-IMAGE unit-04 S1: place panels P1-P4 and letter balloons from PDF-SEG-DRAFT-U4S1-noema-CAL + PDF-PANEL-IMAGE-U4S1P1-noema-CAL, PDF-PANEL-IMAGE-U4S1P2-noema-CAL, PDF-PANEL-IMAGE-U4S1P3-noema-CAL,
  PDF-PANEL-IMAGE-U4S1P4-noema-CAL; page compared to approved U4 page 2; CALIBRATION (deviation C173, Hadi 2026-12-16 12:53 + 13:54; no star, no production): expected output is the same kind as approved
  Unit 4 page 2 (unit-04-APPROVED-v7.pdf sha256 f9f8d28dd1d7, panels P1-P4): fully raster comic panels, hand-lettered speech balloons drawn on the art (no typed captions under panels), warm illustrated
  workshop set continuous with Units 1-4, per-panel footer ''Pn · Bnnn · spoken … · frame …''. Scored against that page by a non-maker.'
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
- path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.png
- path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.png
- path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.png
- path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.png
- path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.provenance.txt
- path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.provenance.txt
- path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.provenance.txt
- path: plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.provenance.txt
- path: plans/context/units/unit-04/TRANSCRIPT_LOCKED.md
  sha: d69ac59501487d46cd37bf0628a1c75f516fa998
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
- path: plans/context/units/unit-04-APPROVED-v7.pdf
  sha: 706cbec7149886cda5eea1fecb4657dc37e8ca79
- path: plans/context/units/unit-04/desc_v7.json
  sha: 75b3bcaea632df45f8ab7e5d751d062bc989ebe4
scope:
  video: section-zero
  unit: unit-04
  segment: S1
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL.md
- plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL/pages.json
- plans/hq/inbox_noema/PDF-SEG-IMAGE-U4S1-noema-CAL-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL/pages.json
depends_on_instances:
- PDF-SEG-DRAFT-U4S1-noema-CAL
- PDF-PANEL-IMAGE-U4S1P1-noema-CAL
- PDF-PANEL-IMAGE-U4S1P2-noema-CAL
- PDF-PANEL-IMAGE-U4S1P3-noema-CAL
- PDF-PANEL-IMAGE-U4S1P4-noema-CAL
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
maker_run: ''
held_since: '2026-12-17T21:09:53+00:00'
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
side: noema
priority: 30
run_kind: test
writer: Noema
lead_inbox: inbox_noema
calibration: C173
pages_file: plans/job_instances/PDF-SEG-IMAGE-U4S1-noema-CAL/pages.json
segment: S1
panel_ids: '["P1", "P2", "P3", "P4"]'
image_files: '["plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.png", "plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.png", "plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.png",
  "plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.png"]'
provenance_files: '["plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.provenance.txt",
  "plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.provenance.txt"]'
draft_file: plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json
transcript: plans/context/units/unit-04/TRANSCRIPT_LOCKED.md
transcript_sha: d69ac59501487d46cd37bf0628a1c75f516fa998
panels_per_page: 4
image_min_w: 1920
image_min_h: 1080
image_min_std: 12
input_sha: e14066bcfc0cd6fb83b4d1dbbf6ed62e819adcca
history:
- 2026-12-17T04:24:55+00:00 PLANNED->PENDING minted
- 2026-12-17T13:09:18+00:00 PENDING->HELD waiting PDF-SEG-DRAFT-U4S1-noema-CAL,PDF-PANEL-IMAGE-U4S1P1-noema-CAL,PDF-PANEL-IMAGE-U4S1P2-noema-CAL,PDF-PANEL-IMAGE-U4S1P3-noema-CAL,PDF-PANEL-IMAGE-U4S1P4-noema-CAL,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json,plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.provenance.txt
- '2026-12-17T13:53:35+00:00 HELD->ESCALATED producer held twice: PDF-PANEL-IMAGE-U4S1P1-noema-CAL,PDF-PANEL-IMAGE-U4S1P2-noema-CAL,PDF-PANEL-IMAGE-U4S1P3-noema-CAL,PDF-PANEL-IMAGE-U4S1P4-noema-CAL'
- 2026-12-17T21:09:53+00:00 ESCALATED->HELD PDF-SEG-DRAFT-U4S1-noema-CAL,PDF-PANEL-IMAGE-U4S1P1-noema-CAL,PDF-PANEL-IMAGE-U4S1P2-noema-CAL,PDF-PANEL-IMAGE-U4S1P3-noema-CAL,PDF-PANEL-IMAGE-U4S1P4-noema-CAL,plans/job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json,plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.png,plans/job_instances/PDF-PANEL-IMAGE-U4S1P1-noema-CAL/P1.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U4S1P2-noema-CAL/P2.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U4S1P3-noema-CAL/P3.provenance.txt,plans/job_instances/PDF-PANEL-IMAGE-U4S1P4-noema-CAL/P4.provenance.txt
- 2026-12-18T03:22:06+00:00 HELD->INVALIDATED upstream PDF-PANEL-IMAGE-U4S1P1-noema-CAL invalidated
held_count: 2
chain_strikes: 0
critique:
- pass: 1
  by: Production
  at: '2026-12-17T23:42:57+00:00'
  verdict: flagged
  note: 'audit HELD p0 C46: 9/13 sources unpinned (draft.json, P1-P4.png, P1-P4.provenance.txt no sha); deps PANEL-IMAGE U4S1P1-P4-noema-CAL all PENDING stale v9 superseded by CAL2 (A-492 class), panel
    files absent; ravi pair DONE v11 on different per-side inputs; standards pin 903f9070 vs actual 51d0bd76; type v12 current, calibration objective distinct vs approved U4 p2 but cannot run until CAL2
    panel chain DONE and sources pinned'
  side: ravi
- pass: 2
  by: ravi-sprint2106
  at: '2026-12-18T02:19:59+00:00'
  verdict: flagged
  note: 'pass2 audit2106: C46 sources unpinned (draft.json + P1-P4 png/provenance path-only, no sha) so input identity not locked; HELD on CAL producers; fix = repin every source {path,sha} both copies
    or remint, never clean-pass'
  side: ravi
- pass: 3
  by: Context
  at: '2026-12-18T02:42:32+00:00'
  verdict: flagged
  note: 'pass3: audit HELD p2 C9 pinned v12 < current v13, C46 draft/panel sources unpinned (no sha); partner ravi-CAL DONE at v11, noema copy HELD on own draft+panel deps; held_on exact, objective/priority
    ok; remint/repin pair at v13 same pinned inputs before CLAIMABLE'
  side: ravi
- pass: 4
  by: TestB
  at: '2026-12-18T02:47:08+00:00'
  verdict: flagged
  note: 'TestB 2145 pass4: audit p3 C9 pinned v12<current v13, C46 draft.json/P1-P4.png/provenance sources unpinned (no sha); partner PDF-SEG-IMAGE-U4S1-ravi-CAL DONE v11 so pair is not same-version/same-input;
    panel inputs P1-P4 noema-CAL PENDING v9 with no output dirs, draft DONE, HELD held_on exact. Remint/re-pin at v13 same-input or retire stale CAL round; worker makes no engine fix.'
  side: ravi
---

# PDF-SEG-IMAGE — Place panels and letter balloons

## 1. Start
Place panels and letter balloons. Ready when: PDF-PANEL-IMAGE instances DONE for every draft panel and PDF-SEG-DRAFT DONE (draft_file). Mint fills panel_ids/image_files/provenance_files in draft panels[] order from those instances; image_min_w/h/std fills from injected V8/V10, STOP if missing. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.

## 3. Steps (stamp each step's start time in the job file)
1. Verify claim (1 min): picker already claimed this instance for you; confirm claimed_by names you, never claim or commit a claim yourself.
2. Place panels in panel_ids order (panel_ids unique, mint STOP on duplicates), panels_per_page from injected V7 standard STOP if missing; pages file carries segment, panel_ids, panel_count for the PDF-ASSEMBLE sum and panel_images[] in panel_ids order, each entry {panel_id, image_file, provenance_file, prompt_sha, image_sha} copied from the mint fills (image_files/provenance_files are identity fills, frozen after claim) with prompt_sha the sha256 of that panel's draft prompt_file and image_sha the sha256 of the placed image_file bytes, both also present as prompt_sha:/image_sha: lines in its provenance record (PDF-PANEL-IMAGE v8 producer record; a swapped p1/p2 image under correct provenance refuses, r9-1); duplicate image/provenance files refuse; lettering is exactly the draft_file balloons + axis_labels for each panel with **bold** keyword markup added and no words changed, on the page its panel sits on, at most two balloons per panel (V5); axis labels lettered from the draft per-panel axis_labels exactly, recorded in pages axis_labels[] {panel_id,labels} for every panel (empty list when the draft list is empty or the axis_labels key is absent — a pre-axis_labels draft means no labels, never null; watchdog0453, Forward-0451 BLOCKED on exactly this), never invented or dropped at lettering (r13-1 broken consumer edge); a panel with no draft balloons is listed in silent_panel_ids, never both, no balloon for an unknown panel, balloons never cover picture (reviewer-judged, stated honestly). (~4 min) Overlay ownership (D39): place every balloon, label and readout as a registered overlay asset over the plate in the approved arrangement; never bake lettering into the plate, never carry old background around an overlay (halo), never cover the picture subject; submit note names each overlay asset panel_id and text sha. Judge arrangement and aesthetic cohesion before sealing; a panel failing either axis is fixed by re-placing the overlay, never by regenerating the plate (plate-only is PDF-PANEL-IMAGE).
3. Seal (1 min): Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min).

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted scrambled order, duplicate panel_ids fill, over-full/empty page, one balloon for five panels, unknown-panel balloon, balloon on a page its panel is not on, silent-and-lettered panel, three balloons on one panel, lettering without bold keyword or bold whitespace-only ** **, all-silent page omitting balloons key passes cleanly (not jq exit 5), balloon without panel_id and empty note refuse; orphan p99 panel not in draft, image below image_min_px, flat image, missing provenance key, p1 image+provenance duplicated for p1,p2, swapped image_files/provenance_files vs panel_images labels, prompt_sha not matching the panel's draft prompt_file or absent from its provenance record, image_sha missing, not matching the placed image bytes, or absent from its provenance record (swapped images under correct provenance, r9-1), pages file with no panel_images image reference (r8-1), invented lettering not in draft balloons, draft balloon dropped, axis label invented/dropped/reassigned vs draft axis_labels, draft panel without axis_labels key with pages labels [] passes (null normalized, v11), pages labels null refuses, transcript bytes != transcript_sha, pages segment/panel_count mismatch all refuse (r7 edges).
- Calibration/overlay plants: averaged three-axis score, missing axis verdict, overlay baked into plate, overlay carrying old background (halo), overlay covering picture subject, unregistered overlay (no panel_id/text sha in submit note) each refuse at review; approved-unit CAL context passes all three axes or the FAIL is recorded as type fault/finding for Hadi (D31/D39).

## 5. Report + git stamp
Subject: `<instance_id> segment image (panels placed, balloons lettered, overlay arrangement+cohesion judged)`
Trailers: `Job-Type: PDF-SEG-IMAGE@v12` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
