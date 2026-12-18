---
type_id: PDF-LEGIBILITY
title: Legibility proof phone size
group: pdf
subgroup: review
version: 17
style_examples: true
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
estimated_minutes: 8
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
  path: plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/checklist.json
  check: jq -e --arg sha 77d63727fa60b4c48159781d233e9c84468975e07dbe678017e246212c251b71 --argjson ids '["S1:P1","S1:P2","S1:P3","S1:P4","S2:P6","S2:P7","S3:P8","S3:P9","S4:P10","S4:P11","S5:P12"]' --arg
    maker TestB-1700 --argjson rules '["V5","V7","V20","V43","V23","T2","T3"]' --argjson fixids '["PDF-SEG-IMAGE","PDF-PANEL-IMAGE","PDF-SEG-DRAFT","PDF-ASSEMBLE"]' --argjson chain '["TestB-0422","TestB-0810","TestB-0823","Production-0823","Production-0900","TestB-1700"]'
    --argjson minpx 9 --argjson banned '["Helvetica","Helvetica-Bold","DejaVuSans","Arial","LiberationSans"]' '.render_width_px as $rw | .measure_method as $mm | ($mm=="text-operators" or $mm=="render-cap-height")
    and ([.panels[]|select((.lettering_font=="raster-hand-lettered") != ($mm=="render-cap-height"))]|length==0) and .pdf_sha==$sha and (.reader_run|type=="string" and length>0) and .reader_run!=$maker and
    (.reader_run as $rr|(($chain|index($rr))==null)) and ($ids|length)>0 and ($ids|unique|length)==($ids|length) and ([.panels[].panel_id]|sort)==($ids|sort) and (.render_width_px|type=="number" and .>=360
    and .<=430) and ([.panels[]|select(.verdict!="pass" and .verdict!="fail")]|length==0) and ([.panels[]|select((.rule|type)!="string" or (.rule as $r|($rules|index($r))==null))]|length==0) and ([.panels[]|select(.verdict=="fail")|select((.fix_type|type)!="string"
    or (.fix_type as $f|($fixids|index($f))==null))]|length==0) and ([.panels[]|select(has("caption_px")|not)]|length==0) and ([.panels[]|select(.caption_px!=null and ((.caption_px|type)!="number" or .caption_px<0))]|length==0)
    and ([.panels[]|select(.verdict=="pass")|select((.caption_px|type)!="number" or (.caption_px*1080/$rw)<$minpx)]|length==0) and ([.panels[]|select(.verdict=="pass")|select((.lettering_font|type)!="string"
    or (.lettering_font as $f|($banned|index($f))!=null))]|length==0)' plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/checklist.json
- kind: pdf_binding
  path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG6/unit-09.pdf
  check: test "$(sha256sum plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG6/unit-09.pdf | cut -d' ' -f1)" = "77d63727fa60b4c48159781d233e9c84468975e07dbe678017e246212c251b71" && python3 plans/core/jobs/asset_checks.py
    record-sha-full plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG6/record.txt pdf_sha plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG6/unit-09.pdf
- kind: render_width
  path: plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/render-1.png
  check: python3 -c "import struct,json; d=open('plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/render-1.png','rb').read(24); assert d[:8]==bytes([137,80,78,71,13,10,26,10]); w=struct.unpack('>I',d[16:20])[0];
    c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/checklist.json')); assert 360<=w<=430 and w==c['render_width_px'], (w,c['render_width_px']); print(w)"
- kind: render_set
  path: plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/render
  check: python3 -c "import glob,struct; fs=sorted(glob.glob('plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/render-*.png')); assert len(fs)==4, len(fs); import json; cw=json.load(open('plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/checklist.json'))['render_width_px'];
    ws=[struct.unpack('>I',open(f,'rb').read(24)[16:20])[0] for f in fs]; assert all(w==cw for w in ws), (ws,cw); print(len(fs),ws)"
