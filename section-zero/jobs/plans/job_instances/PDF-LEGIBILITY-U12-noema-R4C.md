---
type_id: PDF-LEGIBILITY
title: Legibility proof phone size
group: pdf
subgroup: review
version: 12
status: draft-for-review
kind: atomic
children: []
owner: lane
role: reviewer
default_lane: reviewer
ready_when: 'anchor mode (v12, r-1079): approved anchor PDF pinned by its approval record (STAMPS/APPROVED sha) with mint-written record_file carrying that pdf_sha pin and panel_ids minted page-qualified
  anchor-p<page>, no producer instance needed; OR depends_on PDF-ASSEMBLE instance DONE at sha (its record_file pdf_sha pin is read by the pdf_binding check, v7 r7-1) AND PDF-SEG-IMAGE pages_files DONE
  at shas (panel_ids producer, segment-qualified); reader is not maker (chain_makers/maker_run fill refuses match at claim)'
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
- 'anchor mode: approved PDF + approval-record sha pin + mint-written record_file (pdf_sha) + anchor-p<page> panel_ids (v12)'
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
- min_caption_px
- expected_pages
- banned_fonts
compartment: unit
info_flow: transcript->PDF
deliverables:
- kind: checklist
  path: plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/checklist.json
  check: jq -e --arg sha 30c767fc778bbb7b2a51eb43d44d38de367c4fe5b2ace41176ca436c642f00e4 --argjson ids '["S1:P1","S1:P2","S1:P3","S2:P4","S2:P5","S2:P6","S3:P7","S3:P8","S3:P9","S4:P10","S5:P11","S5:P12","S6:P13","S6:P14","S7:P15","S7:P16"]'
    --arg maker TestB-0854 --argjson rules '["V5","V7","V20","V22","V23","T2","T3"]' --argjson fixids '["PDF-SEG-IMAGE","PDF-PANEL-IMAGE","PDF-SEG-DRAFT","PDF-ASSEMBLE"]' --argjson chain '["Production-0814","TestB-0815","Context-0835","Production-0820","Production-0835","Context-0818","TestB-0838","TestB-0854"]'
    --argjson minpx 36 --argjson banned '["Helvetica"]' '.render_width_px as $rw | .measure_method as $mm | ($mm=="text-operators" or $mm=="render-cap-height") and ([.panels[]|select((.lettering_font=="raster-hand-lettered")
    != ($mm=="render-cap-height"))]|length==0) and .pdf_sha==$sha and (.reader_run|type=="string" and length>0) and .reader_run!=$maker and (.reader_run as $rr|(($chain|index($rr))==null)) and ($ids|length)>0
    and ($ids|unique|length)==($ids|length) and ([.panels[].panel_id]|sort)==($ids|sort) and (.render_width_px|type=="number" and .>=360 and .<=430) and ([.panels[]|select(.verdict!="pass" and .verdict!="fail")]|length==0)
    and ([.panels[]|select((.rule|type)!="string" or (.rule as $r|($rules|index($r))==null))]|length==0) and ([.panels[]|select(.verdict=="fail")|select((.fix_type|type)!="string" or (.fix_type as $f|($fixids|index($f))==null))]|length==0)
    and ([.panels[]|select(has("caption_px")|not)]|length==0) and ([.panels[]|select(.caption_px!=null and ((.caption_px|type)!="number" or .caption_px<0))]|length==0) and ([.panels[]|select(.verdict=="pass")|select((.caption_px|type)!="number"
    or (.caption_px*1080/$rw)<$minpx)]|length==0) and ([.panels[]|select(.verdict=="pass")|select((.lettering_font|type)!="string" or (.lettering_font as $f|($banned|index($f))!=null))]|length==0)' plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/checklist.json
- kind: pdf_binding
  path: plans/job_instances/PDF-ASSEMBLE-U12-ravi-R1/unit-12.pdf
  check: test "$(sha256sum plans/job_instances/PDF-ASSEMBLE-U12-ravi-R1/unit-12.pdf | cut -d' ' -f1)" = "30c767fc778bbb7b2a51eb43d44d38de367c4fe5b2ace41176ca436c642f00e4" && python3 plans/core/jobs/asset_checks.py
    record-sha-full plans/job_instances/PDF-ASSEMBLE-U12-ravi-R1/record.txt pdf_sha plans/job_instances/PDF-ASSEMBLE-U12-ravi-R1/unit-12.pdf
