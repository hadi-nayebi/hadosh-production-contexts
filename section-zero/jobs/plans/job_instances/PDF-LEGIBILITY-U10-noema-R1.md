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
  path: plans/job_instances/PDF-LEGIBILITY-U10-noema-R1/checklist.json
  check: jq -e --arg sha 6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d --argjson ids "$(cat plans/job_instances/PDF-LEGIBILITY-U10-noema-R1.files/panel_ids.txt)" --arg maker Context-1132
    --argjson rules '["V5","V7","V20","V22","V23","T2","T3"]' --argjson fixids '["PDF-SEG-IMAGE","PDF-PANEL-IMAGE","PDF-SEG-DRAFT","PDF-ASSEMBLE"]' --argjson chain '["Context-1132","TestB-0825","Context-0813","TestB-1049","Context-1050","Production-1050","TestB-1052"]'
    '.pdf_sha==$sha and (.reader_run|type=="string" and length>0) and .reader_run!=$maker and (.reader_run as $rr|(($chain|index($rr))==null)) and ($ids|length)>0 and ($ids|unique|length)==($ids|length)
    and ([.panels[].panel_id]|sort)==($ids|sort) and (.render_width_px|type=="number" and .>=360 and .<=430) and ([.panels[]|select(.verdict!="pass" and .verdict!="fail")]|length==0) and ([.panels[]|select((.rule|type)!="string"
    or (.rule as $r|($rules|index($r))==null))]|length==0) and ([.panels[]|select(.verdict=="fail")|select((.fix_type|type)!="string" or (.fix_type as $f|($fixids|index($f))==null))]|length==0)' plans/job_instances/PDF-LEGIBILITY-U10-noema-R1/checklist.json
- kind: pdf_binding
  path: plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/unit-10.pdf
  check: test "$(sha256sum plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/unit-10.pdf | cut -d' ' -f1)" = "6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d" && python3 plans/core/jobs/asset_checks.py
    record-sha-full plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/record.txt pdf_sha plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/unit-10.pdf
- kind: render_width
  path: plans/job_instances/PDF-LEGIBILITY-U10-noema-R1/render-1.png
  check: python3 -c "import struct,sys; d=open('plans/job_instances/PDF-LEGIBILITY-U10-noema-R1/render-1.png','rb').read(24); assert d[:8]==bytes([137,80,78,71,13,10,26,10]); w=struct.unpack('>I',d[16:20])[0];
    assert 360<=w<=430, w; print(w)"
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-LEGIBILITY-U10-noema-R1-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-LEGIBILITY-U10-noema-R1-submit.md --instance PDF-LEGIBILITY-U10-noema-R1 --keys result,fail_count,verdict && python3 -c
    "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U10-noema-R1/checklist.json')); n=open('plans/hq/inbox_noema/PDF-LEGIBILITY-U10-noema-R1-submit.md').read(); f=sum(1 for p in
    c['panels'] if p['verdict']=='fail'); m=dict(re.findall(r'^(fail_count|verdict):\s*(\S+)\s*$',n,re.M)); sys.exit(0 if m.get('fail_count')==str(f) and m.get('verdict')==('fail' if f else 'pass') else
    1)"
git_schema: {}
ab_role: none
ab_existing: replace
written_by: Noema
instance_id: PDF-LEGIBILITY-U10-noema-R1
type_version: 9
lifecycle: DONE
held_on: ''
objective: 'LEGIBILITY round 1 test on Unit 10 assembled PDF (PDF-ASSEMBLE-U10-ravi-R4 DONE, 25 panels S1-S6) at v9 (pdf_sha256 fill rename, mint pin-form gate): phone-size legibility checklist bound to
  record pdf_sha; D26 second test slot (r-1053/r-1054, n-2184 view: LEGIBILITY ready today, SCENE/BEAT producerless); ravi side copies these canonical pins exactly; CLAIMABLE for lane pick, no hand run;
  minted queueR271'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/unit-10.pdf
  sha: 6964f6bc3a02dbb2dd2253364883364695542eac
- path: plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/record.txt
  sha: 7125ffa9c27ed9bcd1d7ec598819c578b196116d
- path: plans/job_instances/PDF-SEG-IMAGE-U10S1-ravi-PROD/pages.json
  sha: 67367eb6e7f97353a391cc8d901d1816883af0d2
- path: plans/job_instances/PDF-SEG-IMAGE-U10S2-ravi-PROD/pages.json
  sha: e3cd8e93f9dc64de92fc31dcb932ca35348030eb
- path: plans/job_instances/PDF-SEG-IMAGE-U10S3-ravi-PROD/pages.json
  sha: e1a77c7f7d7a631bae03d9f7c2d3a5aba05be325
- path: plans/job_instances/PDF-SEG-IMAGE-U10S4-ravi-PROD/pages.json
  sha: ce0d0669c184b3e026890436efa8c1abbd46e662