- kind: font_binding
  path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG6/unit-09.pdf
  check: python3 -c "import subprocess,json,sys; out=subprocess.run(['pdffonts','plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG6/unit-09.pdf'],capture_output=True,text=True).stdout; fonts=sorted({l.split()[0].split('+')[-1]
    for l in out.splitlines()[2:] if l.strip()}); c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/checklist.json')); mm=c['measure_method']; ok=(fonts==[]) if mm=='render-cap-height' else
    (bool(fonts) and all(p['lettering_font'] in fonts for p in c['panels'])); print(fonts,mm); sys.exit(0 if ok else 1)"
- kind: hq_note
  path: plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34.files/submit.md --instance PDF-LEGIBILITY-U9-ravi-R34 --keys result,fail_count,verdict && python3
    -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34.files/submit.md').read(); f=sum(1 for
    p in c['panels'] if p['verdict']=='fail'); m=dict(re.findall(r'^(fail_count|verdict):\s*(\S+)\s*$',n,re.M)); sys.exit(0 if m.get('fail_count')==str(f) and m.get('verdict')==('fail' if f else 'pass')
    else 1)"
git_schema: {}
ab_role: none
ab_existing: replace
written_by: Noema
instance_id: PDF-LEGIBILITY-U9-ravi-R34
type_version: 17
lifecycle: DONE
held_on: ''
objective: 'LEGIBILITY test round 34 unit-09 at v16, ravi side: judge the v15 blind V44 assembled PDF plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG6/unit-09.pdf (sha256 77d63727fa60b4c48159781d233e9c84468975e07dbe678017e246212c251b71)
  produced by DONE PDF-ASSEMBLE-U9-ravi-REG6, this pdf_sha never legibility-judged (R15 judged the REG5 sha whose cover carried the maker score); per-panel verdicts at the v16 V43 pin (min_caption_px 9
  raw normalised to 1080, STANDARDS.draft.json V43) plus banned default-sans set; panel_ids = SEG-IMAGE pages.json lettered panels only (11 panels, 4 pages; silent S2:P5 excluded). Aspect: bilingual lettering:
  English and Spanish word balloons (boat/barco) on local-space plates in a 4-page unit - caption px where two languages share a panel and the brief 2017-paper card page. Same input both sides. Test output
  not accepted into production (accept_output false). [remint of PDF-LEGIBILITY-U9-ravi-R34: UNBLOCK-2210 C51/C9 record faults]'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG6/unit-09.pdf
  sha: d8c861d12aefedf2c53cb0ddfe42ab3927c0a7df
- path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG6/record.txt
  sha: 111452b034dfecab3dc2c00704dce191eb48e5a9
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
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-09
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34.md
- plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/checklist.json
- plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/render-1.png
- plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/render-2.png
- plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/render-3.png
- plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/render-4.png
- plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34.files/submit.md
target_paths: []
may_create_paths:
- /measure_method
- /pdf_sha
- /reader_run
- /render_width_px
- /panels
depends_on_instances:
- PDF-ASSEMBLE-U9-ravi-REG6
- PDF-SEG-IMAGE-U9S1-ravi-R3
- PDF-SEG-IMAGE-U9S2-ravi-PROD
- PDF-SEG-IMAGE-U9S3-ravi-PROD
- PDF-SEG-IMAGE-U9S4-ravi-PROD
- PDF-SEG-IMAGE-U9S5-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Production-0004
claimed_at: '2026-12-18T05:04:05+00:00'
done_at: '2026-12-18T05:08:13+00:00'
own_minutes: 4.1
attempts: 0
writer: Noema
reviewer_writer: Ravi
hadi_verdict: false
silent_panel_ids:
- S2:P5
side: ravi
run_kind: test
priority: 2
accept_output: false
checklist_file: plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/checklist.json
pdf_file: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG6/unit-09.pdf
pdf_sha256: 77d63727fa60b4c48159781d233e9c84468975e07dbe678017e246212c251b71
record_file: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG6/record.txt
panel_ids:
- S1:P1
- S1:P2
- S1:P3
- S1:P4
- S2:P6
- S2:P7
- S3:P8
- S3:P9
- S4:P10
- S4:P11
- S5:P12
maker_run: TestB-1700
chain_makers:
- TestB-0422
- TestB-0810
- TestB-0823
- Production-0823
- Production-0900
- TestB-1700
rule_ids:
- V5
- V7
- V20
- V43
- V23
- T2
- T3
fix_type_ids:
- PDF-SEG-IMAGE
- PDF-PANEL-IMAGE
- PDF-SEG-DRAFT
- PDF-ASSEMBLE
render_prefix: plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/render
render_file: plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/render-1.png
lead_inbox: inbox_ravi
min_caption_px: 9
expected_pages: 4
banned_fonts:
- Helvetica
- Helvetica-Bold
- DejaVuSans
- Arial
- LiberationSans
minted_by: ravi
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs, distinct real input per round, exact producer dependencies; Hadi 14:15 minting never stops; first blind (v15 cover-withheld)
  input for this unit'
