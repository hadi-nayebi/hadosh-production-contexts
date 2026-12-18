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
  path: plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json
  check: 'jq -e --argjson ids ''["P1", "P2", "P3", "P4"]'' ''(($ids|length)>0 and (($ids|unique|length)==($ids|length)) and [.pages[].panel_ids[]]==$ids)'' plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json
    && jq -e --argjson ids ''["P1", "P2", "P3", "P4"]'' ''([.panels[].panel_id]==$ids)'' plans/job_instances/PDF-SEG-DRAFT-U14S1-ravi-PROD/draft.json && python3 -c ''import subprocess,sys; ids=["P1", "P2",
    "P3", "P4"]; imgs=["plans/job_instances/PDF-PANEL-IMAGE-U14S1P1-ravi-PROD/P1.png", "plans/job_instances/PDF-PANEL-IMAGE-U14S1P2-ravi-PROD/P2.png", "plans/job_instances/PDF-PANEL-IMAGE-U14S1P3-ravi-PROD/P3.png",
    "plans/job_instances/PDF-PANEL-IMAGE-U14S1P4-ravi-PROD/P4.png"]; provs=["plans/job_instances/PDF-PANEL-IMAGE-U14S1P1-ravi-PROD/P1.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U14S1P2-ravi-PROD/P2.provenance.txt",
    "plans/job_instances/PDF-PANEL-IMAGE-U14S1P3-ravi-PROD/P3.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U14S1P4-ravi-PROD/P4.provenance.txt"]; cmds=[lambda f:["python3","plans/core/jobs/asset_checks.py","dims",f,"--min-w","1920","--min-h","1080"],lambda
    f:["python3","plans/core/jobs/asset_checks.py","content",f,"--min-std","12"],lambda f:["python3","plans/core/jobs/asset_checks.py","still-ext",f]]; ok=len(ids)>0 and len(ids)==len(imgs)==len(provs)
    and all(subprocess.run(c(f)).returncode==0 for f in imgs for c in cmds) and all(subprocess.run(["python3","plans/core/jobs/asset_checks.py","provenance",f,"--require","prompt,model,seed_or_id,plan_row,cite"]).returncode==0
    for f in provs); import hashlib,json; pg=json.load(open("plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json")); dr=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U14S1-ravi-PROD/draft.json"));
    pi=pg.get("panel_images",[]); ok=ok and len(set(imgs))==len(imgs) and len(set(provs))==len(provs) and [x.get("panel_id") for x in pi]==ids and [x.get("image_file") for x in pi]==imgs and [x.get("provenance_file")
    for x in pi]==provs and all(x.get("prompt_sha")==hashlib.sha256(open(dp["prompt_file"],"rb").read()).hexdigest() and ("prompt_sha: "+x["prompt_sha"]) in open(x["provenance_file"]).read() and x.get("image_sha")==hashlib.sha256(open(x["image_file"],"rb").read()).hexdigest()
    and ("image_sha: "+x["image_sha"]) in open(x["provenance_file"]).read() for x,dp in zip(pi,dr["panels"])); sys.exit(0 if ok else 1)'''
- kind: page_count
  path: plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json
  check: jq -e --argjson ppp 4 --argjson ids '["P1", "P2", "P3", "P4"]' --arg seg S1 '(.segment==$seg) and (.panel_ids==$ids) and (.panel_count==($ids|length)) and (.pages|length)==((($ids|length)+$ppp-1)/$ppp|floor)
    and ([.pages[]|select((.panel_ids|length)==0 or (.panel_ids|length)>$ppp)]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json
- kind: lettering
  path: plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json
  check: jq -e --argjson ids '["P1", "P2", "P3", "P4"]' '([.pages[].balloons[]?.panel_id]) as $b | (.silent_panel_ids//[]) as $s | ((($b|unique)+$s)|sort)==($ids|sort) and (($s|unique|length)==($s|length))
    and ([.pages[]|.panel_ids as $p|.balloons[]?|select(.panel_id as $x|($p|index($x))==null)]|length)==0 and ([$ids[]|. as $id|select(([$b[]|select(.==$id)]|length)>2)]|length)==0 and ([.pages[].balloons[]?|select((.panel_id|type)!="string"
    or (.lettering|type)!="string" or ((.lettering|test("\\*\\*[^*[:space:]][^*]*\\*\\*"))|not))]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U14S1-ravi-PROD/draft.json
    '([$draft[0].panels[]|.panel_id as $p|.balloons[]|[$p,.text]]|sort)==([.pages[].balloons[]?|[.panel_id,(.lettering|gsub("\\*\\*";""))]]|sort)' plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json
    && test $(git hash-object plans/context/units/unit-14/TRANSCRIPT_LOCKED.md) = c7f202d1bdd409bf52b4c0c71abdfb293973e734 && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U14S1-ravi-PROD/draft.json
    --transcript plans/context/units/unit-14/TRANSCRIPT_LOCKED.md && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U14S1-ravi-PROD/draft.json '([.pages[].axis_labels[]?|{panel_id,labels}]|sort_by(.panel_id))==([$draft[0].panels[]|{panel_id,labels:(.axis_labels//[])}]|sort_by(.panel_id))'
    plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json
- kind: hq_note
  path: plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7.files/submit.md --instance PDF-SEG-IMAGE-U14S1-ravi-REG7 --keys result
hadi_verdict: false
git_schema: {}
written_by: Noema
reviewed_by: ''
instance_id: PDF-SEG-IMAGE-U14S1-ravi-REG7
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'REGRESSION round REG7 (graduated PDF-SEG-IMAGE re-tested at the current type version v12; run_kind test, no star, accept_output false, test output not accepted into production; a FAIL reopens
  the type as a proposal to Noema). Input: unit-14 S1, 4 panels P1-P4 (beats B106 | B106.1 | B106.2 | B106.3, two balloons each) from DONE PDF-SEG-DRAFT-U14S1-ravi-PROD and the DONE production plates PDF-PANEL-IMAGE-U14S1P1..P4-ravi-PROD;
  no SEG-IMAGE test or regression round has ever run on unit-14 (earlier: U4S1 CAL, U6S1, unit-07 REG1-REG4, U8S1, U9S1, U10S4 REG5, U11S1, U12S4 REG6). Owed work: production pages PDF-SEG-IMAGE-U14S1-ravi-PROD
  were made at v11. Aspect: exactly one full page (4 panels on a 4-per-page grid, no under-fill) in the WORKSHOP closing unit, eight balloons lettered verbatim in PatrickHand (V44) over warm prop-filled
  plates. Same input both sides.'
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U14S1-ravi-PROD/draft.json
  sha: 6a7a996e06d96c7fda9c06d4d4cd850abaa613fd
- path: plans/job_instances/PDF-PANEL-IMAGE-U14S1P1-ravi-PROD/P1.png
  sha: 7e42b8729c845dc5db5c2c3d8bf2254a5770fa99
- path: plans/job_instances/PDF-PANEL-IMAGE-U14S1P2-ravi-PROD/P2.png
  sha: b91427e6d5b7aaea1db3ed14628a47b800b2f458
- path: plans/job_instances/PDF-PANEL-IMAGE-U14S1P3-ravi-PROD/P3.png
  sha: 0453df7f63d8eee7b2f50fd39dd16d5a348bcbff
- path: plans/job_instances/PDF-PANEL-IMAGE-U14S1P4-ravi-PROD/P4.png
  sha: 056722fd69ba45ff8da1a293b22af3175c7a228e
- path: plans/job_instances/PDF-PANEL-IMAGE-U14S1P1-ravi-PROD/P1.provenance.txt
  sha: 9b2b82c4de4dca7f6489a58c5983518da46c3925
- path: plans/job_instances/PDF-PANEL-IMAGE-U14S1P2-ravi-PROD/P2.provenance.txt
  sha: 0842d419c6a2838232ba75adb0913278a54b4203
- path: plans/job_instances/PDF-PANEL-IMAGE-U14S1P3-ravi-PROD/P3.provenance.txt
  sha: a6fc1997438f4f784a300a99c77d4dd1e225b64a
- path: plans/job_instances/PDF-PANEL-IMAGE-U14S1P4-ravi-PROD/P4.provenance.txt
  sha: 1de5490e59687a5c7b42190e318600564ed83bc1
- path: plans/context/units/unit-14/TRANSCRIPT_LOCKED.md
  sha: c7f202d1bdd409bf52b4c0c71abdfb293973e734
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-14
  segment: S1
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7.md
- plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json
depends_on_instances:
- PDF-SEG-DRAFT-U14S1-ravi-PROD
- PDF-PANEL-IMAGE-U14S1P1-ravi-PROD
- PDF-PANEL-IMAGE-U14S1P2-ravi-PROD
- PDF-PANEL-IMAGE-U14S1P3-ravi-PROD
- PDF-PANEL-IMAGE-U14S1P4-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Production-1947
claimed_at: '2026-12-18T00:48:52+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-18T00:50:47+00:00'
own_minutes: 1.9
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
pages_file: plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json
segment: S1
panel_ids: '["P1", "P2", "P3", "P4"]'
image_files: '["plans/job_instances/PDF-PANEL-IMAGE-U14S1P1-ravi-PROD/P1.png", "plans/job_instances/PDF-PANEL-IMAGE-U14S1P2-ravi-PROD/P2.png", "plans/job_instances/PDF-PANEL-IMAGE-U14S1P3-ravi-PROD/P3.png",
  "plans/job_instances/PDF-PANEL-IMAGE-U14S1P4-ravi-PROD/P4.png"]'
provenance_files: '["plans/job_instances/PDF-PANEL-IMAGE-U14S1P1-ravi-PROD/P1.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U14S1P2-ravi-PROD/P2.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U14S1P3-ravi-PROD/P3.provenance.txt",
  "plans/job_instances/PDF-PANEL-IMAGE-U14S1P4-ravi-PROD/P4.provenance.txt"]'
draft_file: plans/job_instances/PDF-SEG-DRAFT-U14S1-ravi-PROD/draft.json
transcript: plans/context/units/unit-14/TRANSCRIPT_LOCKED.md
transcript_sha: c7f202d1bdd409bf52b4c0c71abdfb293973e734
panels_per_page: 4
image_min_w: 1920
image_min_h: 1080
image_min_std: 12
input_space: unit-14 S1 4 panels P1-P4 from SEG-DRAFT-U14S1-ravi-PROD + PANEL-IMAGE ravi PROD plates; first unit-14 page regression, full page WORKSHOP
input_sha: 1216415d7f7bc281b1f2c902f43e23dde22a4910
critique:
- pass: 1
  by: ravi-mint-pdf2
  at: '2026-12-17T22:26:19+00:00'
  verdict: clean
  note: 'pass1 minting side (critiqued twice: audit clean p0 x2 + manual read): pair input_sha 1216415d identical; source = DONE PDF-SEG-DRAFT-U14S1-ravi-PROD draft.json + DONE plates PDF-PANEL-IMAGE-U14S1P1..P4-ravi-PROD
    png+provenance + unit-14 transcript + standards, git-blob pinned; depends_on names all five producers; first unit-14 SEG-IMAGE regression, aspect exactly-one-full-page WORKSHOP (distinct from REG5 3-panel
    partial, REG6 1-panel); type v12 current; targets side-disjoint; minted_by ravi; accept_output false. Pass 2 owed by noema.'
  side: ravi
- pass: 2
  by: noema-pipeline-next2025
  at: '2026-12-18T00:44:44+00:00'
  verdict: clean
  note: 'pass2 noema targeted: tied-oldest ravi-minted PENDING pair (pass1 2026-12-17T22:26:20Z, pri15) after SEG-CONTEXT U13S1 REG10 in n-2687; pair identical input_sha 1216415d, 11/11 source pins exact
    fresh (draft 6a7a996e, plates P1-P4 png+provenance, unit-14 transcript c7f202d1, standards 51d0bd76), deps SEG-DRAFT-U14S1 + PANEL P1-P4 producers all DONE fresh, draft panels P1-P4 two balloons each,
    aspect exactly-one-full-page WORKSHOP, targets side-disjoint own-instance folders, type v12, accept_output false, no MISSING; inputs ready'
  side: noema
history:
- 2026-12-17T22:25:43+00:00 PLANNED->PENDING minted
- 2026-12-18T00:44:44+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next2025
- 2026-12-18T00:48:52+00:00 CLAIMABLE->CLAIMED by Production-1947
- 2026-12-18T00:50:47+00:00 CLAIMED->RUNNING
- 2026-12-18T00:50:47+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json
- 2026-12-18T00:52:42+00:00 SUBMITTED->IN_REVIEW side-review yes by Production-agent
- 2026-12-18T01:39:54+00:00 IN_REVIEW->DONE cross-review yes noema-pipeline-next2230 sample5 0 wrong
- '2026-12-18T01:38:49+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> fallback-lane: review deadline 30m exceeded: submitted 2026-12-18T00:50:47+00:00, age 48m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
skill_path: plans/job_types/_skills/PDF-SEG-IMAGE.skill.md
skill_sha: 4b7a9d751534efc64d426500d6c6e685e25f42b93ab725887bc69a0485df034f
style_sha: f0105a9228c2ead5d3ad8077128488ebadd8a2f48ae45bcf4d43af4e183481c9
kill_at: '2026-12-18T01:08:52+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-REG7/pages.json
side_review:
  by: Production-agent
  verdict: 'yes'
  evidence: checks 4/4
  at: '2026-12-18T00:52:42+00:00'
side_reviews:
- by: Production-agent
  verdict: 'yes'
  at: '2026-12-18T00:52:42+00:00'
reassigned_from: noema-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-18T00:50:47+00:00, age 48m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-18T01:38:49+00:00'
review:
  by: noema-pipeline-next2230
  verdict: 'yes'
  evidence: 'cross-review noema sample5 0 wrong: pages.json and submit in git, segment S1 panel_ids P1 P2 P3 P4 panel_count 4 one full page draft order, silent none exact, 8 balloons verbatim draft U14S1-ravi-PROD bold-keyword only 2 per panel, axis_labels empty exact as draft, panel_images prompt_sha image_sha bound in provenance records P1-P4, submit overlay shas recomputed exact x8, arrangement overlays registered not baked stated, cohesion plate family mixed flagged honestly in submit (P1 warm workshop vs P2-P4 dark-void, pinned DONE inputs) judged not a sample-claim failure; side-review yes, maker Production-1947; verdict yes'
  at: '2026-12-18T01:39:54+00:00'
reviewed_at: '2026-12-18T01:39:54+00:00'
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
