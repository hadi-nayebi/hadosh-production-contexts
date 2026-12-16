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
  path: plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json
  check: 'jq -e --argjson ids ''["P1", "P2", "P3", "P4"]'' ''(($ids|length)>0 and (($ids|unique|length)==($ids|length)) and [.pages[].panel_ids[]]==$ids)'' plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json
    && jq -e --argjson ids ''["P1", "P2", "P3", "P4"]'' ''([.panels[].panel_id]==$ids)'' plans/job_instances/PDF-SEG-DRAFT-U14S1-ravi-PROD/draft.json && python3 -c ''import subprocess,sys; ids=["P1", "P2",
    "P3", "P4"]; imgs=["plans/job_instances/PDF-PANEL-IMAGE-U14S1P1-ravi-PROD/P1.png", "plans/job_instances/PDF-PANEL-IMAGE-U14S1P2-ravi-PROD/P2.png", "plans/job_instances/PDF-PANEL-IMAGE-U14S1P3-ravi-PROD/P3.png",
    "plans/job_instances/PDF-PANEL-IMAGE-U14S1P4-ravi-PROD/P4.png"]; provs=["plans/job_instances/PDF-PANEL-IMAGE-U14S1P1-ravi-PROD/P1.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U14S1P2-ravi-PROD/P2.provenance.txt",
    "plans/job_instances/PDF-PANEL-IMAGE-U14S1P3-ravi-PROD/P3.provenance.txt", "plans/job_instances/PDF-PANEL-IMAGE-U14S1P4-ravi-PROD/P4.provenance.txt"]; cmds=[lambda f:["python3","plans/core/jobs/asset_checks.py","dims",f,"--min-w","1920","--min-h","1080"],lambda
    f:["python3","plans/core/jobs/asset_checks.py","content",f,"--min-std","12"],lambda f:["python3","plans/core/jobs/asset_checks.py","still-ext",f]]; ok=len(ids)>0 and len(ids)==len(imgs)==len(provs)
    and all(subprocess.run(c(f)).returncode==0 for f in imgs for c in cmds) and all(subprocess.run(["python3","plans/core/jobs/asset_checks.py","provenance",f,"--require","prompt,model,seed_or_id,plan_row,cite"]).returncode==0
    for f in provs); import hashlib,json; pg=json.load(open("plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json")); dr=json.load(open("plans/job_instances/PDF-SEG-DRAFT-U14S1-ravi-PROD/draft.json"));
    pi=pg.get("panel_images",[]); ok=ok and len(set(imgs))==len(imgs) and len(set(provs))==len(provs) and [x.get("panel_id") for x in pi]==ids and [x.get("image_file") for x in pi]==imgs and [x.get("provenance_file")
    for x in pi]==provs and all(x.get("prompt_sha")==hashlib.sha256(open(dp["prompt_file"],"rb").read()).hexdigest() and ("prompt_sha: "+x["prompt_sha"]) in open(x["provenance_file"]).read() and x.get("image_sha")==hashlib.sha256(open(x["image_file"],"rb").read()).hexdigest()
    and ("image_sha: "+x["image_sha"]) in open(x["provenance_file"]).read() for x,dp in zip(pi,dr["panels"])); sys.exit(0 if ok else 1)'''
- kind: page_count
  path: plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json
  check: jq -e --argjson ppp 4 --argjson ids '["P1", "P2", "P3", "P4"]' --arg seg S1 '(.segment==$seg) and (.panel_ids==$ids) and (.panel_count==($ids|length)) and (.pages|length)==((($ids|length)+$ppp-1)/$ppp|floor)
    and ([.pages[]|select((.panel_ids|length)==0 or (.panel_ids|length)>$ppp)]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json
- kind: lettering
  path: plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json
  check: jq -e --argjson ids '["P1", "P2", "P3", "P4"]' '([.pages[].balloons[]?.panel_id]) as $b | (.silent_panel_ids//[]) as $s | ((($b|unique)+$s)|sort)==($ids|sort) and (($s|unique|length)==($s|length))
    and ([.pages[]|.panel_ids as $p|.balloons[]?|select(.panel_id as $x|($p|index($x))==null)]|length)==0 and ([$ids[]|. as $id|select(([$b[]|select(.==$id)]|length)>2)]|length)==0 and ([.pages[].balloons[]?|select((.panel_id|type)!="string"
    or (.lettering|type)!="string" or ((.lettering|test("\\*\\*[^*[:space:]][^*]*\\*\\*"))|not))]|length==0)' plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U14S1-ravi-PROD/draft.json
    '([$draft[0].panels[]|.panel_id as $p|.balloons[]|[$p,.text]]|sort)==([.pages[].balloons[]?|[.panel_id,(.lettering|gsub("\\*\\*";""))]]|sort)' plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json
    && test $(git hash-object plans/context/units/unit-14/TRANSCRIPT_LOCKED.md) = c7f202d1bdd409bf52b4c0c71abdfb293973e734 && python3 plans/core/jobs/pdf_checks.py verbatim plans/job_instances/PDF-SEG-DRAFT-U14S1-ravi-PROD/draft.json
    --transcript plans/context/units/unit-14/TRANSCRIPT_LOCKED.md && jq -e --slurpfile draft plans/job_instances/PDF-SEG-DRAFT-U14S1-ravi-PROD/draft.json '([.pages[].axis_labels[]?|{panel_id,labels}]|sort_by(.panel_id))==([$draft[0].panels[]|{panel_id,labels:(.axis_labels//[])}]|sort_by(.panel_id))'
    plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-SEG-IMAGE-U14S1-ravi-PROD-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/PDF-SEG-IMAGE-U14S1-ravi-PROD-submit.md --instance PDF-SEG-IMAGE-U14S1-ravi-PROD --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-SEG-IMAGE-U14S1-ravi-PROD
type_version: 11
lifecycle: DONE
held_on: ''
objective: 'PDF-SEG-IMAGE production unit-14 S1: place panels P1-P4 and letter balloons from DONE PDF-SEG-DRAFT-U14S1-ravi-PROD draft + DONE panel images PDF-PANEL-IMAGE-U14S1P1-ravi-PROD, PDF-PANEL-IMAGE-U14S1P2-ravi-PROD,
  PDF-PANEL-IMAGE-U14S1P3-ravi-PROD, PDF-PANEL-IMAGE-U14S1P4-ravi-PROD; graduated v11 (5/5 both sides real-path 2026-12-16), production run once, side-chat agent review; minted TLDR-0957 mint-ahead (ravi/production
  claimable depth 1, Hadi 04:10 graduated list never empty)'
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
- path: plans/context/units/unit-14/TRANSCRIPT_LOCKED.md
  sha: c7f202d1bdd409bf52b4c0c71abdfb293973e734
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-14
  segment: S1
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD.md
- plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json
- plans/hq/inbox_ravi/PDF-SEG-IMAGE-U14S1-ravi-PROD-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json
depends_on_instances:
- PDF-SEG-DRAFT-U14S1-ravi-PROD
- PDF-PANEL-IMAGE-U14S1P1-ravi-PROD
- PDF-PANEL-IMAGE-U14S1P2-ravi-PROD
- PDF-PANEL-IMAGE-U14S1P3-ravi-PROD
- PDF-PANEL-IMAGE-U14S1P4-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
done_at: '2026-12-16T15:35:32+00:00'
own_minutes: 8.3
attempts: 1
writer: Ravi
reviewer_writer: Ravi
side: ravi
priority: 20
run_kind: production
pages_file: plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json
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
lead_inbox: inbox_ravi
history:
- 2026-12-16T15:01:47+00:00 PLANNED->PENDING minted
- 2026-12-16T15:02:01+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T15:03:37+00:00 CLAIMABLE->CLAIMED by Production-0959
- '2026-12-16T15:09:01+00:00 CLAIMED->BLOCKED step 2 lettering check cannot pass: mint pinned transcript_sha 8f681c828e4e9623cea7a391f04f41616480547f plain sha1, check compares git hash-object c7f202d1bdd409bf52b4c0c71abdfb293973e734;
  pages.json evidence complete, reactivate only after mint/check sha form fixed'
- '2026-12-16T15:24:01+00:00 BLOCKED->CLAIMABLE attempt 1: queueR254: transcript_sha fill + lettering check literal corrected plain-sha1 to git blob form c7f202d1; source pins re-pinned blob form by reactivate;
  pages.json evidence already in tree, lane seals with submit note in one commit'
- 2026-12-16T15:27:16+00:00 CLAIMABLE->CLAIMED by Context-1023
- 2026-12-16T15:35:32+00:00 CLAIMED->RUNNING
- 2026-12-16T15:35:32+00:00 RUNNING->SUBMITTED output /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json
- 2026-12-16T15:40:25+00:00 SUBMITTED->IN_REVIEW by Production-agent
- 2026-12-16T15:40:25+00:00 IN_REVIEW->DONE
held_since: '2026-12-16T15:09:01+00:00'
attempt_history:
- id: PDF-SEG-IMAGE-U14S1-ravi-PROD
  by: Production-0959
  at: '2026-12-16T15:24:01+00:00'
  verdict: killed/reactivated
  cause: 'queueR254: transcript_sha fill + lettering check literal corrected plain-sha1 to git blob form c7f202d1; source pins re-pinned blob form by reactivate; pages.json evidence already in tree, lane
    seals with submit note in one commit'
changes:
- 'queueR254: transcript_sha fill + lettering check literal corrected plain-sha1 to git blob form c7f202d1; source pins re-pinned blob form by reactivate; pages.json evidence already in tree, lane seals
  with submit note in one commit'
claimed_by: Context-1023
claimed_at: '2026-12-16T15:27:16+00:00'
kill_at: '2026-12-16T15:47:16+00:00'
chain_strikes: 0
skill_path: plans/job_types/_skills/PDF-SEG-IMAGE.skill.md
skill_sha: f563cd7b84114e4a327b15e26fa8437e5890d9cfe518c8d118b227e96dd22b61
seal_output: /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-SEG-IMAGE-U14S1-ravi-PROD/pages.json
reviewed_at: '2026-12-16T15:40:25+00:00'
review_wait_minutes: 4.9
review:
  by: Production-agent
  verdict: 'yes'
  evidence: backlog review
  at: '2026-12-16T15:40:25+00:00'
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
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-SEG-IMAGE@v11 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