input_space: 'unit-09 whole-unit v15 blind V44 PDF 77d63727fa60 (PDF-ASSEMBLE-U9-ravi-REG6) legibility; aspect bilingual lettering: English and Spanish word balloons (boat/barco) on local-spa'
held_minutes: 0
held_since: '2026-12-18T03:18:25+00:00'
input_sha: 5fcf935ca4d85cdf092e72f1ce97922c59adff23
held_count: 2
completes_star_pair: true
skill_path: plans/job_types/_skills/PDF-LEGIBILITY.skill.md
skill_sha: db4120f88ba20e3b84344d4039c17ad3b4bb57e172931774d2da8ca0b04d7a68
critique:
- pass: 1
  by: ravi-unblock2210
  at: '2026-12-18T03:21:07+00:00'
  verdict: clean
  note: audit --ids clean (C1-C59); inputs ASSEMBLE REG6 DONE + 7/5 SEG-IMAGE pages pinned path+sha; same input both sides; skill pinned injected-body; current type version; remint of C51/C9 faulted round
  side: ravi
- pass: 2
  by: noema-pipeline-next2345
  at: '2026-12-18T04:32:11+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN held-release: PDF-LEGIBILITY-U9-ravi-R34 pri2 v17; held_on ASSEMBLE REG6 DONE so release exact, skill_sha db4120f88ba2 injected-body verified recomputed equal both copies
    D19, input_sha 5fcf935c identical pair, pdf_sha256 77d63727 in ASSEMBLE record, source git oids 8/8 exact fresh, depends_on 6 all DONE, targets side-disjoint, pass1 clean, no MISSING; HELD->CLAIMABLE'
  side: noema
history:
- 2026-12-18T03:18:25+00:00 PLANNED->HELD minted
- 2026-12-18T04:32:11+00:00 HELD->CLAIMABLE inputs ready pass2 clean held_on ASSEMBLE REG6 DONE noema-pipeline-next2345
- 2026-12-18T05:04:05+00:00 CLAIMABLE->CLAIMED by Production-0004
- 2026-12-18T05:08:13+00:00 CLAIMED->RUNNING
- 2026-12-18T05:08:13+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/checklist.json
- 2026-12-18T05:11:28+00:00 SUBMITTED->IN_REVIEW side-review yes by Production-agent
- 2026-12-18T05:15:51+00:00 IN_REVIEW->DONE cross-review yes noema-pipeline-next0055 sample5 0 wrong
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
kill_at: '2026-12-18T05:24:05+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/PDF-LEGIBILITY-U9-ravi-R34/checklist.json
side_review:
  by: Production-agent
  verdict: 'yes'
  evidence: checks pass
  at: '2026-12-18T05:11:28+00:00'
side_reviews:
- by: Production-agent
  verdict: 'yes'
  at: '2026-12-18T05:11:28+00:00'
review:
  by: noema-pipeline-next0055
  verdict: 'yes'
  evidence: 'cross-review noema sample5 0 wrong: checklist pdf_sha 77d63727 equals ASSEMBLE-U9-ravi-REG6 record pdf_sha and sha256 recomputed from git blob of unit-09.pdf, sole PatrickHand-Regular embedded subset pdffonts; 11/11 lettered panels pass fail_count 0 verdict pass bound in submit silent S2:P5 excluded; render set 4 pages width 400 equals checklist render_width_px; caption_px 8.06 at 400 normalised 21.77 vs V43 min 9 lettering_font PatrickHand-Regular not banned; renders viewed cold cover score withheld, bilingual boat P1 barco P3 legible, 2017 paper P11 legible, captions dark on white below art readable phone size; side-review yes Production-agent maker TestB-1700 reader Production-0004 not in chain; skill_sha db4120f88ba2 injected-body verified; verdict yes'
  at: '2026-12-18T05:15:51+00:00'
