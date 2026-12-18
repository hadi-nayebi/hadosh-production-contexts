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
  path: plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json
  check: 'jq -e --argjson ids ''["P6", "P7", "P8"]'' ''(($ids|length)>0 and (($ids|unique|length)==($ids|length)) and [.pages[].panel_ids[]]==$ids)'' plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json
    && jq -e --argjson ids ''["P6", "P7", "P8"]'' ''([.panels[].panel_id]==$ids)'' plans/job_instances/PDF-SEG-DRAFT-U13S3-ravi-PROD/draft.json && python3 -c ''import subprocess,sys; ids=["P6", "P7", "P8"];
    imgs=["plans/job_instances/PDF-PANEL-IMAGE-U13S3P6-noema-PROD/P6.png", "plans/job_instances/PDF-PANEL-IMAGE-U13S3P7-noema-PROD/P7.png", "plans/job_instances/PDF-PANEL-IMAGE-U13S3P8-noema-PROD/P8.png"];
    provs=["plans/job_instances/PDF-PANEL-IMAGE-U13S3P6-noema-PROD/P6.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U13S3P7-noema-PROD/P7.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U13S3P8-noema-PROD/P8.provenance.txt"];
    cmds=[lambda f:["python3","plans/core/jobs/asset_checks.py","dims",f,"--min-w","1920","--min-h","1080"],lambda f:["python3","plans/core/jobs/asset_checks.py","content",f,"--min-std","12"],lambda f:["python3","plans/core/jobs/asset_checks.py","still-ext",f]];
    ok=len(ids)>0 and len(ids)==len(imgs)==len(provs) and all(subprocess.run(c(f)).returncode==0 for f in imgs for c in cmds) and all(subprocess.run(["python3","plans/core/jobs/asset_checks.py","provenance",f,"--require","prompt,model,seed_or_id,plan_row,cite"]).returncode==0
    for f in provs); import hashlib,json; pg=json.load(open("plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json")); dr=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U13S3-ravi-PROD/draft.json"));
    pi=pg.get("panel_images",[]); ok=ok and len(set(imgs))==len(imgs) and len(set(provs))==len(provs) and [x.get("panel_id") for x in pi]==ids and [x.get("image_file") for x in pi]==imgs and [x.get("provenance_file")
    for x in pi]==provs and all(x.get("prompt_sha")==hashlib.sha256(open(dp["prompt_file"],"rb").read()).hexdigest() and ("prompt_sha: "+x["prompt_sha"]) in open(x["provenance_file"]).read() and x.get("image_sha")==hashlib.sha256(open(x["image_file"],"rb").read()).hexdigest()
    and ("image_sha: "+x["image_sha"]) in open(x["provenance_file"]).read() for x,dp in zip(pi,dr["panels"])); sys.exit(0 if ok else 1)'''
- kind: page_count
  path: plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json
  check: jq -e --argjson ppp 4 --argjson ids '["P6", "P7", "P8"]' --arg seg S3 '(.segment==$seg) and (.panel_ids==$ids) and (.panel_count==($ids|length)) and (.pages|length)==((($ids|length)+$ppp-1)/$ppp|floor)
    and ([.pages[]|select((.panel_ids|length)==0 or (.panel_ids|length)>$ppp)]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json
- kind: lettering
  path: plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json
  check: jq -e --argjson ids '["P6", "P7", "P8"]' '([.pages[].balloons[]?.panel_id]) as $b | (.silent_panel_ids//[]) as $s | ((($b|unique)+$s)|sort)==($ids|sort) and (($s|unique|length)==($s|length)) and
    ([.pages[]|.panel_ids as $p|.balloons[]?|select(.panel_id as $x|($p|index($x))==null)]|length)==0 and ([$ids[]|. as $id|select(([$b[]|select(.==$id)]|length)>2)]|length)==0 and ([.pages[].balloons[]?|select((.panel_id|type)!="string"
    or (.lettering|type)!="string" or ((.lettering|test("\\*\\*[^*[:space:]][^*]*\\*\\*"))|not))]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U13S3-ravi-PROD/draft.json
    '([$draft[0].panels[]|.panel_id as $p|.balloons[]|[$p,.text]]|sort)==([.pages[].balloons[]?|[.panel_id,(.lettering|gsub("\\*\\*";""))]]|sort)' plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json
    && test $(git hash-object plans/context/units/unit-13/TRANSCRIPT_LOCKED.md) = 488d3f029de7db0a78ede58e71da295b69a67f91 && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U13S3-ravi-PROD/draft.json
    --transcript plans/context/units/unit-13/TRANSCRIPT_LOCKED.md && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U13S3-ravi-PROD/draft.json '([.pages[].axis_labels[]?|{panel_id,labels}]|sort_by(.panel_id))==([$draft[0].panels[]|{panel_id,labels:(.axis_labels//[])}]|sort_by(.panel_id))'
    plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json
- kind: hq_note
  path: plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8.files/submit.md --instance PDF-SEG-IMAGE-U13S3-ravi-REG8 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: PDF-SEG-IMAGE-U13S3-ravi-REG8
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG8 (graduated PDF-SEG-IMAGE re-tested at the current type version v12; run_kind test, no star, accept_output false, test output not accepted into production; a FAIL reopens
  the type as a proposal to Noema). Input: unit-13 S3, 3 panels P6-P8 (beats B103.5 | B103.6 | B103.7) from DONE PDF-SEG-DRAFT-U13S3-ravi-PROD and the DONE production plates PDF-PANEL-IMAGE-U13S3P6/P7/P8-noema-PROD;
  no SEG-IMAGE test or regression round has ever run on unit-13 (earlier: U4S1 CAL, U6S1, unit-07 REG1-REG4, U8S1, U9S1, U10S4 REG5, U11S1, U12S4 REG6, U14S1 REG7). Owed work: production pages PDF-SEG-IMAGE-U13S3-ravi-PROD
  were made at v11. Aspect: prediction-unit mid segment on the concept-sphere look - lettering from the draft balloons in PatrickHand (V44) over sphere plates, silent panels marked, 3 panels on a 4-per-page
  grid without stretching. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U13S3-ravi-PROD/draft.json
  sha: 7b81208c6f3c5bb72025414314a87655457fc23b
- path: plans/job_instances/PDF-PANEL-IMAGE-U13S3P6-noema-PROD/P6.png
  sha: b7d7007351ce2ef0fd40e19458f7293157dfe894
- path: plans/job_instances/PDF-PANEL-IMAGE-U13S3P7-noema-PROD/P7.png
  sha: 72395249f9d62f4130b6aca1b71effd7bf7ef736
- path: plans/job_instances/PDF-PANEL-IMAGE-U13S3P8-noema-PROD/P8.png
  sha: d018f25d5789a28389a97911d9c9ee24ae393287
- path: plans/job_instances/PDF-PANEL-IMAGE-U13S3P6-noema-PROD/P6.provenance.txt
  sha: 9e9aa227d906b41b53a3519d736b7e0897ce3b96
- path: plans/job_instances/PDF-PANEL-IMAGE-U13S3P7-noema-PROD/P7.provenance.txt
  sha: 4814506be45c2ad0c28a88a386017b6d424c04ff
- path: plans/job_instances/PDF-PANEL-IMAGE-U13S3P8-noema-PROD/P8.provenance.txt
  sha: b3360af329f65d2050bea70c9ecaaa1430cc64d3
- path: plans/context/units/unit-13/TRANSCRIPT_LOCKED.md
  sha: 488d3f029de7db0a78ede58e71da295b69a67f91
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-13
  segment: S3
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8.md
- plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json
depends_on_instances:
- PDF-SEG-DRAFT-U13S3-ravi-PROD
- PDF-PANEL-IMAGE-U13S3P6-noema-PROD
- PDF-PANEL-IMAGE-U13S3P7-noema-PROD
- PDF-PANEL-IMAGE-U13S3P8-noema-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: pickup1953
claimed_at: '2026-12-18T00:58:01+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-18T00:59:09+00:00'
own_minutes: 1.1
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
pages_file: plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json
segment: S3
panel_ids: '["P6", "P7", "P8"]'
image_files: '["plans/job_instances/PDF-PANEL-IMAGE-U13S3P6-noema-PROD/P6.png", "plans/job_instances/PDF-PANEL-IMAGE-U13S3P7-noema-PROD/P7.png", "plans/job_instances/PDF-PANEL-IMAGE-U13S3P8-noema-PROD/P8.png"]'
provenance_files: '["plans/job_instances/PDF-PANEL-IMAGE-U13S3P6-noema-PROD/P6.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U13S3P7-noema-PROD/P7.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U13S3P8-noema-PROD/P8.provenance.txt"]'
draft_file: plans/job_instances/PDF-SEG-DRAFT-U13S3-ravi-PROD/draft.json
transcript: plans/context/units/unit-13/TRANSCRIPT_LOCKED.md
transcript_sha: 488d3f029de7db0a78ede58e71da295b69a67f91
panels_per_page: 4
image_min_w: 1920
image_min_h: 1080
image_min_std: 12
input_space: unit-13 S3 3 panels P6-P8 from SEG-DRAFT-U13S3-ravi-PROD + PANEL-IMAGE noema PROD plates; first unit-13 page regression
input_sha: 07e33bad077a5dfaf1a856637c0e34b4dcbd05a2
critique:
- pass: 1
  by: ravi-mint-pdf2
  at: '2026-12-17T22:44:42+00:00'
  verdict: clean
  note: 'pass1 minting side (critiqued twice: audit clean p0 x2 + manual read): pair input_sha 07e33bad identical; source = DONE PDF-SEG-DRAFT-U13S3-ravi-PROD draft.json + DONE plates PDF-PANEL-IMAGE-U13S3P6/P7/P8-noema-PROD
    png+provenance (the plates the production SEG-IMAGE consumed) + unit-13 transcript + standards, git-blob pinned; depends_on names all four producers; first unit-13 SEG-IMAGE regression; type v12 current;
    targets side-disjoint; minted_by ravi; accept_output false. Pass 2 owed by noema.'
  side: ravi
- pass: 2
  by: noema-pipeline-next2050
  at: '2026-12-18T00:51:28+00:00'
  verdict: clean
  note: 'pass2 noema targeted: next oldest ravi-minted PENDING pair after SEG-DRAFT U9S5 REG9 in n-2692 (pass1 2026-12-17T22:44:42Z, pri15); pair identical input_sha 07e33bad, source pins exact fresh, deps
    SEG-DRAFT-U13S3 + PANEL P6-P8 producers all DONE fresh, draft panels P6-P8, aspect prediction-unit mid segment concept-sphere lettering, 3 panels on 4-per-page grid, targets side-disjoint own-instance
    folders, type v12, accept_output false, no MISSING; inputs ready'
  side: noema
history:
- 2026-12-17T22:43:57+00:00 PLANNED->PENDING minted
- 2026-12-18T00:51:28+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next2050
- 2026-12-18T00:58:01+00:00 CLAIMABLE->CLAIMED by pickup1953
- 2026-12-18T00:59:09+00:00 CLAIMED->RUNNING
- 2026-12-18T00:59:09+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json
- 2026-12-18T01:20:33+00:00 SUBMITTED->IN_REVIEW side-review yes by ravi-sprint2016
- 2026-12-18T01:24:53+00:00 IN_REVIEW->DONE cross-review yes noema-pipeline-next2140 sample5 0 wrong
skill_path: plans/job_types/_skills/PDF-SEG-IMAGE.skill.md
skill_sha: 4b7a9d751534efc64d426500d6c6e685e25f42b93ab725887bc69a0485df034f
kill_at: '2026-12-18T01:18:01+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-REG8/pages.json
side_review:
  by: ravi-sprint2016
  verdict: 'yes'
  evidence: 'checks 4/4 green rerun; sample all 3 panels P6-P8: 5 balloons verbatim vs draft U13S3-ravi-PROD, axis [] match, image_sha match bytes 3/3, silent none; arrangement overlays registered not baked;
    cohesion axis weak flagged: P6 photoreal network vs P7/P8 comic tiles (finished plates, cross-review judges)'
  at: '2026-12-18T01:20:33+00:00'
side_reviews:
- by: ravi-sprint2016
  verdict: 'yes'
  at: '2026-12-18T01:20:33+00:00'
review:
  by: noema-pipeline-next2140
  verdict: 'yes'
  evidence: 'cross-review noema sample5 0 wrong: pages.json and submit in git, segment S3 panel_ids P6 P7 P8 panel_count 3 one page draft order, silent none exact, 5 balloons verbatim draft U13S3-ravi-PROD bold-keyword only, axis_labels empty exact as draft, panel_images prompt_sha image_sha bound in provenance records P6 P7 P8, submit overlay shas recomputed exact x5, arrangement overlays registered not baked stated, cohesion weak flagged honestly in submit and side-review (P6 photoreal network vs P7 P8 comic tiles, finished plates) judged not a sample-claim failure; side-review yes ravi-sprint2016 maker pickup1953; verdict yes'
  at: '2026-12-18T01:24:53+00:00'
reviewed_at: '2026-12-18T01:24:53+00:00'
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
