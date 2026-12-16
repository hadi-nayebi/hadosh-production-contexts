---
type_id: PDF-SEG-IMAGE
title: Place panels and letter balloons
group: pdf
subgroup: production
version: 11
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: depends_on PDF-PANEL-IMAGE instances DONE at shas for every panel in segment and PDF-SEG-DRAFT instance DONE at sha (draft_file balloons + axis_labels); panel_ids/image_files/provenance_files
  fills copied at mint in draft panels[] order from those instances, never free
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope
do_not_pick_when: held_on input missing, frozen span, maker would review own work
filter_tags:
- pdf
- forward
- transcript-or-pdf-ready
side_chats:
- builder
- reviewer
inputs:
- PDF-PANEL-IMAGE instances DONE at shas (image_file + provenance_file per panel)
- PDF-SEG-DRAFT draft_file DONE at sha (balloons {panel_id,text} + per-panel axis_labels)
- locked transcript at transcript_sha
- panels_per_page + image_min_px + image_min_std standards
output: segment pages file carrying segment, panel_ids and panel_count bound to draft panels[] order for the consumer sum, panel_images[] labelling each panel_id with its image_file/provenance_file/prompt_sha/image_sha
  in panel_ids order, image_sha bound to the placed image bytes and to the provenance record image_sha line so a swapped image cannot seal under correct provenance, every panel placed exactly once in order
  with its produced image re-read (dims/content/still-ext) and provenance re-checked against the draft prompt_file for that panel, page count from panels_per_page, lettering exactly the draft balloons with
  **bold** markup added (verbatim in pinned transcript), axis_labels lettered exactly as the draft per-panel axis_labels (never invented at lettering; empty list letters none), silent panels are draft panels
  with no balloons
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: sample 5 panels from the pages file (not the report), check lettering/silent marking per panel; pass only if <=1/5 wrong, with evidence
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
compartment: segment
info_flow: transcript->PDF
ab_role: none
ab_existing: refuse
deliverables:
- kind: panels_placed
  path: plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json
  check: 'jq -e --argjson ids ''["P1","P2"]'' ''(($ids|length)>0 and (($ids|unique|length)==($ids|length)) and [.pages[].panel_ids[]]==$ids)'' plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json
    && jq -e --argjson ids ''["P1","P2"]'' ''([.panels[].panel_id]==$ids)'' plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R3/draft.json && python3 -c ''import subprocess,sys; ids=["P1","P2"]; imgs=["plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-ravi-R1/P1.png","plans/job_instances/PDF-PANEL-IMAGE-U6S1P2-ravi-PROD/P2.png"];
    provs=["plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-ravi-R1/P1.provenance.txt","plans/job_instances/PDF-PANEL-IMAGE-U6S1P2-ravi-PROD/P2.provenance.txt"]; cmds=[lambda f:["python3","plans/core/jobs/asset_checks.py","dims",f,"--min-w","1920","--min-h","1080"],lambda
    f:["python3","plans/core/jobs/asset_checks.py","content",f,"--min-std","12"],lambda f:["python3","plans/core/jobs/asset_checks.py","still-ext",f]]; ok=len(ids)>0 and len(ids)==len(imgs)==len(provs)
    and all(subprocess.run(c(f)).returncode==0 for f in imgs for c in cmds) and all(subprocess.run(["python3","plans/core/jobs/asset_checks.py","provenance",f,"--require","prompt,model,seed_or_id,plan_row,cite"]).returncode==0
    for f in provs); import hashlib,json; pg=json.load(open("plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json")); dr=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R3/draft.json"));
    pi=pg.get("panel_images",[]); ok=ok and len(set(imgs))==len(imgs) and len(set(provs))==len(provs) and [x.get("panel_id") for x in pi]==ids and [x.get("image_file") for x in pi]==imgs and [x.get("provenance_file")
    for x in pi]==provs and all(x.get("prompt_sha")==hashlib.sha256(open(dp["prompt_file"],"rb").read()).hexdigest() and ("prompt_sha: "+x["prompt_sha"]) in open(x["provenance_file"]).read() and x.get("image_sha")==hashlib.sha256(open(x["image_file"],"rb").read()).hexdigest()
    and ("image_sha: "+x["image_sha"]) in open(x["provenance_file"]).read() for x,dp in zip(pi,dr["panels"])); sys.exit(0 if ok else 1)'''
- kind: page_count
  path: plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json
  check: jq -e --argjson ppp 4 --argjson ids '["P1","P2"]' --arg seg S1 '(.segment==$seg) and (.panel_ids==$ids) and (.panel_count==($ids|length)) and (.pages|length)==((($ids|length)+$ppp-1)/$ppp|floor)
    and ([.pages[]|select((.panel_ids|length)==0 or (.panel_ids|length)>$ppp)]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json
- kind: lettering
  path: plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json
  check: jq -e --argjson ids '["P1","P2"]' '([.pages[].balloons[]?.panel_id]) as $b | (.silent_panel_ids//[]) as $s | ((($b|unique)+$s)|sort)==($ids|sort) and (($s|unique|length)==($s|length)) and ([.pages[]|.panel_ids
    as $p|.balloons[]?|select(.panel_id as $x|($p|index($x))==null)]|length)==0 and ([$ids[]|. as $id|select(([$b[]|select(.==$id)]|length)>2)]|length)==0 and ([.pages[].balloons[]?|select((.panel_id|type)!="string"
    or (.lettering|type)!="string" or ((.lettering|test("\\*\\*[^*[:space:]][^*]*\\*\\*"))|not))]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R3/draft.json
    '([$draft[0].panels[]|.panel_id as $p|.balloons[]|[$p,.text]]|sort)==([.pages[].balloons[]?|[.panel_id,(.lettering|gsub("\\*\\*";""))]]|sort)' plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json
    && test $(git hash-object plans/context/units/unit-06/TRANSCRIPT_LOCKED.md) = 63f7522fd7cef2b69067ade0ec4d5b542379b90c && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R3/draft.json
    --transcript plans/context/units/unit-06/TRANSCRIPT_LOCKED.md && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R3/draft.json '([.pages[].axis_labels[]?|{panel_id,labels}]|sort_by(.panel_id))==([$draft[0].panels[]|{panel_id,labels:(.axis_labels//[])}]|sort_by(.panel_id))'
    plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-SEG-IMAGE-U6S1-noema-R4-R-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-SEG-IMAGE-U6S1-noema-R4-R-submit.md --instance PDF-SEG-IMAGE-U6S1-noema-R4-R --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-IMAGE-U6S1-noema-R4-R
type_version: 11
lifecycle: DONE
held_on: ''
objective: 'PDF-SEG-IMAGE test round 4 redo varied segment U6S1 v11: place panels P1-P2 and letter balloons from DONE PDF-SEG-DRAFT-U6S1-ravi-R3 draft + DONE canonical panel images (P1 ravi R1, P2 ravi
  PROD), same canonical input both sides; redo of BLOCKED v10 R4 (axis_labels null vs []), v11 coalesces absent axis_labels to []; noema side minted queueR196 one commit both sides'
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U6S1-ravi-R3/draft.json
  sha: 61de305f0d5a3aedca7fb9f20cfd0bc1803255a0
- path: plans/job_instances/PDF-PANEL-IMAGE-U6S1P1-ravi-R1/P1.png
  sha: 8727d12f5c46dbcfcdca2423d0bdda12535b2090
- path: plans/job_instances/PDF-PANEL-IMAGE-U6S1P2-ravi-PROD/P2.png
  sha: e4a7f35338bf0e37f8fe2e342f78b944b41a337e
- path: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
  sha: 63f7522fd7cef2b69067ade0ec4d5b542379b90c
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-06
  segment: S1
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R.md
- plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json
- plans/hq/inbox_noema/PDF-SEG-IMAGE-U6S1-noema-R4-R-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json
depends_on_instances:
- PDF-SEG-DRAFT-U6S1-ravi-R3
- PDF-PANEL-IMAGE-U6S1P1-ravi-R1
- PDF-PANEL-IMAGE-U6S1P2-ravi-PROD
parent_instance: ''
redo_of: PDF-SEG-IMAGE-U6S1-noema-R4
deadline: ''
claimed_by: Forward-0548
claimed_at: '2026-12-16T10:51:50+00:00'
done_at: '2026-12-16T10:53:00+00:00'
own_minutes: 1.2
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: noema
priority: 10
history:
- 2026-12-16T10:01:26+00:00 PLANNED->PENDING minted
- 2026-12-16T10:01:41+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T10:00:17+00:00 PLANNED->PENDING minted
- 2026-12-16T10:00:20+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T10:51:50+00:00 CLAIMABLE->CLAIMED by Forward-0548
- 2026-12-16T10:53:00+00:00 CLAIMED->RUNNING
- 2026-12-16T10:53:00+00:00 RUNNING->SUBMITTED output /home/hatch/workspace/forward-20261216-0548/repo/section-zero/jobs/plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json
- 2026-12-16T11:00:20+00:00 SUBMITTED->IN_REVIEW by ravi-main
- 2026-12-16T11:00:20+00:00 IN_REVIEW->DONE
kill_at: '2026-12-16T11:11:50+00:00'
skill_path: plans/job_types/_skills/PDF-SEG-IMAGE.skill.md
skill_sha: f563cd7b84114e4a327b15e26fa8437e5890d9cfe518c8d118b227e96dd22b61
seal_output: /home/hatch/workspace/forward-20261216-0548/repo/section-zero/jobs/plans/job_instances/PDF-SEG-IMAGE-U6S1-noema-R4-R/pages.json
reviewed_at: '2026-12-16T11:00:20+00:00'
review_wait_minutes: 7.3
review:
  by: ravi-main
  verdict: 'yes'
  evidence: 'cross-review 0557: deliverable checks rerun 4/4 exit 0; pages.json diff vs ravi R4-R = one lettering bold choice only (home+patrol vs home) [L:type-body] minor, bold-word rule unspecified;
    panels P1,P2 placed once in order, balloons verbatim, axis_labels []'
  at: '2026-12-16T11:00:20+00:00'
---
# PDF-SEG-IMAGE — Place panels and letter balloons
## 1. Start
Place panels and letter balloons. Ready when: PDF-PANEL-IMAGE instances DONE for every draft panel and PDF-SEG-DRAFT DONE (draft_file). Mint fills panel_ids/image_files/provenance_files in draft panels[] order from those instances; image_min_w/h/std fills from injected V8/V10, STOP if missing. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise. (~1 min)
2. Place panels in panel_ids order (panel_ids unique, mint STOP on duplicates), panels_per_page from injected V7 standard STOP if missing; pages file carries segment, panel_ids, panel_count for the PDF-ASSEMBLE sum and panel_images[] in panel_ids order, each entry {panel_id, image_file, provenance_file, prompt_sha, image_sha} copied from the mint fills (image_files/provenance_files are identity fills, frozen after claim) with prompt_sha the sha256 of that panel's draft prompt_file and image_sha the sha256 of the placed image_file bytes, both also present as prompt_sha:/image_sha: lines in its provenance record (PDF-PANEL-IMAGE v8 producer record; a swapped p1/p2 image under correct provenance refuses, r9-1); duplicate image/provenance files refuse; lettering is exactly the draft_file balloons + axis_labels for each panel with **bold** keyword markup added and no words changed, on the page its panel sits on, at most two balloons per panel (V5); axis labels lettered from the draft per-panel axis_labels exactly, recorded in pages axis_labels[] {panel_id,labels} for every panel (empty list when the draft list is empty or the axis_labels key is absent — a pre-axis_labels draft means no labels, never null; watchdog0453, Forward-0451 BLOCKED on exactly this), never invented or dropped at lettering (r13-1 broken consumer edge); a panel with no draft balloons is listed in silent_panel_ids, never both, no balloon for an unknown panel, balloons never cover picture (reviewer-judged, stated honestly). (~4 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted scrambled order, duplicate panel_ids fill, over-full/empty page, one balloon for five panels, unknown-panel balloon, balloon on a page its panel is not on, silent-and-lettered panel, three balloons on one panel, lettering without bold keyword or bold whitespace-only ** **, all-silent page omitting balloons key passes cleanly (not jq exit 5), balloon without panel_id and empty note refuse; orphan p99 panel not in draft, image below image_min_px, flat image, missing provenance key, p1 image+provenance duplicated for p1,p2, swapped image_files/provenance_files vs panel_images labels, prompt_sha not matching the panel's draft prompt_file or absent from its provenance record, image_sha missing, not matching the placed image bytes, or absent from its provenance record (swapped images under correct provenance, r9-1), pages file with no panel_images image reference (r8-1), invented lettering not in draft balloons, draft balloon dropped, axis label invented/dropped/reassigned vs draft axis_labels, draft panel without axis_labels key with pages labels [] passes (null normalized, v11), pages labels null refuses, transcript bytes != transcript_sha, pages segment/panel_count mismatch all refuse (r7 edges).
2. Place panels in panel_ids order (panel_ids unique, mint STOP on duplicates), panels_per_page from injected V7 standard STOP if missing; pages file carries segment, panel_ids, panel_count for the PDF-ASSEMBLE sum and panel_images[] in panel_ids order, each entry {panel_id, image_file, provenance_file, prompt_sha, image_sha} copied from the mint fills (image_files/provenance_files are identity fills, frozen after claim) with prompt_sha the sha256 of that panel's draft prompt_file and image_sha the sha256 of the placed image_file bytes, both also present as prompt_sha:/image_sha: lines in its provenance record (PDF-PANEL-IMAGE v8 producer record; a swapped p1/p2 image under correct provenance refuses, r9-1); duplicate image/provenance files refuse; lettering is exactly the draft_file balloons + axis_labels for each panel with **bold** keyword markup added and no words changed, on the page its panel sits on, at most two balloons per panel (V5); axis labels lettered from the draft per-panel axis_labels exactly, recorded in pages axis_labels[] {panel_id,labels} for every panel (empty list when the draft list is empty or the key is absent (pre-axis_labels drafts, queueR196: U6S1 draft panels carry no axis_labels key and both R4 sides BLOCKED on null vs []; absent means none lettered, never invented)), never invented or dropped at lettering (r13-1 broken consumer edge); a panel with no draft balloons is listed in silent_panel_ids, never both, no balloon for an unknown panel, balloons never cover picture (reviewer-judged, stated honestly). (~4 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted scrambled order, duplicate panel_ids fill, over-full/empty page, one balloon for five panels, unknown-panel balloon, balloon on a page its panel is not on, silent-and-lettered panel, three balloons on one panel, lettering without bold keyword or bold whitespace-only ** **, all-silent page omitting balloons key passes cleanly (not jq exit 5), balloon without panel_id and empty note refuse; orphan p99 panel not in draft, image below image_min_px, flat image, missing provenance key, p1 image+provenance duplicated for p1,p2, swapped image_files/provenance_files vs panel_images labels, prompt_sha not matching the panel's draft prompt_file or absent from its provenance record, image_sha missing, not matching the placed image bytes, or absent from its provenance record (swapped images under correct provenance, r9-1), pages file with no panel_images image reference (r8-1), invented lettering not in draft balloons, draft balloon dropped, axis label invented/dropped/reassigned vs draft axis_labels, transcript bytes != transcript_sha, pages segment/panel_count mismatch all refuse (r7 edges).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-SEG-IMAGE@v11 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
