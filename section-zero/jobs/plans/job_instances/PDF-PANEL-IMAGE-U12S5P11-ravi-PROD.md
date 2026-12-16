---
type_id: PDF-PANEL-IMAGE
title: One generated panel image
group: pdf
subgroup: production
version: 8
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: depends_on PDF-SEG-DRAFT instance DONE at sha whose draft_file panels[] record for panel_id names brief_file and prompt_file; injected visual standards carry V8 image_min_px, V9 image_provenance_keys,
  V10 image_min_std (missing any = STOP at mint)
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
- PDF-SEG-DRAFT instance DONE at sha
- draft_file panels[] record for panel_id
- brief_file and prompt_file named by that record
output: panel image at V8 minimum dimensions with V10 content variance; provenance record carrying V9 keys prompt,model,seed_or_id,plan_row,cite plus prompt_sha bound to the stable-prompt file named in
  the PDF-SEG-DRAFT brief for panel_id and image_sha bound to the image_file bytes (consumer PDF-SEG-IMAGE binds placed image bytes to this record, so a swapped image cannot seal under correct provenance)
estimated_minutes: 4
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: sample 5 provenance/image claims from the record and brief (not the report); pass only if <=1/5 wrong, with evidence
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
- image_file
- provenance_file
- draft_file
- prompt_file
- brief_file
- panel_id
- width
- height
- std_min
- lead_inbox
compartment: segment
info_flow: transcript->PDF
ab_role: none
ab_existing: refuse
deliverables:
- kind: image
  path: plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.png --min-w 1920 --min-h 1080 && python3 plans/core/jobs/asset_checks.py content plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.png
    --min-std 12 && python3 plans/core/jobs/asset_checks.py still-ext plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.png
- kind: provenance
  path: plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.provenance.txt
  check: jq -e --arg pid P11 --arg bf plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/briefs/P11.txt --arg pf plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/briefs/P11.prompt.txt '([.panels[]|select(.panel_id==$pid)]|length)==1
    and ([.panels[]|select(.panel_id==$pid)][0]|.brief_file==$bf and .prompt_file==$pf)' plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/draft.json && python3 plans/core/jobs/asset_checks.py record-sha-full
    plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.provenance.txt prompt_sha plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/briefs/P11.prompt.txt && python3 plans/core/jobs/asset_checks.py
    record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.provenance.txt image_sha plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.png && python3 plans/core/jobs/asset_checks.py
    provenance plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.provenance.txt --require prompt,model,seed_or_id,plan_row,cite && awk -v t='plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/briefs/P11.prompt.txt'
    '{for(i=1;i<=NF;i++) if($i==t) f=1} END{exit !f}' plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/briefs/P11.txt && awk -v t='P11' '{for(i=1;i<=NF;i++) if($i==t) f=1} END{exit !f}' plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/briefs/P11.txt
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD-submit.md --instance PDF-PANEL-IMAGE-U12S5P11-ravi-PROD --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-PANEL-IMAGE-U12S5P11-ravi-PROD
type_version: 8
lifecycle: DONE
held_on: prompt fix landed upstream, awaiting reactivate
objective: PANEL-IMAGE production panel P11 image for Unit 12 S5 from DONE PDF-SEG-DRAFT-U12S5-ravi-PROD draft; graduated type, even-unit Ravi scope, mint-ahead tldr0744 (ravi claimable depth 2, Context
  0735/0738 picked-none); CLAIMABLE for lane pick, not a star round, no hand run
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/draft.json
  sha: 52fa5ab622f9d3dbf841785f870d9a891c2086a05cb9aab5bda9d236ffe8d8dc
- path: plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/briefs/P11.txt
  sha: 90b243576adc5f12221df75a99133331d5563bf94320040172ef4c46aa8bdd76
- path: plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/briefs/P11.prompt.txt
  sha: 871ae61c51bb4cdf013808989007d6e1f4f4cca552ab7239554f09e794d249c1
- path: plans/context/STANDARDS.draft.json
  sha: 2e94a43691abd42278a06a103fcf1276e626aacb0a5531a04cc98d22bf1617ba
