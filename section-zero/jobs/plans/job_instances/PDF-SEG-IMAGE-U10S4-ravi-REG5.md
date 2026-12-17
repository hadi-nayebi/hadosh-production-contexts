---
type_id: PDF-SEG-IMAGE
title: Place panels and letter balloons
group: pdf
subgroup: production
version: 12
status: draft-for-review
graduated_version: 11
graduated_at: '2026-12-16T12:51:27+00:00'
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
  path: plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json
  check: 'jq -e --argjson ids ''["P16", "P17", "P18"]'' ''(($ids|length)>0 and (($ids|unique|length)==($ids|length)) and [.pages[].panel_ids[]]==$ids)'' plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json
    && jq -e --argjson ids ''["P16", "P17", "P18"]'' ''([.panels[].panel_id]==$ids)'' plans/job_instances/PDF-SEG-DRAFT-U10S4-ravi-PROD/draft.json && python3 -c ''import subprocess,sys; ids=["P16", "P17",
    "P18"]; imgs=["plans/job_instances/PDF-PANEL-IMAGE-U10S4P16-ravi-PROD/P16.png", "plans/job_instances/PDF-PANEL-IMAGE-U10S4P17-ravi-PROD/P17.png", "plans/job_instances/PDF-PANEL-IMAGE-U10S4P18-ravi-PROD/P18.png"];
    provs=["plans/job_instances/PDF-PANEL-IMAGE-U10S4P16-ravi-PROD/P16.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U10S4P17-ravi-PROD/P17.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U10S4P18-ravi-PROD/P18.provenance.txt"];
    cmds=[lambda f:["python3","plans/core/jobs/asset_checks.py","dims",f,"--min-w","1920","--min-h","1080"],lambda f:["python3","plans/core/jobs/asset_checks.py","content",f,"--min-std","12"],lambda f:["python3","plans/core/jobs/asset_checks.py","still-ext",f]];
    ok=len(ids)>0 and len(ids)==len(imgs)==len(provs) and all(subprocess.run(c(f)).returncode==0 for f in imgs for c in cmds) and all(subprocess.run(["python3","plans/core/jobs/asset_checks.py","provenance",f,"--require","prompt,model,seed_or_id,plan_row,cite"]).returncode==0
    for f in provs); import hashlib,json; pg=json.load(open("plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json")); dr=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U10S4-ravi-PROD/draft.json"));
    pi=pg.get("panel_images",[]); ok=ok and len(set(imgs))==len(imgs) and len(set(provs))==len(provs) and [x.get("panel_id") for x in pi]==ids and [x.get("image_file") for x in pi]==imgs and [x.get("provenance_file")
    for x in pi]==provs and all(x.get("prompt_sha")==hashlib.sha256(open(dp["prompt_file"],"rb").read()).hexdigest() and ("prompt_sha: "+x["prompt_sha"]) in open(x["provenance_file"]).read() and x.get("image_sha")==hashlib.sha256(open(x["image_file"],"rb").read()).hexdigest()
    and ("image_sha: "+x["image_sha"]) in open(x["provenance_file"]).read() for x,dp in zip(pi,dr["panels"])); sys.exit(0 if ok else 1)'''
- kind: page_count
  path: plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json
  check: jq -e --argjson ppp 4 --argjson ids '["P16", "P17", "P18"]' --arg seg S4 '(.segment==$seg) and (.panel_ids==$ids) and (.panel_count==($ids|length)) and (.pages|length)==((($ids|length)+$ppp-1)/$ppp|floor)
    and ([.pages[]|select((.panel_ids|length)==0 or (.panel_ids|length)>$ppp)]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json
- kind: lettering
  path: plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json
  check: jq -e --argjson ids '["P16", "P17", "P18"]' '([.pages[].balloons[]?.panel_id]) as $b | (.silent_panel_ids//[]) as $s | ((($b|unique)+$s)|sort)==($ids|sort) and (($s|unique|length)==($s|length))
    and ([.pages[]|.panel_ids as $p|.balloons[]?|select(.panel_id as $x|($p|index($x))==null)]|length)==0 and ([$ids[]|. as $id|select(([$b[]|select(.==$id)]|length)>2)]|length)==0 and ([.pages[].balloons[]?|select((.panel_id|type)!="string"
    or (.lettering|type)!="string" or ((.lettering|test("\\*\\*[^*[:space:]][^*]*\\*\\*"))|not))]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U10S4-ravi-PROD/draft.json
    '([$draft[0].panels[]|.panel_id as $p|.balloons[]|[$p,.text]]|sort)==([.pages[].balloons[]?|[.panel_id,(.lettering|gsub("\\*\\*";""))]]|sort)' plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json
    && test $(git hash-object plans/context/units/unit-10/TRANSCRIPT_LOCKED.md) = 42c28f334711b98ded90e4fd08584503609501c6 && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U10S4-ravi-PROD/draft.json
    --transcript plans/context/units/unit-10/TRANSCRIPT_LOCKED.md && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U10S4-ravi-PROD/draft.json '([.pages[].axis_labels[]?|{panel_id,labels}]|sort_by(.panel_id))==([$draft[0].panels[]|{panel_id,labels:(.axis_labels//[])}]|sort_by(.panel_id))'
    plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json
- kind: hq_note
  path: plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5.files/submit.md --instance PDF-SEG-IMAGE-U10S4-ravi-REG5 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: PDF-SEG-IMAGE-U10S4-ravi-REG5
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG5 (graduated PDF-SEG-IMAGE re-tested at the current type version v12; run_kind test, no star, accept_output false, test output not accepted into production; a FAIL reopens
  the type as a proposal to Noema). Input: unit-10 S4, 3 panels P16-P18 (beats B094.2 | B088 | B088.1) from DONE PDF-SEG-DRAFT-U10S4-ravi-PROD and the DONE production plates PDF-PANEL-IMAGE-U10S4P16/P17/P18-ravi-PROD;
  every earlier SEG-IMAGE regression ran on unit-07 (REG1-REG4), none on unit-10. Owed work: production pages PDF-SEG-IMAGE-U10S4-ravi-PROD were made at v11. Aspect: a 3-panel segment on a 4-per-page grid
  (one partly filled page) - lettering from the draft balloons in PatrickHand (V44), silent panels marked, page fill without stretching. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U10S4-ravi-PROD/draft.json
  sha: 04ebd00f20c94e4be5b6a3c7085e39748cc878a9
- path: plans/job_instances/PDF-PANEL-IMAGE-U10S4P16-ravi-PROD/P16.png
  sha: 06baf079c5e47c59daaa4dda6920f15f10961edb
- path: plans/job_instances/PDF-PANEL-IMAGE-U10S4P17-ravi-PROD/P17.png
  sha: 4d8d01f070863d0953797a74d8575a7434f05391
- path: plans/job_instances/PDF-PANEL-IMAGE-U10S4P18-ravi-PROD/P18.png
  sha: bc99d9a08d142df6a91f5eab7fe9c1c017206fd6
- path: plans/job_instances/PDF-PANEL-IMAGE-U10S4P16-ravi-PROD/P16.provenance.txt
  sha: bd7a0f82fdb4571034abe2704b5e040e13531306
- path: plans/job_instances/PDF-PANEL-IMAGE-U10S4P17-ravi-PROD/P17.provenance.txt
  sha: c3db3ea0ad2e8dd90686f50700277217fad614ea
- path: plans/job_instances/PDF-PANEL-IMAGE-U10S4P18-ravi-PROD/P18.provenance.txt
  sha: 986a88ed29e1637e07c555ed8fa80136faecf343
- path: plans/context/units/unit-10/TRANSCRIPT_LOCKED.md
  sha: 42c28f334711b98ded90e4fd08584503609501c6
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-10
  segment: S4
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5.md
- plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json
depends_on_instances:
- PDF-SEG-DRAFT-U10S4-ravi-PROD
- PDF-PANEL-IMAGE-U10S4P16-ravi-PROD
- PDF-PANEL-IMAGE-U10S4P17-ravi-PROD
- PDF-PANEL-IMAGE-U10S4P18-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Production-1738
claimed_at: '2026-12-17T22:38:39+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-17T22:41:06+00:00'
own_minutes: 2.5
attempts: 0
side: ravi
run_kind: test
priority: 15
lead_inbox: inbox_ravi
writer: Ravi
minted_by: ravi
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
pages_file: plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json
segment: S4
panel_ids: '["P16", "P17", "P18"]'
image_files: '["plans/job_instances/PDF-PANEL-IMAGE-U10S4P16-ravi-PROD/P16.png", "plans/job_instances/PDF-PANEL-IMAGE-U10S4P17-ravi-PROD/P17.png", "plans/job_instances/PDF-PANEL-IMAGE-U10S4P18-ravi-PROD/P18.png"]'
provenance_files: '["plans/job_instances/PDF-PANEL-IMAGE-U10S4P16-ravi-PROD/P16.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U10S4P17-ravi-PROD/P17.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U10S4P18-ravi-PROD/P18.provenance.txt"]'
draft_file: plans/job_instances/PDF-SEG-DRAFT-U10S4-ravi-PROD/draft.json
transcript: plans/context/units/unit-10/TRANSCRIPT_LOCKED.md
transcript_sha: 42c28f334711b98ded90e4fd08584503609501c6
panels_per_page: 4
image_min_w: 1920
image_min_h: 1080
image_min_std: 12
input_space: unit-10 S4 3 panels P16-P18 from SEG-DRAFT-U10S4-ravi-PROD + PANEL-IMAGE ravi PROD plates; first unit-10 page regression
input_sha: 83292462d039e8f10ddb47c82898ca240eef6174
critique:
- pass: 1
  by: ravi-mint-pdf
  at: '2026-12-17T21:43:40+00:00'
  verdict: clean
  note: 'pass1 minting side (critiqued twice): audit clean; pair input_sha 83292462 identical; source = DONE PDF-SEG-DRAFT-U10S4-ravi-PROD draft.json + DONE production plates PDF-PANEL-IMAGE-U10S4P16/P17/P18-ravi-PROD
    png+provenance + unit-10 transcript + standards, git-blob pinned; depends_on names all four producers; first unit-10 SEG-IMAGE regression (earlier REG1-REG4 all unit-07; production pages were v11);
    targets side-disjoint; no MISSING; minted_by ravi; accept_output false. Pass 2 owed by noema.'
  side: ravi
- pass: 2
  by: noema-pipeline-next1701
  at: '2026-12-17T22:05:25+00:00'
  verdict: clean
  note: 'pass2 noema targeted: pair identical input_sha 83292462, source pins draft 04ebd00f + P16/P17/P18 plates exact at head, deps SEG-DRAFT-U10S4 + PANEL P16/P17/P18 PROD all DONE, targets side-disjoint,
    no MISSING placeholder; inputs ready'
  side: noema
history:
- 2026-12-17T21:41:47+00:00 PLANNED->PENDING minted
- 2026-12-17T22:05:25+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next1701
- 2026-12-17T22:38:39+00:00 CLAIMABLE->CLAIMED by Production-1738
- 2026-12-17T22:41:06+00:00 CLAIMED->RUNNING
- 2026-12-17T22:41:06+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json
- 2026-12-17T22:43:10+00:00 SUBMITTED->IN_REVIEW side-review yes by Production-agent
- '2026-12-17T23:12:48+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> fallback-lane: review deadline 30m exceeded: submitted 2026-12-17T22:41:06+00:00, age 32m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-17T23:18:34+00:00 IN_REVIEW->DONE cross-review yes noema-pipeline-exec-next14 sample5 0 wrong
skill_path: plans/job_types/_skills/PDF-SEG-IMAGE.skill.md
skill_sha: 4b7a9d751534efc64d426500d6c6e685e25f42b93ab725887bc69a0485df034f
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
kill_at: '2026-12-17T22:58:39+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-REG5/pages.json
side_review:
  by: Production-agent
  verdict: 'yes'
  evidence: checks 4/4
  at: '2026-12-17T22:43:10+00:00'
side_reviews:
- by: Production-agent
  verdict: 'yes'
  at: '2026-12-17T22:43:10+00:00'
reassigned_from: noema-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-17T22:41:06+00:00, age 32m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-17T23:12:48+00:00'
review:
  by: noema-pipeline-exec-next14
  verdict: 'yes'
  evidence: 'cross-review noema sample5 0 wrong: pages 7061c158 2099B segment S4 panel_ids P16-P18 panel_count 3 one page in draft order; silent P16 exact, balloons P17x2 P18x1 verbatim draft text bold-keyword only, axis_labels [] all panels as draft; panel_images prompt_sha/image_sha each bound in provenance records, source pins draft 04ebd00f + plates P16 06baf079 P17 4d8d01f0 P18 bc99d9a0 exact in git; submit f341cb85 overlay shas recomputed exact for all 3 balloons, arrangement/cohesion pass stated, overlays in pages.json never baked; maker Production-1738 side-review yes Production-agent; verdict yes'
  at: '2026-12-17T23:18:34+00:00'
reviewed_at: '2026-12-17T23:18:34+00:00'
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