- kind: render_width
  path: plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/render-1.png
  check: python3 -c "import struct,sys; d=open('plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/render-1.png','rb').read(24); assert d[:8]==bytes([137,80,78,71,13,10,26,10]); w=struct.unpack('>I',d[16:20])[0];
    assert 360<=w<=430, w; print(w)"
- kind: render_set
  path: plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/render
  check: python3 -c "import glob,struct; fs=sorted(glob.glob('plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/render-*.png')); assert len(fs)==5, len(fs); ws=[struct.unpack('>I',open(f,'rb').read(24)[16:20])[0]
    for f in fs]; assert all(360<=w<=430 for w in ws), ws; print(len(fs),ws)"
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-LEGIBILITY-U12-noema-R4C-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-LEGIBILITY-U12-noema-R4C-submit.md --instance PDF-LEGIBILITY-U12-noema-R4C --keys result,fail_count,verdict && python3
    -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/checklist.json')); n=open('plans/hq/inbox_noema/PDF-LEGIBILITY-U12-noema-R4C-submit.md').read(); f=sum(1 for
    p in c['panels'] if p['verdict']=='fail'); m=dict(re.findall(r'^(fail_count|verdict):\s*(\S+)\s*$',n,re.M)); sys.exit(0 if m.get('fail_count')==str(f) and m.get('verdict')==('fail' if f else 'pass')
    else 1)"
git_schema: {}
ab_role: none
ab_existing: replace
written_by: Noema
instance_id: PDF-LEGIBILITY-U12-noema-R4C
type_version: 12
lifecycle: INVALIDATED
held_on: superseded v12 (type at v14); parked queueR305 per r-1230 agreement, drain v13/v14 pairs first
objective: 'LEGIBILITY test on unit-12 assembled PDF at v12 (supersedes PDF-LEGIBILITY-U12-noema-R4B v11 CLAIMABLE, invalidated watchdog1308: v11 checklist has no measure_method, so a raster/anchor PDF
  cannot be judged and the method claim is unbound, r-1079); min_caption_px 36 raw 1080p pin normalised in check, source = STANDARDS.draft.json V22 label_min_px proposed (not Hadi-stamped, named per v12
  step 1); banned_fonts [Helvetica]; same source/panel_ids/rule_ids/fix_type_ids/chain_makers as PDF-LEGIBILITY-U12-noema-R4B; every page render in target_files and /measure_method in may_create_paths (v11
  mint carried render-1 only); ravi v12 copy copies these pins exactly; CLAIMABLE lane pick, no hand run'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U12-ravi-R1/unit-12.pdf
  sha: 64288c9a6585c78c684ec778630d2371d8ff07d8
- path: plans/job_instances/PDF-ASSEMBLE-U12-ravi-R1/record.txt
  sha: 85fa04d73a339aeee658f2926b9bff5d728996a3
- path: plans/job_instances/PDF-SEG-IMAGE-U12S1-ravi-PROD/pages.json
  sha: 58dbcc31136761224d8f1a68df11d976d4cabded
- path: plans/job_instances/PDF-SEG-IMAGE-U12S2-ravi-PROD/pages.json
  sha: 374d870aabe6446dda46024dc778d2afc5e43086
- path: plans/job_instances/PDF-SEG-IMAGE-U12S3-ravi-PROD/pages.json
  sha: 253d78a4c6ece0d62dcf0a4a1d5998b4fb6f15a3
- path: plans/job_instances/PDF-SEG-IMAGE-U12S4-ravi-PROD/pages.json
  sha: 86202867640027a0953d972f823aa9dd5c559bf3
- path: plans/job_instances/PDF-SEG-IMAGE-U12S5-ravi-PROD/pages.json
  sha: 1fa7bbc6108bc50feff220f336b4469b3e6b0fc8
- path: plans/job_instances/PDF-SEG-IMAGE-U12S6-ravi-PROD/pages.json
  sha: 52fc77e5784c5f0244e3493a6ba7b746bbdf1f00