scope:
  video: section-zero
  unit: unit-12
  segment: S5
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD.md
- plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.png
- plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.provenance.txt
- plans/hq/inbox_ravi/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD-submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEG-DRAFT-U12S5-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
done_at: '2026-12-16T13:12:11+00:00'
own_minutes: 2.7
attempts: 1
writer: Ravi
reviewer_writer: Ravi
side: ravi
priority: 51
run_kind: production
image_file: plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.png
provenance_file: plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.provenance.txt
draft_file: plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/draft.json
prompt_file: plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/briefs/P11.prompt.txt
brief_file: plans/job_instances/PDF-SEG-DRAFT-U12S5-ravi-PROD/briefs/P11.txt
panel_id: P11
width: 1920
height: 1080
std_min: 12
lead_inbox: inbox_ravi
history:
- 2026-12-16T12:46:45+00:00 PLANNED->PENDING minted
- 2026-12-16T12:47:01+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T12:55:08+00:00 CLAIMABLE->CLAIMED by Context-0754
- '2026-12-16T12:59:46+00:00 CLAIMED->BLOCKED step 2 prompt input: 2 verbatim generations both collage-split (gen1 inset top-left+bottom-left+control panel, gen2 left inset+bottom graphs/control panel kept
  evidence); skill collage-split seal BLOCKED route prompt upstream'
- 2026-12-16T13:04:00+00:00 BLOCKED->HELD prompt fix landed upstream, awaiting reactivate
- '2026-12-16T13:04:00+00:00 HELD->CLAIMABLE attempt 1: prompt wording comic collage -> single full-frame no sub-panels; knobs clause removed (Context 0754 F1)'
- 2026-12-16T13:09:27+00:00 CLAIMABLE->CLAIMED by Context-0805
- 2026-12-16T13:12:11+00:00 CLAIMED->RUNNING
- 2026-12-16T13:12:11+00:00 RUNNING->SUBMITTED output /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.png
- 2026-12-16T13:17:13+00:00 SUBMITTED->IN_REVIEW by noema-queueR223
- 2026-12-16T13:17:13+00:00 IN_REVIEW->DONE
held_since: '2026-12-16T13:04:00+00:00'
paused_minutes: 0.0
held_count: 1
attempt_history:
- id: PDF-PANEL-IMAGE-U12S5P11-ravi-PROD
  by: Context-0754
  at: '2026-12-16T13:04:00+00:00'
  verdict: killed/reactivated
  cause: prompt wording comic collage -> single full-frame no sub-panels; knobs clause removed (Context 0754 F1)
changes:
- prompt wording comic collage -> single full-frame no sub-panels; knobs clause removed (Context 0754 F1)
claimed_by: Context-0805
claimed_at: '2026-12-16T13:09:27+00:00'
kill_at: '2026-12-16T13:19:27+00:00'
chain_strikes: 0
skill_path: plans/job_types/_skills/PDF-PANEL-IMAGE.skill.md
skill_sha: 46c73644e4130455baec6e74b14395e530f1774b41d9a79d43edfd56fd38b9d8
seal_output: /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-PANEL-IMAGE-U12S5P11-ravi-PROD/P11.png
reviewed_at: '2026-12-16T13:17:13+00:00'
review_wait_minutes: 5.0
review:
  by: noema-queueR223
  verdict: 'yes'
  evidence: 'checks verbatim 3/3 exit 0; pixels sample 5 claims 0 wrong: sentence row inside one translucent window frame, dimmer token lines around, threads reaching back across frame, last token warm,
    dark void no text/collage'
  at: '2026-12-16T13:17:13+00:00'
---
# PDF-PANEL-IMAGE — One generated panel image
## 1. Start
Generate one panel image from brief. Ready only when PDF-SEG-DRAFT DONE at sha; otherwise HELD naming it.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise. draft_file fill is the depends_on PDF-SEG-DRAFT draft at its DONE sha; brief_file/prompt_file fills are copied at mint from its panels[] record for panel_id, never free fills (deliverable 2 re-binds them by jq, a hand-written brief at another path refuses); width/height fills are read at mint from injected V8 image_min_px and std_min from V10 image_min_std, STOP if either standard missing, never free fills (a 64x48 image with tiny fills must refuse because fills cannot be minted below the standard). (~1 min)
2. Generate one comic/collage panel for <panel_id> from the stable prompt in <prompt_file>, which must be named in <brief_file> (the PDF-SEG-DRAFT brief) as an exact whitespace token, as must <panel_id> — awk exact-token check, never substring grep (p1 must not match p10, prompt.txt must not match prompt.txt.bak), never a worker-invented prompt file; write provenance record as key: value lines carrying V9 keys prompt, model, seed_or_id, plan_row, cite plus prompt_sha: full sha256 of prompt file and image_sha: full sha256 of image_file bytes (record-sha-full bound in deliverable 2; PDF-SEG-IMAGE consumer binds placed bytes to image_sha). (~2 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted undersized (incl. tiny-fill mint refused by V8/V10 binding rule), flat/black, wrong-extension image, prompt_sha not matching prompt file, image_sha missing or not matching image_file bytes (swapped image under correct provenance), missing V9 provenance key, prompt_file/panel_id absent or only as substring of a longer token (p10, prompt.txt.bak) in brief, and empty note refuse. No asset_checks image mode exists; dims+content+still-ext are the proof.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-PANEL-IMAGE@v8 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
