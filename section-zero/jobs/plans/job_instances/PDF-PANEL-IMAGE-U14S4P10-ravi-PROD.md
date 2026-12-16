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
  path: plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.png
  check: python3 plans/core/jobs/asset_checks.py dims plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.png --min-w 1920 --min-h 1080 && python3 plans/core/jobs/asset_checks.py content plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.png
    --min-std 12 && python3 plans/core/jobs/asset_checks.py still-ext plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.png
- kind: provenance
  path: plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.provenance.txt
  check: jq -e --arg pid P10 --arg bf plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/briefs/P10.txt --arg pf plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/briefs/P10.prompt.txt '([.panels[]|select(.panel_id==$pid)]|length)==1
    and ([.panels[]|select(.panel_id==$pid)][0]|.brief_file==$bf and .prompt_file==$pf)' plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/draft.json && python3 plans/core/jobs/asset_checks.py record-sha-full
    plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.provenance.txt prompt_sha plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/briefs/P10.prompt.txt && python3 plans/core/jobs/asset_checks.py
    record-sha-full plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.provenance.txt image_sha plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.png && python3 plans/core/jobs/asset_checks.py
    provenance plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.provenance.txt --require prompt,model,seed_or_id,plan_row,cite && awk -v t='plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/briefs/P10.prompt.txt'
    '{for(i=1;i<=NF;i++) if($i==t) f=1} END{exit !f}' plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/briefs/P10.txt && awk -v t='P10' '{for(i=1;i<=NF;i++) if($i==t) f=1} END{exit !f}' plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/briefs/P10.txt
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD-submit.md --instance PDF-PANEL-IMAGE-U14S4P10-ravi-PROD --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-PANEL-IMAGE-U14S4P10-ravi-PROD
type_version: 8
lifecycle: DONE
held_on: ''
objective: PANEL-IMAGE production panel P10 image for Unit 14 S4 from DONE PDF-SEG-DRAFT-U14S4-ravi-PROD draft; graduated type, mint-ahead tldr0944 (D24 depth, ravi claimable drained to 0 as lanes finished
  U10 panels); collage wording fixed upstream single full-frame before mint; CLAIMABLE lane pick, not a star round; not shown to Hadi before Unit 6 stamped
source:
- path: plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/draft.json
  sha: aaee99ef1e4228d337da775016439b173a69547a
- path: plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/briefs/P10.txt
  sha: b451fc631bc527aba1165a10c80b2a6a5647e2de
- path: plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/briefs/P10.prompt.txt
  sha: 66d667f02ec65fe82bd9138e441bd81fc322fb0a
- path: plans/context/STANDARDS.draft.json
  sha: 2e285a0f2d3d5ce45ca0fdd72d6e00ac5bbfefdc
scope:
  video: section-zero
  unit: unit-14
  segment: S4
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD.md
- plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.png
- plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.provenance.txt
- plans/hq/inbox_ravi/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD-submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEG-DRAFT-U14S4-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Context-0956
claimed_at: '2026-12-16T15:00:06+00:00'
done_at: '2026-12-16T15:02:34+00:00'
own_minutes: 2.5
attempts: 0
writer: Ravi
reviewer_writer: Ravi
side: ravi
run_kind: production
priority: 64
image_file: plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.png
provenance_file: plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.provenance.txt
draft_file: plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/draft.json
prompt_file: plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/briefs/P10.prompt.txt
brief_file: plans/job_instances/PDF-SEG-DRAFT-U14S4-ravi-PROD/briefs/P10.txt
panel_id: P10
width: 1920
height: 1080
std_min: 12
lead_inbox: inbox_ravi
history:
- 2026-12-16T14:47:33+00:00 PLANNED->PENDING minted
- 2026-12-16T14:47:41+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T15:00:06+00:00 CLAIMABLE->CLAIMED by Context-0956
- 2026-12-16T15:02:34+00:00 CLAIMED->RUNNING
- 2026-12-16T15:02:34+00:00 RUNNING->SUBMITTED output /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.png
- 2026-12-16T15:05:53+00:00 SUBMITTED->IN_REVIEW by noema-queueR250
- 2026-12-16T15:05:53+00:00 IN_REVIEW->DONE
kill_at: '2026-12-16T15:10:06+00:00'
skill_path: plans/job_types/_skills/PDF-PANEL-IMAGE.skill.md
skill_sha: 46c73644e4130455baec6e74b14395e530f1774b41d9a79d43edfd56fd38b9d8
seal_output: /home/hatch/workspace/section-zero/polish/plans/job_instances/PDF-PANEL-IMAGE-U14S4P10-ravi-PROD/P10.png
reviewed_at: '2026-12-16T15:05:53+00:00'
review_wait_minutes: 3.3
review:
  by: noema-queueR250
  verdict: 'yes'
  evidence: 'checks verbatim 3/3 exit 0; provenance prompt/image sha bound; pixels sample 5 claims 0 wrong: plain wooden table lower frame, small shallow tray centre glowing warmly within, soft light pooling
    on tabletop, workshop in quiet shadow behind, no readable marks'
  at: '2026-12-16T15:05:53+00:00'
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
