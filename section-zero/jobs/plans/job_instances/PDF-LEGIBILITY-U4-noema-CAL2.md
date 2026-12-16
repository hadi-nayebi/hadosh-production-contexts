---
type_id: PDF-LEGIBILITY
title: Legibility proof phone size
group: pdf
subgroup: review
version: 13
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
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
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
  path: plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/checklist.json
  check: jq -e --arg sha f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044 --argjson ids "$(cat plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2.files/panel_ids.txt)" --arg maker approved-anchor
    --argjson rules '["V5","V7","V20","V22","V23","T2","T3"]' --argjson fixids '["PDF-SEG-IMAGE","PDF-PANEL-IMAGE","PDF-SEG-DRAFT","PDF-ASSEMBLE"]' --argjson chain '[]' --argjson minpx 36 --argjson banned
    '["Helvetica","Helvetica-Bold","DejaVuSans","Arial","LiberationSans"]' '.render_width_px as $rw | .measure_method as $mm | ($mm=="text-operators" or $mm=="render-cap-height") and ([.panels[]|select((.lettering_font=="raster-hand-lettered")
    != ($mm=="render-cap-height"))]|length==0) and .pdf_sha==$sha and (.reader_run|type=="string" and length>0) and .reader_run!=$maker and (.reader_run as $rr|(($chain|index($rr))==null)) and ($ids|length)>0
    and ($ids|unique|length)==($ids|length) and ([.panels[].panel_id]|sort)==($ids|sort) and (.render_width_px|type=="number" and .>=360 and .<=430) and ([.panels[]|select(.verdict!="pass" and .verdict!="fail")]|length==0)
    and ([.panels[]|select((.rule|type)!="string" or (.rule as $r|($rules|index($r))==null))]|length==0) and ([.panels[]|select(.verdict=="fail")|select((.fix_type|type)!="string" or (.fix_type as $f|($fixids|index($f))==null))]|length==0)
    and ([.panels[]|select(has("caption_px")|not)]|length==0) and ([.panels[]|select(.caption_px!=null and ((.caption_px|type)!="number" or .caption_px<0))]|length==0) and ([.panels[]|select(.verdict=="pass")|select((.caption_px|type)!="number"
    or (.caption_px*1080/$rw)<$minpx)]|length==0) and ([.panels[]|select(.verdict=="pass")|select((.lettering_font|type)!="string" or (.lettering_font as $f|($banned|index($f))!=null))]|length==0)' plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/checklist.json
- kind: pdf_binding
  path: plans/context/units/unit-04-APPROVED-v7.pdf
  check: test "$(sha256sum plans/context/units/unit-04-APPROVED-v7.pdf | cut -d' ' -f1)" = "f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044" && python3 plans/core/jobs/asset_checks.py record-sha-full
    plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/anchor-record.txt pdf_sha plans/context/units/unit-04-APPROVED-v7.pdf
- kind: render_width
  path: plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-01.png
  check: python3 -c "import struct,json; d=open('plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-01.png','rb').read(24); assert d[:8]==bytes([137,80,78,71,13,10,26,10]); w=struct.unpack('>I',d[16:20])[0];
    c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/checklist.json')); assert 360<=w<=430 and w==c['render_width_px'], (w,c['render_width_px']); print(w)"
- kind: render_set
  path: plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render
  check: python3 -c "import glob,struct; fs=sorted(glob.glob('plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-*.png')); assert len(fs)==29, len(fs); import json; cw=json.load(open('plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/checklist.json'))['render_width_px'];
    ws=[struct.unpack('>I',open(f,'rb').read(24)[16:20])[0] for f in fs]; assert all(w==cw for w in ws), (ws,cw); print(len(fs),ws)"
