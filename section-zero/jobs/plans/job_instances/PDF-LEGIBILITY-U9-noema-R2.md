---
type_id: PDF-LEGIBILITY
title: Legibility proof phone size
group: pdf
subgroup: review
version: 9
status: draft-for-review
kind: atomic
children: []
owner: lane
role: reviewer
default_lane: reviewer
ready_when: depends_on PDF-ASSEMBLE instance DONE at sha (its record_file pdf_sha pin is read by the pdf_binding check, v7 r7-1) AND PDF-SEG-IMAGE pages_files DONE at shas (panel_ids producer, segment-qualified);
  reader is not maker (chain_makers/maker_run fill refuses match at claim)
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
- PDF-ASSEMBLE instance DONE at sha + its record_file (pdf_sha pin, read in pdf_binding v7)
- PDF-SEG-IMAGE pages_files DONE at shas (panel_ids minted from pages[].panel_ids, segment-qualified)
output: 'legibility checklist naming every panel pass or fail with rule and fix type, bound to the PDF-ASSEMBLE record pdf_sha pin; submit note carries fail_count and verdict bound to the checklist for
  the consumer gate (v7 r7-2); ab_role none (v8, r8-1): never creates a variant, judges only the current PDF named by the record pdf_sha pin, and its verdict binds that pdf_sha only — a variant PDF is judged
  by its own instance minted against that variant record, never by this base verdict'
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: sample 5 claims from report; pass only if <=1/5 wrong, with evidence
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
- checklist_file
- pdf_file
- pdf_sha256
- record_file
- panel_ids
- maker_run
- chain_makers
- rule_ids
- fix_type_ids
- render_prefix
- render_file
- lead_inbox
compartment: unit
info_flow: transcript->PDF
deliverables:
- kind: checklist
  path: plans/job_instances/PDF-LEGIBILITY-U9-noema-R2/checklist.json
  check: jq -e --arg sha 80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e --argjson ids '["S1:P1","S1:P2","S1:P3","S1:P4","S2:P5","S2:P6","S2:P7","S3:P8","S3:P9","S4:P10","S4:P11","S5:P12"]'
    --arg maker TestB-1042 --argjson rules '["V5","V7","V20","V22","V23","T2","T3"]' --argjson fixids '["PDF-SEG-IMAGE","PDF-PANEL-IMAGE","PDF-SEG-DRAFT","PDF-ASSEMBLE"]' --argjson chain '["Production-0823","Production-0900","TestB-0422","TestB-0810","TestB-0823","TestB-1042"]'
    '.pdf_sha==$sha and (.reader_run|type=="string" and length>0) and .reader_run!=$maker and (.reader_run as $rr|(($chain|index($rr))==null)) and ($ids|length)>0 and ($ids|unique|length)==($ids|length)
    and ([.panels[].panel_id]|sort)==($ids|sort) and (.render_width_px|type=="number" and .>=360 and .<=430) and ([.panels[]|select(.verdict!="pass" and .verdict!="fail")]|length==0) and ([.panels[]|select((.rule|type)!="string"
    or (.rule as $r|($rules|index($r))==null))]|length==0) and ([.panels[]|select(.verdict=="fail")|select((.fix_type|type)!="string" or (.fix_type as $f|($fixids|index($f))==null))]|length==0)' plans/job_instances/PDF-LEGIBILITY-U9-noema-R2/checklist.json
- kind: pdf_binding
  path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/unit-09.pdf
  check: test "$(sha256sum plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/unit-09.pdf | cut -d' ' -f1)" = "80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e" && python3 plans/core/jobs/asset_checks.py
    record-sha-full plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/record.txt pdf_sha plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/unit-09.pdf