- path: plans/job_instances/PDF-SEG-IMAGE-U12S7-ravi-PROD/pages.json
  sha: 5d70bd6b5ec693dc5c33446e4074aa7706f20048
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-12
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C.md
- plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/checklist.json
- plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/render-1.png
- plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/render-2.png
- plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/render-3.png
- plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/render-4.png
- plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/render-5.png
- plans/hq/inbox_noema/PDF-LEGIBILITY-U12-noema-R4C-submit.md
target_paths: []
may_create_paths:
- /measure_method
- /pdf_sha
- /reader_run
- /render_width_px
- /panels
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
done_at: ''
own_minutes: ''
attempts: 1
writer: Noema
reviewer_writer: Ravi
checklist_file: plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/checklist.json
pdf_file: plans/job_instances/PDF-ASSEMBLE-U12-ravi-R1/unit-12.pdf
pdf_sha256: 30c767fc778bbb7b2a51eb43d44d38de367c4fe5b2ace41176ca436c642f00e4
record_file: plans/job_instances/PDF-ASSEMBLE-U12-ravi-R1/record.txt
panel_ids:
- S1:P1
- S1:P2
- S1:P3
- S2:P4
- S2:P5
- S2:P6
- S3:P7
- S3:P8
- S3:P9
- S4:P10
- S5:P11
- S5:P12
- S6:P13
- S6:P14
- S7:P15
- S7:P16
maker_run: TestB-0854
chain_makers:
- Production-0814
- TestB-0815
- Context-0835
- Production-0820
- Production-0835
- Context-0818
- TestB-0838
- TestB-0854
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
render_prefix: plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/render
render_file: plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/render-1.png
lead_inbox: inbox_noema
min_caption_px: 36
expected_pages: 5
banned_fonts:
- Helvetica
priority: 10
side: noema
run_kind: test
input_sha: 46bae4afc39a9fe07e3376e77937972be7cf60b2
history:
- 2026-12-16T18:12:19+00:00 PLANNED->PENDING minted
- 2026-12-16T18:12:30+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T18:18:37+00:00 CLAIMABLE->CLAIMED by Forward-1315
- '2026-12-16T18:21:29+00:00 CLAIMED->BLOCKED step seal: jobs.py seal refused deliverable absent plans/job_instances/PDF-LEGIBILITY-U12-noema-R4C/render (render_set path is render prefix, renders render-1..5.png
  present, deliverable checks 5/5 exit 0); checklist verdict fail 16/16 V22 caption_px 4.63 at 390 Helvetica banned written; fix type fm render_set path or engine prefix presence, then reactivate'
- '2026-12-16T18:36:28+00:00 BLOCKED->CLAIMABLE attempt 1: engine seal prefix-presence fix landed tldr1313 (render-1..5.png present, checks 5/5 per Forward-1315 submit note); reseal only, never re-read
  panels'
- '2026-12-17T06:46:15+00:00 HELD->INVALIDATED MINTCRIT pass1 (Hadi 01:30 create-criticize-update): type v12 superseded by v16 (V22/V43 split); ravi copy DONE at old version, pair cannot form a current-version
  star'
held_since: '2026-12-16T18:21:29+00:00'
attempt_history:
- id: PDF-LEGIBILITY-U12-noema-R4C
  by: Forward-1315
  at: '2026-12-16T18:36:28+00:00'
  verdict: killed/reactivated
  cause: engine seal prefix-presence fix landed tldr1313 (render-1..5.png present, checks 5/5 per Forward-1315 submit note); reseal only, never re-read panels