- path: plans/job_instances/PDF-SEG-IMAGE-U10S5-ravi-PROD/pages.json
  sha: d8fcf85dbaf9c96367c44643e265adfaf60d4bea
- path: plans/job_instances/PDF-SEG-IMAGE-U10S6-ravi-PROD/pages.json
  sha: ba64f7113cde4a9fa7f414b9ae8b0d3a5fbffb66
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-10
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R1.md
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R1/checklist.json
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R1/render-1.png
- plans/hq/inbox_noema/PDF-LEGIBILITY-U10-noema-R1-submit.md
target_paths: []
may_create_paths:
- /pdf_sha
- /reader_run
- /render_width_px
- /panels
depends_on_instances:
- PDF-ASSEMBLE-U10-ravi-R4
parent_instance: ''
redo_of: ''
deadline: ''
done_at: '2026-12-16T18:15:06+00:00'
own_minutes: 2.1
attempts: 1
writer: Noema
reviewer_writer: Ravi
side: noema
run_kind: test
priority: 10
checklist_file: plans/job_instances/PDF-LEGIBILITY-U10-noema-R1/checklist.json
pdf_file: plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/unit-10.pdf
record_file: plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/record.txt
panel_ids:
- S1:P1
- S1:P2
- S1:P3
- S1:P4
- S1:P5
- S2:P6
- S2:P7
- S2:P8
- S2:P9
- S2:P10
- S3:P11
- S3:P12
- S3:P13
- S3:P14
- S3:P15
- S4:P16
- S4:P17
- S4:P18
- S5:P19
- S5:P20
- S5:P21
- S5:P22
- S6:P23
- S6:P24
- S6:P25
maker_run: Context-1132
chain_makers:
- Context-1132
- TestB-0825
- Context-0813
- TestB-1049
- Context-1050
- Production-1050
- TestB-1052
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
render_prefix: plans/job_instances/PDF-LEGIBILITY-U10-noema-R1/render
render_file: plans/job_instances/PDF-LEGIBILITY-U10-noema-R1/render-1.png
lead_inbox: inbox_noema
pdf_sha256: 6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d
history:
- 2026-12-16T17:25:59+00:00 PLANNED->PENDING minted
- 2026-12-16T17:26:16+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T17:29:50+00:00 CLAIMABLE->CLAIMED by Forward-1227
- '2026-12-16T17:34:09+00:00 CLAIMED->BLOCKED step 2 deliverable 1 checklist check reads plans/job_instances/PDF-LEGIBILITY-U10-noema-R1.files/panel_ids.txt missing at sync head 7fc1dd9ca659 (only ravi
  twin .files minted); checklist+render+note sealed, checks 2-4 exit 0, check 1 exit 2; fix at mint: create .files/panel_ids.txt for noema instance or bind check to panel_ids fill, then reactivate --change
  naming that fix'
- '2026-12-16T17:37:27+00:00 BLOCKED->CLAIMABLE attempt 1: landed missing .files/panel_ids.txt (mint defect queueR271: check reads it, target_files omitted it); worker checklist/render/note already in tree,
  reseal only'
- 2026-12-16T18:12:59+00:00 CLAIMABLE->CLAIMED by Forward-1309
- 2026-12-16T18:15:06+00:00 CLAIMED->RUNNING
- 2026-12-16T18:15:06+00:00 RUNNING->SUBMITTED output /home/hatch/workspace/forward-20261216-1309/repo/section-zero/jobs/plans/job_instances/PDF-LEGIBILITY-U10-noema-R1/checklist.json
- 2026-12-16T18:45:04+00:00 SUBMITTED->IN_REVIEW by ravi-tldr1343
- 2026-12-16T18:45:04+00:00 IN_REVIEW->DONE
held_since: '2026-12-16T17:34:09+00:00'
attempt_history:
- id: PDF-LEGIBILITY-U10-noema-R1
  by: Forward-1227
  at: '2026-12-16T17:37:27+00:00'
  verdict: killed/reactivated
  cause: 'landed missing .files/panel_ids.txt (mint defect queueR271: check reads it, target_files omitted it); worker checklist/render/note already in tree, reseal only'
changes:
- 'landed missing .files/panel_ids.txt (mint defect queueR271: check reads it, target_files omitted it); worker checklist/render/note already in tree, reseal only'
claimed_by: Forward-1309
claimed_at: '2026-12-16T18:12:59+00:00'
kill_at: '2026-12-16T18:22:59+00:00'
chain_strikes: 0
seal_output: /home/hatch/workspace/forward-20261216-1309/repo/section-zero/jobs/plans/job_instances/PDF-LEGIBILITY-U10-noema-R1/checklist.json
reviewed_at: '2026-12-16T18:45:04+00:00'
review_wait_minutes: 30.0
review:
  by: ravi-tldr1343
  verdict: 'yes'
  evidence: checklist 25/25 pass V23 pdf_sha 6382ba24 matches ravi R1 same sha 25/25 pass; submit fail_count 0 verdict pass bound
  at: '2026-12-16T18:45:04+00:00'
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