- kind: render_width
  path: plans/job_instances/PDF-LEGIBILITY-U9-noema-R2/render-1.png
  check: python3 -c "import struct,sys; d=open('plans/job_instances/PDF-LEGIBILITY-U9-noema-R2/render-1.png','rb').read(24); assert d[:8]==bytes([137,80,78,71,13,10,26,10]); w=struct.unpack('>I',d[16:20])[0];
    assert 360<=w<=430, w; print(w)"
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-LEGIBILITY-U9-noema-R2-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-LEGIBILITY-U9-noema-R2-submit.md --instance PDF-LEGIBILITY-U9-noema-R2 --keys result,fail_count,verdict && python3 -c "import
    json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U9-noema-R2/checklist.json')); n=open('plans/hq/inbox_noema/PDF-LEGIBILITY-U9-noema-R2-submit.md').read(); f=sum(1 for p in c['panels']
    if p['verdict']=='fail'); m=dict(re.findall(r'^(fail_count|verdict):\s*(\S+)\s*$',n,re.M)); sys.exit(0 if m.get('fail_count')==str(f) and m.get('verdict')==('fail' if f else 'pass') else 1)"
git_schema: {}
ab_role: none
ab_existing: replace
written_by: Noema
instance_id: PDF-LEGIBILITY-U9-noema-R2
type_version: 9
lifecycle: DONE
held_on: ''
objective: 'LEGIBILITY round 2 test on Unit 9 assembled PDF (PDF-ASSEMBLE-U9-ravi-R2 DONE, 12 panels) at v9: canonical pins copied exactly from PDF-LEGIBILITY-U9-ravi-R2 (source set, panel_ids, rule_ids,
  fix_type_ids, chain_makers); D27 mint-ahead same wake (r-1056); CLAIMABLE for lane pick, no hand run; minted queueR271'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/unit-09.pdf
  sha: e84955f1704c93052f8f759dd6b4ad5d4a7db2b3
- path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/record.txt
  sha: edd88029eb734636cb20454f8145f7529aa186a5
- path: plans/job_instances/PDF-SEG-IMAGE-U9S1-ravi-R3/pages.json
  sha: dc6eea620950d72f1b7613524425fe5de36dab2e
- path: plans/job_instances/PDF-SEG-IMAGE-U9S2-ravi-PROD/pages.json
  sha: 17af0a33ff2c27672b15aa701bda7a0fed81e4da
- path: plans/job_instances/PDF-SEG-IMAGE-U9S3-ravi-PROD/pages.json
  sha: e5cded569555904900d984ccd7897ce5f8e50917
- path: plans/job_instances/PDF-SEG-IMAGE-U9S4-ravi-PROD/pages.json
  sha: dadbf851dd1e97226ad039fb5c768f1ce879bc18
- path: plans/job_instances/PDF-SEG-IMAGE-U9S5-ravi-PROD/pages.json
  sha: c3dcdb71b56df5e841ca1d401314126aacf6e0d0
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-09
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-LEGIBILITY-U9-noema-R2.md
- plans/job_instances/PDF-LEGIBILITY-U9-noema-R2/checklist.json
- plans/job_instances/PDF-LEGIBILITY-U9-noema-R2/render-1.png
- plans/hq/inbox_noema/PDF-LEGIBILITY-U9-noema-R2-submit.md
target_paths: []
may_create_paths:
- /pdf_sha
- /reader_run
- /render_width_px
- /panels
depends_on_instances:
- PDF-ASSEMBLE-U9-ravi-R2
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Execute-1228
claimed_at: '2026-12-16T17:33:46+00:00'
done_at: '2026-12-16T17:36:16+00:00'
own_minutes: 2.5
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: noema
run_kind: test
priority: 10
checklist_file: plans/job_instances/PDF-LEGIBILITY-U9-noema-R2/checklist.json
pdf_file: plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/unit-09.pdf
pdf_sha256: 80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e
record_file: plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/record.txt
panel_ids:
- S1:P1
- S1:P2
- S1:P3
- S1:P4
- S2:P5
- S2:P6
- S2:P7
- S3:P8
- S3:P9
- S4:P10
- S4:P11
- S5:P12
maker_run: TestB-1042
chain_makers:
- Production-0823
- Production-0900
- TestB-0422
- TestB-0810
- TestB-0823
- TestB-1042
rule_ids:
- V5
- V7
- V20
- V22
- V23
- T2
- T3
fix_type_ids:
- PDF-SEG-IMAGE
- PDF-PANEL-IMAGE
- PDF-SEG-DRAFT
- PDF-ASSEMBLE
render_prefix: plans/job_instances/PDF-LEGIBILITY-U9-noema-R2/render
render_file: plans/job_instances/PDF-LEGIBILITY-U9-noema-R2/render-1.png
lead_inbox: inbox_noema
history:
- 2026-12-16T17:26:56+00:00 PLANNED->PENDING minted
- 2026-12-16T17:27:05+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T17:33:46+00:00 CLAIMABLE->CLAIMED by Execute-1228
- 2026-12-16T17:36:16+00:00 CLAIMED->RUNNING
- 2026-12-16T17:36:16+00:00 RUNNING->SUBMITTED output /home/hatch/workspace/lane-execute-1228/repo/section-zero/jobs/plans/job_instances/PDF-LEGIBILITY-U9-noema-R2/checklist.json
- 2026-12-16T18:11:51+00:00 SUBMITTED->IN_REVIEW by ravi-tldr1305
- 2026-12-16T18:11:51+00:00 IN_REVIEW->DONE
kill_at: '2026-12-16T17:43:46+00:00'
seal_output: /home/hatch/workspace/lane-execute-1228/repo/section-zero/jobs/plans/job_instances/PDF-LEGIBILITY-U9-noema-R2/checklist.json
reviewed_at: '2026-12-16T18:11:51+00:00'
review_wait_minutes: 35.6
review:
  by: ravi-tldr1305
  verdict: 'yes'
  evidence: 'cross-review tldr1305: 12/12 fail V22 at 400px, adjudicated correct r-1077 (ravi pass was wrong reader), divergent pair no star, v11 threshold bound'
  at: '2026-12-16T18:11:51+00:00'
