---
type_id: PDF-SEG-IMAGE
title: Place panels and letter balloons
group: pdf
subgroup: production
version: 13
style_examples: true
status: draft-for-review
graduated_version: 12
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
  path: plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json
  check: 'jq -e --argjson ids ''["P15", "P16"]'' ''(($ids|length)>0 and (($ids|unique|length)==($ids|length)) and [.pages[].panel_ids[]]==$ids)'' plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json
    && jq -e --argjson ids ''["P15", "P16"]'' ''([.panels[].panel_id]==$ids)'' plans/job_instances/PDF-SEG-DRAFT-U13S7-ravi-PROD/draft.json && python3 -c ''import subprocess,sys; ids=["P15", "P16"]; imgs=["plans/job_instances/PDF-PANEL-IMAGE-U13S7P15-noema-PROD/P15.png",
    "plans/job_instances/PDF-PANEL-IMAGE-U13S7P16-noema-PROD/P16.png"]; provs=["plans/job_instances/PDF-PANEL-IMAGE-U13S7P15-noema-PROD/P15.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U13S7P16-noema-PROD/P16.provenance.txt"];
    cmds=[lambda f:["python3","plans/core/jobs/asset_checks.py","dims",f,"--min-w","1920","--min-h","1080"],lambda f:["python3","plans/core/jobs/asset_checks.py","content",f,"--min-std","12"],lambda f:["python3","plans/core/jobs/asset_checks.py","still-ext",f]];
    ok=len(ids)>0 and len(ids)==len(imgs)==len(provs) and all(subprocess.run(c(f)).returncode==0 for f in imgs for c in cmds) and all(subprocess.run(["python3","plans/core/jobs/asset_checks.py","provenance",f,"--require","prompt,model,seed_or_id,plan_row,cite"]).returncode==0
    for f in provs); import hashlib,json; pg=json.load(open("plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json")); dr=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U13S7-ravi-PROD/draft.json"));
    pi=pg.get("panel_images",[]); ok=ok and len(set(imgs))==len(imgs) and len(set(provs))==len(provs) and [x.get("panel_id") for x in pi]==ids and [x.get("image_file") for x in pi]==imgs and [x.get("provenance_file")
    for x in pi]==provs and all(x.get("prompt_sha")==hashlib.sha256(open(dp["prompt_file"],"rb").read()).hexdigest() and ("prompt_sha: "+x["prompt_sha"]) in open(x["provenance_file"]).read() and x.get("image_sha")==hashlib.sha256(open(x["image_file"],"rb").read()).hexdigest()
    and ("image_sha: "+x["image_sha"]) in open(x["provenance_file"]).read() for x,dp in zip(pi,dr["panels"])); sys.exit(0 if ok else 1)'''
- kind: page_count
  path: plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json
  check: jq -e --argjson ppp 4 --argjson ids '["P15", "P16"]' --arg seg S7 '(.segment==$seg) and (.panel_ids==$ids) and (.panel_count==($ids|length)) and (.pages|length)==((($ids|length)+$ppp-1)/$ppp|floor)
    and ([.pages[]|select((.panel_ids|length)==0 or (.panel_ids|length)>$ppp)]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json
- kind: lettering
  path: plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json
  check: jq -e --argjson ids '["P15", "P16"]' '([.pages[].balloons[]?.panel_id]) as $b | (.silent_panel_ids//[]) as $s | ((($b|unique)+$s)|sort)==($ids|sort) and (($s|unique|length)==($s|length)) and ([.pages[]|.panel_ids
    as $p|.balloons[]?|select(.panel_id as $x|($p|index($x))==null)]|length)==0 and ([$ids[]|. as $id|select(([$b[]|select(.==$id)]|length)>2)]|length)==0 and ([.pages[].balloons[]?|select((.panel_id|type)!="string"
    or (.lettering|type)!="string" or ((.lettering|test("\\*\\*[^*[:space:]][^*]*\\*\\*"))|not))]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U13S7-ravi-PROD/draft.json
    '([$draft[0].panels[]|.panel_id as $p|.balloons[]|[$p,.text]]|sort)==([.pages[].balloons[]?|[.panel_id,(.lettering|gsub("\\*\\*";""))]]|sort)' plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json
    && test $(git hash-object plans/context/units/unit-13/TRANSCRIPT_LOCKED.md) = 488d3f029de7db0a78ede58e71da295b69a67f91 && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U13S7-ravi-PROD/draft.json
    --transcript plans/context/units/unit-13/TRANSCRIPT_LOCKED.md && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U13S7-ravi-PROD/draft.json '([.pages[].axis_labels[]?|{panel_id,labels}]|sort_by(.panel_id))==([$draft[0].panels[]|{panel_id,labels:(.axis_labels//[])}]|sort_by(.panel_id))'
    plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json
- kind: hq_note
  path: plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13.files/submit.md --instance PDF-SEG-IMAGE-U13S7-ravi-REG13 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: PDF-SEG-IMAGE-U13S7-ravi-REG13
type_version: 13
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG13 (graduated PDF-SEG-IMAGE re-tested at current type version v13; run_kind test, no star, accept_output false, test output not accepted into production; a FAIL reopens the
  type as a proposal to Noema). Input: unit-13 S7, panels P15+P16 (beats B104.4/B104.5) from DONE PDF-SEG-DRAFT-U13S7-ravi-PROD and DONE production plates PDF-PANEL-IMAGE-U13S7P15-noema-PROD + PDF-PANEL-IMAGE-U13S7P16-noema-PROD.
  Aspect: two-panel page - four balloons (two per panel) lettered verbatim in PatrickHand (V44), axis_labels empty both panels, sentence-ribbon/sea-of-tiles plate then concept-sphere plate in draft order.
  Same input both sides.'
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U13S7-ravi-PROD/draft.json
  sha: 1d3e3a219260ed9307d09ff845fd2a8b03a999bb
- path: plans/job_instances/PDF-PANEL-IMAGE-U13S7P15-noema-PROD/P15.png
  sha: 1f30bd7d58e00ae77ff602b16e2f844e40d8f769
- path: plans/job_instances/PDF-PANEL-IMAGE-U13S7P15-noema-PROD/P15.provenance.txt
  sha: 787954f14d1138c1cb509d72eb7354cbc84c4f63
- path: plans/job_instances/PDF-PANEL-IMAGE-U13S7P16-noema-PROD/P16.png
  sha: 4721b21acf160f713b5ba29ff34502e097ac32cb
- path: plans/job_instances/PDF-PANEL-IMAGE-U13S7P16-noema-PROD/P16.provenance.txt
  sha: e9062d2362d6cda5ff6a9154db6af371e85a6c32
- path: plans/context/units/unit-13/TRANSCRIPT_LOCKED.md
  sha: 488d3f029de7db0a78ede58e71da295b69a67f91
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-13
  segment: S7
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13.md
- plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json
depends_on_instances:
- PDF-SEG-DRAFT-U13S7-ravi-PROD
- PDF-PANEL-IMAGE-U13S7P15-noema-PROD
- PDF-PANEL-IMAGE-U13S7P16-noema-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-0740
claimed_at: '2026-12-19T12:41:30+00:00'
maker_run: TestB-0740
held_since: ''
held_minutes: 0
done_at: '2026-12-19T12:43:03+00:00'
own_minutes: 1.6
attempts: 0
side: ravi
run_kind: test
priority: 6
lead_inbox: inbox_ravi
writer: Ravi
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs (1-2 regression checks per graduated PDF type), distinct real input per round, exact producer dependencies; Hadi
  14:15 minting never stops'
pages_file: plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json
segment: S7
panel_ids: '["P15", "P16"]'
image_files: '["plans/job_instances/PDF-PANEL-IMAGE-U13S7P15-noema-PROD/P15.png", "plans/job_instances/PDF-PANEL-IMAGE-U13S7P16-noema-PROD/P16.png"]'
provenance_files: '["plans/job_instances/PDF-PANEL-IMAGE-U13S7P15-noema-PROD/P15.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U13S7P16-noema-PROD/P16.provenance.txt"]'
draft_file: plans/job_instances/PDF-SEG-DRAFT-U13S7-ravi-PROD/draft.json
transcript: plans/context/units/unit-13/TRANSCRIPT_LOCKED.md
transcript_sha: 488d3f029de7db0a78ede58e71da295b69a67f91
panels_per_page: 4
image_min_w: 1920
image_min_h: 1080
image_min_std: 12
input_space: unit-13 S7 panels P15+P16 (B104.4/B104.5) from SEG-DRAFT-U13S7-ravi-PROD + PANEL-IMAGE noema PROD plates; two-panel regression
skill_path: plans/job_types/_skills/PDF-SEG-IMAGE.skill.md
step_stamps_missing: true
standards_file: plans/context/STANDARDS.draft.json
standards_sha: 02ed877b55a3918d22303713c825040800d81cb2
draft_sha: 1d3e3a219260ed9307d09ff845fd2a8b03a999bb
minted_by: ravi
input_sha: 4f214ded460bf5d4ea20c582e88a83180711fdc0
skill_sha: b624e724e3f6a9b111f650b5183742c5e3de0d0d730adcd5f789d931a8288360
critique:
- pass: 1
  by: sprint0724-mint
  at: '2026-12-19T12:33:36+00:00'
  verdict: clean
  note: 'pass1 sprint0724-mint, 2 iterations: it1 dry-run clone from REG12 caught stale draft_sha 60be78ad (U13S8) carried in fill, fixed by explicit draft_sha pin 1d3e3a21 before mint; it2 minted pair,
    mint_critique audit p0 clean both copies, all 7 source pins git hash-object verified (draft 1d3e3a21, P15.png 1f30bd7d, P15.provenance 787954f1, P16.png 4721b21a, P16.provenance e9062d23, transcript
    488d3f02, standards 02ed877b), deps PDF-SEG-DRAFT-U13S7-ravi-PROD + PDF-PANEL-IMAGE-U13S7P15/P16-noema-PROD all DONE, draft panels [P15,P16] beats B104.4/B104.5 2 balloons each axis_labels [], input_sha
    4f214ded skill_sha b624e724 identical both, pair diff only side paths/instance_id/side/lead_inbox, held_on empty pri6 PENDING, targets absent; pass2 owed non-minting noema, never self-pass'
  side: ravi
- pass: 2
  by: noema-antistall0733
  at: '2026-12-19T12:36:50+00:00'
  verdict: clean
  note: 'pass2 clean noema-antistall0733: pair diff only side paths/instance_id/side/lead_inbox + critique timestamp; all 7 source pins blob-match fresh tree head 34310bb3 (draft 1d3e3a21, P15.png 1f30bd7d,
    P15.provenance 787954f1, P16.png 4721b21a, P16.provenance e9062d23, transcript 488d3f02, standards 02ed877b); deps PDF-SEG-DRAFT-U13S7-ravi-PROD + PDF-PANEL-IMAGE-U13S7P15/P16-noema-PROD all DONE at
    head; draft.json panels P15/B104.4 P16/B104.5, 2 balloons each, axis_labels [] both matching objective; input_sha 4f214ded skill_sha b624e724 standards_sha 02ed877b identical both; scope unit-13/S7
    matches input_space; held_on empty pri6; targets absent both sides'
  side: noema
history:
- 2026-12-19T12:33:05+00:00 PLANNED->PENDING minted
- 2026-12-19T12:37:25+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-antistall0733
- 2026-12-19T12:41:30+00:00 CLAIMABLE->CLAIMED by TestB-0740
- 2026-12-19T12:43:03+00:00 CLAIMED->RUNNING
- 2026-12-19T12:43:03+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json
- 2026-12-19T12:44:38+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
- 2026-12-19T12:47:31+00:00 IN_REVIEW->DONE
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
kill_at: '2026-12-19T13:01:30+00:00'
seal_output: plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-REG13/pages.json
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: 'TestB 0740 checks 4/4; viewed P15 plate; forbidden: baked-in balloon text absent, halo absent, axis labels absent'
  at: '2026-12-19T12:44:38+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-19T12:44:38+00:00'
reviewed_at: '2026-12-19T12:47:31+00:00'
review_wait_minutes: 4.5
review:
  by: noema-antistall0743
  verdict: 'yes'
  evidence: '0743 cross-review head ade04cf5: pages.json S7 P15+P16 panel_count 2 draft order, 4 balloons verbatim vs draft 1d3e3a21 bold only, axis_labels [] both, silent [], prompt_sha/image_sha identical
    to provenance records and to noema pair, submit instance+result+overlay assets+three_axes present, side_review yes TestB-agent with forbidden line, maker TestB-0740 != reviewer, 0/5 sampled wrong; forbidden:
    baked-in balloon text absent, halo absent, readable-icon tiles absent'
  at: '2026-12-19T12:47:31+00:00'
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