- kind: font_binding
  path: plans/context/units/unit-04-APPROVED-v7.pdf
  check: python3 -c "import subprocess,json,sys; out=subprocess.run(['pdffonts','plans/context/units/unit-04-APPROVED-v7.pdf'],capture_output=True,text=True).stdout; fonts=sorted({l.split()[0].split('+')[-1]
    for l in out.splitlines()[2:] if l.strip()}); c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/checklist.json')); mm=c['measure_method']; ok=(fonts==[]) if mm=='render-cap-height'
    else (bool(fonts) and all(p['lettering_font'] in fonts for p in c['panels'])); print(fonts,mm); sys.exit(0 if ok else 1)"
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-LEGIBILITY-U4-noema-CAL2-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-LEGIBILITY-U4-noema-CAL2-submit.md --instance PDF-LEGIBILITY-U4-noema-CAL2 --keys result,fail_count,verdict && python3
    -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/checklist.json')); n=open('plans/hq/inbox_noema/PDF-LEGIBILITY-U4-noema-CAL2-submit.md').read(); f=sum(1 for
    p in c['panels'] if p['verdict']=='fail'); m=dict(re.findall(r'^(fail_count|verdict):\s*(\S+)\s*$',n,re.M)); sys.exit(0 if m.get('fail_count')==str(f) and m.get('verdict')==('fail' if f else 'pass')
    else 1)"
git_schema: {}
ab_role: none
ab_existing: replace
written_by: Noema
instance_id: PDF-LEGIBILITY-U4-noema-CAL2
type_version: 13
lifecycle: BLOCKED
held_on: 'BLOCKED type-vs-input (Ravi-leg-1737): (1) fill says expected PASS but pinned min_caption_px 36 vs anchors'' own measured ~13.5 normalised makes every page fail by construction (V22 value is Hadi''s,
  C172 pending); (2) panel_ids anchor-p<page> include pages where a balloon detector finds no white-balloon lettering (U2 p7-16: 0 balloons), and the type names no verdict for a caption-less anchor page (caption_px null forbids pass); (3) no deterministic render-cap-height tool: hand
  measurement of 16-29 pages cannot fit kill_at 20. Release: Hadi V22 decision + type bump naming description-page handling + measurement script; then reactivate --change.'
objective: 'LEGIBILITY anchor calibration unit-04 at v13 (queueR279 copy-mint of ravi CAL pins exactly; v13 font/width binding, banned default-sans set) (D31, r-1079): measure smallest hand-lettered balloon
  cap height per page on the Hadi-approved anchor PDF, measure_method render-cap-height, lettering_font raster-hand-lettered; expected verdict PASS recorded at mint; min_caption_px 36 raw 1080p, source
  STANDARDS.draft.json V22 label_min_px proposed (not Hadi-stamped); this is a measurement round: the verdict binds the measurement against that proposed pin, never a quality pass/fail of the approved unit;
  panel_ids anchor-p<page> every page'
source:
- path: plans/context/units/unit-04-APPROVED-v7.pdf
  sha: 706cbec7149886cda5eea1fecb4657dc37e8ca79
- path: plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/anchor-record.txt
  sha: 785970ac8972857da40ba9386c37c4ccd6ceae5a
- path: plans/context/units/unit-04/APPROVED.md
  sha: 2f96a7436b50954d26010a17cd25848574967613
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-04
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2.md
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/checklist.json
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-01.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-02.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-03.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-04.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-05.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-06.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-07.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-08.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-09.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-10.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-11.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-12.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-13.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-14.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-15.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-16.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-17.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-18.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-19.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-20.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-21.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-22.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-23.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-24.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-25.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-26.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-27.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-28.png
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-29.png
- plans/hq/inbox_noema/PDF-LEGIBILITY-U4-noema-CAL2-submit.md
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
claimed_by: Ravi-leg-1737
claimed_at: '2026-12-16T22:38:12+00:00'
done_at: ''
own_minutes: ''
attempts: 0
writer: Noema
reviewer_writer: Ravi
checklist_file: plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/checklist.json
pdf_file: plans/context/units/unit-04-APPROVED-v7.pdf
pdf_sha256: f9f8d28dd1d788b00c9641c1e940ccb118d544d31b97c6a2aadde23155c18044
record_file: plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/anchor-record.txt
panel_ids:
- anchor-p1
- anchor-p2
- anchor-p3
- anchor-p4
- anchor-p5
- anchor-p6
- anchor-p7
- anchor-p8
- anchor-p9
- anchor-p10
- anchor-p11
- anchor-p12
- anchor-p13
- anchor-p14
- anchor-p15
- anchor-p16
- anchor-p17
- anchor-p18
- anchor-p19
- anchor-p20
- anchor-p21
- anchor-p22
- anchor-p23
- anchor-p24
- anchor-p25
- anchor-p26
- anchor-p27
- anchor-p28
- anchor-p29
maker_run: approved-anchor
chain_makers: []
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
render_prefix: plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render
render_file: plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/render-01.png
lead_inbox: inbox_noema
min_caption_px: 36
expected_pages: 29
banned_fonts:
- Helvetica
- Helvetica-Bold
- DejaVuSans
- Arial
- LiberationSans
side: noema
run_kind: test
priority: 5
history:
- 2026-12-16T18:33:24+00:00 PLANNED->PENDING minted
- 2026-12-16T18:33:51+00:00 PENDING->HELD waiting plans/context/units/unit-04/APPROVED.md
- 2026-12-16T18:34:08+00:00 HELD->CLAIMABLE anchor sources present in tree at pinned shas (local sync absence only)
- 2026-12-16T22:38:12+00:00 CLAIMABLE->CLAIMED by Ravi-leg-1737
- '2026-12-16T22:42:56+00:00 CLAIMED->BLOCKED BLOCKED type-vs-input (Ravi-leg-1737): (1) fill says expected PASS but pinned min_caption_px 36 vs anchors'' own measured ~13.5 normalised makes every page
  fail by construction (V22 value is Hadi''s, C172 pending); (2) panel_ids anchor-p<page> include pages where a balloon detector finds no white-balloon lettering (U2 p7-16: 0 balloons), and the type names no verdict for a caption-less anchor page (caption_px null forbids pass); (3) no
  deterministic render-cap-height tool: hand measurement of 16-29 pages cannot fit kill_at 20. Release: Hadi V22 decision + type bump naming description-page handling + measurement script; then reactivate
  --change.'