---
# PDF-LEGIBILITY — Legibility proof phone size
## 1. Start
Legibility proof phone size. Ready when: PDF-ASSEMBLE. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise; claim compares claiming run id against maker_run/chain_makers and refuses a match (reader is never the maker). rule_ids minted from the injected standards ids (e.g. T1/V5/V7 shape), never free text; fix_type_ids minted from the catalog types a legibility fail can route to (e.g. PDF-SEG-IMAGE), never free text; chain_makers minted as maker_run of the PDF-ASSEMBLE instance plus maker_runs of the PDF-SEG-IMAGE instances whose panels are judged; record_file minted from the PDF-ASSEMBLE instance (its pdf_sha pin; pdf_binding re-reads it, v7 r7-1: a paired swap of pdf+checklist+fill sha refuses against the producer pin); render_prefix/render_file minted and renders in target_files so render width is sampled from a named artifact, not self-reported. (~1 min)
2. Render pages at phone size with pdftoppm (poppler) `pdftoppm -png -scale-to-x <render_width_px> -scale-to-y -1 <pdf_file> <render_prefix>` and read the renders; balloon coverage; contrast. Checklist schema: {pdf_sha, reader_run, render_width_px: actual PNG width rendered at (360-430, machine-checked from <render_file> PNG header in target_files), panels:[{panel_id, verdict: pass|fail, rule: one of minted rule_ids cited, fix_type: one of minted fix_type_ids, required on fail}]}; pdf_sha is bound to the real pdf_file by the pdf_binding check, not only to the fill; pdf_sha256 fill is unquoted 64-hex (sha256 by design, renamed v9 queueR271: mint pin-form gate refuses 64-hex *_sha fills, watchdog1203; record key and checklist field stay pdf_sha), panel_ids fill is a JSON array literal, panel_id is segment-qualified. (~3 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance:`, `result:`, `fail_count: <n>` and `verdict: pass|fail` lines, fail_count/verdict machine-bound to the checklist (v7 r7-2) so the consumer mint gates on them; a fail verdict routes by the checklist fix_type and PDF-RAISE10/PDF-STAMP80 must refuse verdict fail (consumer half, Ravi types). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted verdict outside pass/fail, rule BANANA or V55 (not in minted rule_ids), fix_type BANANA or invented FOO-BAR (not in minted fix_type_ids), fail without a minted fix_type, reader_run in chain_makers, render_file PNG width outside 360-430, empty or duplicate panel_ids, empty reader_run, reader_run == maker_run, render_width_px outside phone range, pdf_sha not matching pdf_file and empty note refuse; planted banana rule + empty reader + duplicate panel passed v3 exit 0; v4 regex refused real T1/V5/V7 while BANANA passed (inverted, now minted rule_ids).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-LEGIBILITY@v9 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