reviewed_at: '2026-12-18T05:15:51+00:00'
---
# PDF-LEGIBILITY — Legibility proof phone size
## 1. Start
Legibility proof phone size. Ready when: PDF-ASSEMBLE. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise; claim compares claiming run id against maker_run/chain_makers and refuses a match (reader is never the maker). rule_ids minted from the injected standards ids (e.g. T1/V5/V7 shape), never free text; fix_type_ids minted from the catalog types a legibility fail can route to (e.g. PDF-SEG-IMAGE), never free text; chain_makers minted as maker_run of the PDF-ASSEMBLE instance plus maker_runs of the PDF-SEG-IMAGE instances whose panels are judged; record_file minted from the PDF-ASSEMBLE instance (its pdf_sha pin; pdf_binding re-reads it, v7 r7-1: a paired swap of pdf+checklist+fill sha refuses against the producer pin); render_prefix/render_file minted and EVERY page render (<render_prefix>-<page>.png, count = expected_pages minted from the ASSEMBLE record) in target_files so render width and panel verdicts are sampled from named artifacts, not self-reported (v10 queueR273: R1/R2 seals carried only render-1 = score page, panel verdicts rested on unlanded renders); banned_fonts minted containing at least the default-sans set [Helvetica, Helvetica-Bold, DejaVuSans, Arial, LiberationSans] (v13 r11-5: v12 mint [Helvetica] let DejaVuSans typed captions pass on size alone against V5 handwritten lettering; typed sans failing legibility until hand lettering lands is the honest verdict, D31); min_caption_px minted by the lead as the standards V43 pdf_lettering_min_cap_px value RAW (cap height in px with the page width normalised to 1080, 9 in STANDARDS.draft.json proposed; v16 MAIN-1800v, Hadi 2026-12-16 17:59 'choose ranges based on studies': sourced range floor 9 / typical 11 from Hadi's LETTERING_STANDARD 10 pt floor on the A4 page + approved U1–U5 measurement, context/standards_research/V22-lettering.md; V22 label_min_px is the video-frame label standard for MG-LABEL and is never a PDF page pin, because a page pin above the approved pages fails Hadi-stamped work by construction), same pin both round sides (score-pin shape, ASSEMBLE v11); the checklist check normalises measured caption_px to 1080p (caption_px*1080/render_width_px) before comparing, so the pin is never pre-scaled by hand and either side may render at any phone width 360-430 (v11 queueR275, r-1077 scale flaw: v10 left the 1080p-to-phone conversion to the minting lead, a judgement call inside a deterministic check). A mint whose injected standards carry no numeric V43 STOPs naming that gap instead of inventing a threshold in the type. Anchor mode (v12, r-1079 calibration): mint writes record_file {pdf_sha: <approval-record pin>} so pdf_binding binds unchanged, panel_ids = anchor-p<page> for every page, maker_run = approved-anchor, chain_makers = [], expected_pages = anchor page count; min_caption_px source named in objective (standards V43 proposed, itself anchor-derived from the approved U1–U5 balloons, v16) — an anchor round minted before that derivation is a measurement round, its verdict binds the measurement, never a quality pass/fail of the approved unit. (~1 min)
2. Render pages at phone size with pdftoppm (poppler) `pdftoppm -png -scale-to-x <render_width_px> -scale-to-y -1 <pdf_file> <render_prefix>` and read the renders; balloon coverage; contrast. Checklist schema: {pdf_sha, reader_run, render_width_px: actual PNG width rendered at (360-430, bound to every landed render PNG width by render_width/render_set checks, v13 r11-2), measure_method: top-level field (v13 r11-3: schema text placed it inside panels[] while the check read top level, two honest readers diverged), panels:[{panel_id, verdict: pass|fail, rule: one of minted rule_ids cited, fix_type: one of minted fix_type_ids, required on fail, lettering_font: PDF BaseFont name of the caption lettering (pdffonts / text operators), caption_px: measured caption cap height in px at render_width_px, null only when the panel carries no caption lettering at all}]}; measure_method (v12, r-1079): text-operators when the PDF carries a text layer (caption font size in pt x render_width_px / page width in pt, read from the PDF text operators, lettering_font = PDF BaseFont name), render-cap-height when pdffonts is empty / no text layer (approved anchors are fully raster, hand-lettered balloons on the art: lettering_font = raster-hand-lettered, caption_px = cap height in px of the smallest balloon lettering measured on the landed phone render at render_width_px, same normalisation caption_px*1080/render_width_px against min_caption_px); checklist check refuses raster-hand-lettered under text-operators and any other lettering_font under render-cap-height, so the method cannot be claimed without the font shape that proves it; font_binding deliverable (v13 r11-1) runs pdffonts on pdf_file itself: render-cap-height requires an empty font list (typed PDF claiming raster evades banned_fonts in v12), text-operators requires every panel lettering_font present in the PDF font list; verdict pass with caption_px null or caption_px normalised to 1080p (caption_px*1080/render_width_px) below minted min_caption_px, or lettering_font in minted banned_fonts (default sans, e.g. Helvetica — V5 handwritten lettering standard), refuses in the checklist check (v10 queueR273: R2 same PDF, ravi reader pass 12/12, noema reader fail 12/12 at measured ~4.8px — no numeric threshold existed anywhere, verdict was unbound judgement; r-1063 major agreed); pdf_sha is bound to the real pdf_file by the pdf_binding check, not only to the fill; pdf_sha256 fill is unquoted 64-hex (sha256 by design, renamed v9 queueR271: mint pin-form gate refuses 64-hex *_sha fills, watchdog1203; record key and checklist field stay pdf_sha), panel_ids fill is a JSON array literal, panel_id is segment-qualified on assembled PDFs, anchor-p<page> in anchor mode (v13 r11-4). Anchor rounds scale with pages (U4 anchor 29 pages/renders/measurements): estimate bucket 10 kill 20 from v13, never the v12 5/10 that made an honest anchor round unkillable-in-budget. (~6 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance:`, `result:`, `fail_count: <n>` and `verdict: pass|fail` lines, fail_count/verdict machine-bound to the checklist (v7 r7-2) so the consumer mint gates on them; a fail verdict routes by the checklist fix_type and PDF-RAISE10/PDF-STAMP80 must refuse verdict fail (consumer half, Ravi types). (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted verdict outside pass/fail, rule BANANA or V55 (not in minted rule_ids), fix_type BANANA or invented FOO-BAR (not in minted fix_type_ids), fail without a minted fix_type, reader_run in chain_makers, render_file PNG width outside 360-430, empty or duplicate panel_ids, empty reader_run, reader_run == maker_run, render_width_px outside phone range, pdf_sha not matching pdf_file, pass verdict with caption_px normalised to 1080p below min_caption_px (planted, v16 pin: 3px at width 400 = 8.1 at 1080 refuses against min 9; 4px at 400 = 10.8 passes; same caption at width 360 and 430 judges identically), pass with caption_px null, pass with banned lettering_font, measure_method outside text-operators|render-cap-height, raster-hand-lettered under text-operators, typed lettering_font under render-cap-height, panel missing caption_px, render count != expected_pages, a page render width outside 360-430 or != checklist render_width_px (width-lie: 430 renders claimed 360 normalising a fail to pass, r11-2), typed PDF claiming render-cap-height/raster-hand-lettered or text-operators lettering_font absent from pdffonts (r11-1), measure_method inside panels[] only (r11-3) and empty note refuse; planted banana rule + empty reader + duplicate panel passed v3 exit 0; v4 regex refused real T1/V5/V7 while BANANA passed (inverted, now minted rule_ids).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-LEGIBILITY@v16 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min (kill_at_minutes, 2x size_bucket 10; v15: §6 literal was stale bucket-5 value, front matter/step 2 already kill 20 since v13): never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