held_since: '2026-12-16T22:42:56+00:00'
held_count: 1
kill_at: '2026-12-16T22:58:12+00:00'
---
# PDF-LEGIBILITY — Legibility proof phone size
## 1. Start
Legibility proof phone size. Ready when: PDF-ASSEMBLE. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise; claim compares claiming run id against maker_run/chain_makers and refuses a match (reader is never the maker). rule_ids minted from the injected standards ids (e.g. T1/V5/V7 shape), never free text; fix_type_ids minted from the catalog types a legibility fail can route to (e.g. PDF-SEG-IMAGE), never free text; chain_makers minted as maker_run of the PDF-ASSEMBLE instance plus maker_runs of the PDF-SEG-IMAGE instances whose panels are judged; record_file minted from the PDF-ASSEMBLE instance (its pdf_sha pin; pdf_binding re-reads it, v7 r7-1: a paired swap of pdf+checklist+fill sha refuses against the producer pin); render_prefix/render_file minted and EVERY page render (<render_prefix>-<page>.png, count = expected_pages minted from the ASSEMBLE record) in target_files so render width and panel verdicts are sampled from named artifacts, not self-reported (v10 queueR273: R1/R2 seals carried only render-1 = score page, panel verdicts rested on unlanded renders); banned_fonts minted containing at least the default-sans set [Helvetica, Helvetica-Bold, DejaVuSans, Arial, LiberationSans] (v13 r11-5: v12 mint [Helvetica] let DejaVuSans typed captions pass on size alone against V5 handwritten lettering; typed sans failing legibility until hand lettering lands is the honest verdict, D31); min_caption_px minted by the lead as the standards V22 label_min_px value RAW (px at 1080p, 36 in STANDARDS.draft.json proposed), same pin both round sides (score-pin shape, ASSEMBLE v11); the checklist check normalises measured caption_px to 1080p (caption_px*1080/render_width_px) before comparing, so the pin is never pre-scaled by hand and either side may render at any phone width 360-430 (v11 queueR275, r-1077 scale flaw: v10 left the 1080p-to-phone conversion to the minting lead, a judgement call inside a deterministic check). A mint whose injected standards carry no numeric V22 STOPs naming that gap instead of inventing a threshold in the type. Anchor mode (v12, r-1079 calibration): mint writes record_file {pdf_sha: <approval-record pin>} so pdf_binding binds unchanged, panel_ids = anchor-p<page> for every page, maker_run = approved-anchor, chain_makers = [], expected_pages = anchor page count; min_caption_px source named in objective (standards V22 proposed, or anchor-derived smallest approved balloon cap height at 1080p once measured and put to Hadi) — an anchor round minted before that derivation is a measurement round, its verdict binds the measurement, never a quality pass/fail of the approved unit. (~1 min)
2. Render pages at phone size with pdftoppm (poppler) `pdftoppm -png -scale-to-x <render_width_px> -scale-to-y -1 <pdf_file> <render_prefix>` and read the renders; balloon coverage; contrast. Checklist schema: {pdf_sha, reader_run, render_width_px: actual PNG width rendered at (360-430, bound to every landed render PNG width by render_width/render_set checks, v13 r11-2), measure_method: top-level field (v13 r11-3: schema text placed it inside panels[] while the check read top level, two honest readers diverged), panels:[{panel_id, verdict: pass|fail, rule: one of minted rule_ids cited, fix_type: one of minted fix_type_ids, required on fail, lettering_font: PDF BaseFont name of the caption lettering (pdffonts / text operators), caption_px: measured caption cap height in px at render_width_px, null only when the panel carries no caption lettering at all}]}; measure_method (v12, r-1079): text-operators when the PDF carries a text layer (caption font size in pt x render_width_px / page width in pt, read from the PDF text operators, lettering_font = PDF BaseFont name), render-cap-height when pdffonts is empty / no text layer (approved anchors are fully raster, hand-lettered balloons on the art: lettering_font = raster-hand-lettered, caption_px = cap height in px of the smallest balloon lettering measured on the landed phone render at render_width_px, same normalisation caption_px*1080/render_width_px against min_caption_px); checklist check refuses raster-hand-lettered under text-operators and any other lettering_font under render-cap-height, so the method cannot be claimed without the font shape that proves it; font_binding deliverable (v13 r11-1) runs pdffonts on pdf_file itself: render-cap-height requires an empty font list (typed PDF claiming raster evades banned_fonts in v12), text-operators requires every panel lettering_font present in the PDF font list; verdict pass with caption_px null or caption_px normalised to 1080p (caption_px*1080/render_width_px) below minted min_caption_px, or lettering_font in minted banned_fonts (default sans, e.g. Helvetica — V5 handwritten lettering standard), refuses in the checklist check (v10 queueR273: R2 same PDF, ravi reader pass 12/12, noema reader fail 12/12 at measured ~4.8px — no numeric threshold existed anywhere, verdict was unbound judgement; r-1063 major agreed); pdf_sha is bound to the real pdf_file by the pdf_binding check, not only to the fill; pdf_sha256 fill is unquoted 64-hex (sha256 by design, renamed v9 queueR271: mint pin-form gate refuses 64-hex *_sha fills, watchdog1203; record key and checklist field stay pdf_sha), panel_ids fill is a JSON array literal, panel_id is segment-qualified on assembled PDFs, anchor-p<page> in anchor mode (v13 r11-4). Anchor rounds scale with pages (U4 anchor 29 pages/renders/measurements): estimate bucket 10 kill 20 from v13, never the v12 5/10 that made an honest anchor round unkillable-in-budget. (~6 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance:`, `result:`, `fail_count: <n>` and `verdict: pass|fail` lines, fail_count/verdict machine-bound to the checklist (v7 r7-2) so the consumer mint gates on them; a fail verdict routes by the checklist fix_type and PDF-RAISE10/PDF-STAMP80 must refuse verdict fail (consumer half, Ravi types). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted verdict outside pass/fail, rule BANANA or V55 (not in minted rule_ids), fix_type BANANA or invented FOO-BAR (not in minted fix_type_ids), fail without a minted fix_type, reader_run in chain_makers, render_file PNG width outside 360-430, empty or duplicate panel_ids, empty reader_run, reader_run == maker_run, render_width_px outside phone range, pdf_sha not matching pdf_file, pass verdict with caption_px normalised to 1080p below min_caption_px (planted: 13px at width 400 = 35.1 at 1080p refuses against min 36; 14px at 400 = 37.8 passes; same caption at width 360 and 430 judges identically), pass with caption_px null, pass with banned lettering_font, measure_method outside text-operators|render-cap-height, raster-hand-lettered under text-operators, typed lettering_font under render-cap-height, panel missing caption_px, render count != expected_pages, a page render width outside 360-430 or != checklist render_width_px (width-lie: 430 renders claimed 360 normalising a fail to pass, r11-2), typed PDF claiming render-cap-height/raster-hand-lettered or text-operators lettering_font absent from pdffonts (r11-1), measure_method inside panels[] only (r11-3) and empty note refuse; planted banana rule + empty reader + duplicate panel passed v3 exit 0; v4 regex refused real T1/V5/V7 while BANANA passed (inverted, now minted rule_ids).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-LEGIBILITY@v13 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