changes:
- engine seal prefix-presence fix landed tldr1313 (render-1..5.png present, checks 5/5 per Forward-1315 submit note); reseal only, never re-read panels
claimed_by: ''
claimed_at: ''
kill_at: ''
chain_strikes: 0
---
# PDF-LEGIBILITY — Legibility proof phone size
## 1. Start
Legibility proof phone size. Ready when: PDF-ASSEMBLE. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise; claim compares claiming run id against maker_run/chain_makers and refuses a match (reader is never the maker). rule_ids minted from the injected standards ids (e.g. T1/V5/V7 shape), never free text; fix_type_ids minted from the catalog types a legibility fail can route to (e.g. PDF-SEG-IMAGE), never free text; chain_makers minted as maker_run of the PDF-ASSEMBLE instance plus maker_runs of the PDF-SEG-IMAGE instances whose panels are judged; record_file minted from the PDF-ASSEMBLE instance (its pdf_sha pin; pdf_binding re-reads it, v7 r7-1: a paired swap of pdf+checklist+fill sha refuses against the producer pin); render_prefix/render_file minted and EVERY page render (<render_prefix>-<page>.png, count = expected_pages minted from the ASSEMBLE record) in target_files so render width and panel verdicts are sampled from named artifacts, not self-reported (v10 queueR273: R1/R2 seals carried only render-1 = score page, panel verdicts rested on unlanded renders); min_caption_px minted by the lead as the standards V22 label_min_px value RAW (px at 1080p, 36 in STANDARDS.draft.json proposed), same pin both round sides (score-pin shape, ASSEMBLE v11); the checklist check normalises measured caption_px to 1080p (caption_px*1080/render_width_px) before comparing, so the pin is never pre-scaled by hand and either side may render at any phone width 360-430 (v11 queueR275, r-1077 scale flaw: v10 left the 1080p-to-phone conversion to the minting lead, a judgement call inside a deterministic check). A mint whose injected standards carry no numeric V22 STOPs naming that gap instead of inventing a threshold in the type. Anchor mode (v12, r-1079 calibration): mint writes record_file {pdf_sha: <approval-record pin>} so pdf_binding binds unchanged, panel_ids = anchor-p<page> for every page, maker_run = approved-anchor, chain_makers = [], expected_pages = anchor page count; min_caption_px source named in objective (standards V22 proposed, or anchor-derived smallest approved balloon cap height at 1080p once measured and put to Hadi) — an anchor round minted before that derivation is a measurement round, its verdict binds the measurement, never a quality pass/fail of the approved unit. (~1 min)
2. Render pages at phone size with pdftoppm (poppler) `pdftoppm -png -scale-to-x <render_width_px> -scale-to-y -1 <pdf_file> <render_prefix>` and read the renders; balloon coverage; contrast. Checklist schema: {pdf_sha, reader_run, render_width_px: actual PNG width rendered at (360-430, machine-checked from <render_file> PNG header in target_files), panels:[{panel_id, verdict: pass|fail, rule: one of minted rule_ids cited, fix_type: one of minted fix_type_ids, required on fail, lettering_font: PDF BaseFont name of the caption lettering (pdffonts / text operators), caption_px: measured caption cap height in px at render_width_px, null only when the panel carries no caption lettering at all; measure_method (v12, r-1079): text-operators when the PDF carries a text layer (caption font size in pt x render_width_px / page width in pt, read from the PDF text operators, lettering_font = PDF BaseFont name), render-cap-height when pdffonts is empty / no text layer (approved anchors are fully raster, hand-lettered balloons on the art: lettering_font = raster-hand-lettered, caption_px = cap height in px of the smallest balloon lettering measured on the landed phone render at render_width_px, same normalisation caption_px*1080/render_width_px against min_caption_px); checklist check refuses raster-hand-lettered under text-operators and any other lettering_font under render-cap-height, so the method cannot be claimed without the font shape that proves it}]}; verdict pass with caption_px null or caption_px normalised to 1080p (caption_px*1080/render_width_px) below minted min_caption_px, or lettering_font in minted banned_fonts (default sans, e.g. Helvetica — V5 handwritten lettering standard), refuses in the checklist check (v10 queueR273: R2 same PDF, ravi reader pass 12/12, noema reader fail 12/12 at measured ~4.8px — no numeric threshold existed anywhere, verdict was unbound judgement; r-1063 major agreed); pdf_sha is bound to the real pdf_file by the pdf_binding check, not only to the fill; pdf_sha256 fill is unquoted 64-hex (sha256 by design, renamed v9 queueR271: mint pin-form gate refuses 64-hex *_sha fills, watchdog1203; record key and checklist field stay pdf_sha), panel_ids fill is a JSON array literal, panel_id is segment-qualified. (~3 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance:`, `result:`, `fail_count: <n>` and `verdict: pass|fail` lines, fail_count/verdict machine-bound to the checklist (v7 r7-2) so the consumer mint gates on them; a fail verdict routes by the checklist fix_type and PDF-RAISE10/PDF-STAMP80 must refuse verdict fail (consumer half, Ravi types). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted verdict outside pass/fail, rule BANANA or V55 (not in minted rule_ids), fix_type BANANA or invented FOO-BAR (not in minted fix_type_ids), fail without a minted fix_type, reader_run in chain_makers, render_file PNG width outside 360-430, empty or duplicate panel_ids, empty reader_run, reader_run == maker_run, render_width_px outside phone range, pdf_sha not matching pdf_file, pass verdict with caption_px normalised to 1080p below min_caption_px (planted: 13px at width 400 = 35.1 at 1080p refuses against min 36; 14px at 400 = 37.8 passes; same caption at width 360 and 430 judges identically), pass with caption_px null, pass with banned lettering_font, measure_method outside text-operators|render-cap-height, raster-hand-lettered under text-operators, typed lettering_font under render-cap-height, panel missing caption_px, render count != expected_pages, a page render width outside 360-430 and empty note refuse; planted banana rule + empty reader + duplicate panel passed v3 exit 0; v4 regex refused real T1/V5/V7 while BANANA passed (inverted, now minted rule_ids).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-LEGIBILITY@v12 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
