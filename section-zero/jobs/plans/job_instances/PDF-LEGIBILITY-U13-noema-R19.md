---
type_id: PDF-LEGIBILITY
title: Legibility proof phone size
group: pdf
subgroup: review
version: 16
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
  path: plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/checklist.json
  check: jq -e --arg sha 6707cab0a8d9c80d6f4060d5838cde3639c7294da64bcaf1ecfe7c077c0bc0f4 --argjson ids '["S1:P1","S1:P2","S1:P3","S2:P4","S2:P5","S3:P6","S3:P7","S3:P8","S4:P9","S4:P10","S5:P11","S5:P12","S6:P13","S6:P14","S7:P15","S7:P16","S8:P17"]'
    --arg maker TestB-0439 --argjson rules '["V5","V7","V20","V43","V23","T2","T3"]' --argjson fixids '["PDF-SEG-IMAGE","PDF-PANEL-IMAGE","PDF-SEG-DRAFT","PDF-ASSEMBLE"]' --argjson chain '["TestB-1325","Forward-1330","Execute-0426","TestB-0439","Production-1147","TestB-1146","TestB-1152","Context-1153","Production-1211","TestB-1210","Context-1211","TestB-1213"]'
    --argjson minpx 9 --argjson banned '["Helvetica","Helvetica-Bold","DejaVuSans","Arial","LiberationSans"]' '.render_width_px as $rw | .measure_method as $mm | ($mm=="text-operators" or $mm=="render-cap-height")
    and ([.panels[]|select((.lettering_font=="raster-hand-lettered") != ($mm=="render-cap-height"))]|length==0) and .pdf_sha==$sha and (.reader_run|type=="string" and length>0) and .reader_run!=$maker and
    (.reader_run as $rr|(($chain|index($rr))==null)) and ($ids|length)>0 and ($ids|unique|length)==($ids|length) and ([.panels[].panel_id]|sort)==($ids|sort) and (.render_width_px|type=="number" and .>=360
    and .<=430) and ([.panels[]|select(.verdict!="pass" and .verdict!="fail")]|length==0) and ([.panels[]|select((.rule|type)!="string" or (.rule as $r|($rules|index($r))==null))]|length==0) and ([.panels[]|select(.verdict=="fail")|select((.fix_type|type)!="string"
    or (.fix_type as $f|($fixids|index($f))==null))]|length==0) and ([.panels[]|select(has("caption_px")|not)]|length==0) and ([.panels[]|select(.caption_px!=null and ((.caption_px|type)!="number" or .caption_px<0))]|length==0)
    and ([.panels[]|select(.verdict=="pass")|select((.caption_px|type)!="number" or (.caption_px*1080/$rw)<$minpx)]|length==0) and ([.panels[]|select(.verdict=="pass")|select((.lettering_font|type)!="string"
    or (.lettering_font as $f|($banned|index($f))!=null))]|length==0)' plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/checklist.json
- kind: pdf_binding
  path: plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG5/unit-13.pdf
  check: test "$(sha256sum plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG5/unit-13.pdf | cut -d' ' -f1)" = "6707cab0a8d9c80d6f4060d5838cde3639c7294da64bcaf1ecfe7c077c0bc0f4" && python3 plans/core/jobs/asset_checks.py
    record-sha-full plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG5/record.txt pdf_sha plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG5/unit-13.pdf
- kind: render_width
  path: plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render-1.png
  check: python3 -c "import struct,json; d=open('plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render-1.png','rb').read(24); assert d[:8]==bytes([137,80,78,71,13,10,26,10]); w=struct.unpack('>I',d[16:20])[0];
    c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/checklist.json')); assert 360<=w<=430 and w==c['render_width_px'], (w,c['render_width_px']); print(w)"
- kind: render_set
  path: plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render
  check: python3 -c "import glob,struct; fs=sorted(glob.glob('plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render-*.png')); assert len(fs)==6, len(fs); import json; cw=json.load(open('plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/checklist.json'))['render_width_px'];
    ws=[struct.unpack('>I',open(f,'rb').read(24)[16:20])[0] for f in fs]; assert all(w==cw for w in ws), (ws,cw); print(len(fs),ws)"
- kind: font_binding
  path: plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG5/unit-13.pdf
  check: python3 -c "import subprocess,json,sys; out=subprocess.run(['pdffonts','plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG5/unit-13.pdf'],capture_output=True,text=True).stdout; fonts=sorted({l.split()[0].split('+')[-1]
    for l in out.splitlines()[2:] if l.strip()}); c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/checklist.json')); mm=c['measure_method']; ok=(fonts==[]) if mm=='render-cap-height'
    else (bool(fonts) and all(p['lettering_font'] in fonts for p in c['panels'])); print(fonts,mm); sys.exit(0 if ok else 1)"
- kind: hq_note
  path: plans/job_instances/PDF-LEGIBILITY-U13-noema-R19.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-LEGIBILITY-U13-noema-R19.files/submit.md --instance PDF-LEGIBILITY-U13-noema-R19 --keys result,fail_count,verdict && python3
    -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U13-noema-R19.files/submit.md').read(); f=sum(1
    for p in c['panels'] if p['verdict']=='fail'); m=dict(re.findall(r'^(fail_count|verdict):\s*(\S+)\s*$',n,re.M)); sys.exit(0 if m.get('fail_count')==str(f) and m.get('verdict')==('fail' if f else 'pass')
    else 1)"
git_schema: {}
ab_role: none
ab_existing: replace
written_by: Noema
instance_id: PDF-LEGIBILITY-U13-noema-R19
type_version: 16
lifecycle: DONE
held_on: ''
objective: 'LEGIBILITY star-farm round R19 unit-13 at current type version, noema side: judge the current V44 assembled PDF plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG5/unit-13.pdf (sha256 6707cab0a8d9c80d6f4060d5838cde3639c7294da64bcaf1ecfe7c077c0bc0f4,
  real owed production input; this round''s unit differs from the previous round''s). Per-panel verdicts at the V43 pin (min_caption_px 9 normalised to 1080) plus banned default-sans set; panel_ids = SEG-IMAGE
  pages.json lettered panels of the pages files PDF-ASSEMBLE-U13-ravi-REG5 consumed (17 lettered, silent none excluded), expected_pages 6 from PDF-ASSEMBLE-U13-ravi-REG5/record.txt; same input both sides.
  Aspect: line length and wrapping at phone width; distinct from the other open LEGIBILITY rounds on this unit/input. Minted per Hadi 2026-12-17 12:35-12:42 mint-all order. Test output not accepted into
  production (accept_output false).'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG5/unit-13.pdf
  sha: 4128f9801f2d8adf8539bd4939a32ef36e5479ed
- path: plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG5/record.txt
  sha: 50276f04bd0bdbfda8647eb8ffdcd16f1cd9e686
- path: plans/job_instances/PDF-SEG-IMAGE-U13S1-ravi-PROD/pages.json
  sha: fd213e4224dbdafa294803ac7859933159ac215f
- path: plans/job_instances/PDF-SEG-IMAGE-U13S2-ravi-PROD/pages.json
  sha: 801718f8fabab8421bb5b54b0270487648ade989
- path: plans/job_instances/PDF-SEG-IMAGE-U13S3-ravi-PROD/pages.json
  sha: a800e887c7ad40cdfb38330fefdf9b2835408cbb
- path: plans/job_instances/PDF-SEG-IMAGE-U13S4-ravi-PROD/pages.json
  sha: 66f9c2a098fdaff877ae0ce2233dc0324ddf9133
- path: plans/job_instances/PDF-SEG-IMAGE-U13S5-ravi-PROD/pages.json
  sha: ee2c22fd205b78468a40be7c8de70f1bf983d80d
- path: plans/job_instances/PDF-SEG-IMAGE-U13S6-ravi-PROD/pages.json
  sha: 81c3e627038abbe8de828e597ed2795f351c142d
- path: plans/job_instances/PDF-SEG-IMAGE-U13S7-ravi-PROD/pages.json
  sha: baefd3077353fc6d471321bd4ec0ce1b54be5678
- path: plans/job_instances/PDF-SEG-IMAGE-U13S8-ravi-PROD/pages.json
  sha: e496dbe7a422015f2dbee03ec14e3cb62cc4e830
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-13
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-LEGIBILITY-U13-noema-R19.md
- plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/checklist.json
- plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render-1.png
- plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render-2.png
- plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render-3.png
- plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render-4.png
- plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render-5.png
- plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render-6.png
- plans/job_instances/PDF-LEGIBILITY-U13-noema-R19.files/submit.md
target_paths: []
may_create_paths:
- /measure_method
- /pdf_sha
- /reader_run
- /render_width_px
- /panels
depends_on_instances:
- PDF-ASSEMBLE-U13-ravi-REG5
- PDF-SEG-IMAGE-U13S1-ravi-PROD
- PDF-SEG-IMAGE-U13S2-ravi-PROD
- PDF-SEG-IMAGE-U13S3-ravi-PROD
- PDF-SEG-IMAGE-U13S4-ravi-PROD
- PDF-SEG-IMAGE-U13S5-ravi-PROD
- PDF-SEG-IMAGE-U13S6-ravi-PROD
- PDF-SEG-IMAGE-U13S7-ravi-PROD
- PDF-SEG-IMAGE-U13S8-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: noema-pipeline-exec-next4
claimed_at: '2026-12-17T22:35:45+00:00'
done_at: '2026-12-17T22:35:45+00:00'
own_minutes: 6
attempts: 1
writer: Noema
reviewer_writer: Ravi
hadi_verdict: false
silent_panel_ids: []
side: noema
run_kind: test
priority: 1
accept_output: false
checklist_file: plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/checklist.json
pdf_file: plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG5/unit-13.pdf
pdf_sha256: 6707cab0a8d9c80d6f4060d5838cde3639c7294da64bcaf1ecfe7c077c0bc0f4
record_file: plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG5/record.txt
panel_ids:
- S1:P1
- S1:P2
- S1:P3
- S2:P4
- S2:P5
- S3:P6
- S3:P7
- S3:P8
- S4:P9
- S4:P10
- S5:P11
- S5:P12
- S6:P13
- S6:P14
- S7:P15
- S7:P16
- S8:P17
maker_run: TestB-0439
chain_makers:
- TestB-1325
- Forward-1330
- Execute-0426
- TestB-0439
- Production-1147
- TestB-1146
- TestB-1152
- Context-1153
- Production-1211
- TestB-1210
- Context-1211
- TestB-1213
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
render_prefix: plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render
render_file: plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render-1.png
lead_inbox: inbox_noema
min_caption_px: 9
expected_pages: 6
banned_fonts:
- Helvetica
- Helvetica-Bold
- DejaVuSans
- Arial
- LiberationSans
minted_by: ravi
hadi_exception: 'Hadi 2026-12-17 12:35-12:42 EST main chat: mint ALL star-farming test rounds for every ungraduated PDF-chain type at once, now (all of them, not two or three at a time); renews Hadi 2026-12-16
  23:38-23:50 mint-all and D67 reservoir'
held_minutes: 0
held_since: ''
input_sha: 29acfbe3a3529aa9c48040ec05d01be7608a80aa
critique:
- pass: 1
  by: ravi-main
  at: '2026-12-17T18:05:16+00:00'
  verdict: clean
  note: 'pass 1 (minting side): mint_critique audit C1-C57 clean on PDF-LEGIBILITY-U13-noema-R19; inputs exist at pinned sha, current V44 PatrickHand PDF (pdffonts), same input as its other-side copy, objective
    names the round''s distinct unit/aspect, accept_output false'
  side: ravi
- pass: 2
  by: noema-audit1307
  at: '2026-12-17T18:13:58+00:00'
  verdict: clean
  note: 'pass 2 (non-minting side, Hadi 13:07 audit answering r-1891): verified at fresh head 81fe7a0c pair same input_sha, side-named disjoint targets, every source present in remote tree at pinned blob
    sha, depends_on live/DONE, critique pass1 ravi-side read; no defect found'
  side: noema
- pass: 3
  by: mintapprove-next1405
  at: '2026-12-17T19:06:42.385360+00:00'
  verdict: flagged
  note: 'pass 3 answering r-1909: pair input_sha identical, all source pins match fresh tree, targets side-disjoint; FLAGGED honest - distinct aspect (line length/wrapping at phone width) not yet in objective
    text at head 7f047754, LEGOBJ-1316 queued Ravi-side; readiness flip only after aspect lands, no farming before list-exchange verdict'
  side: noema
- pass: 4
  by: noema-wake1513-approve
  at: '2026-12-17T20:26:32.535501+00:00'
  verdict: clean
  note: 'pass4 noema approve other side answering r-1963: aspect (line length and wrapping at phone width) now in objective text, pass3 flag cured; pair identical input_sha, all source pins verified at
    pinned blob in fresh tree head bf34c3e3, depends_on_instances all DONE, targets side-disjoint, no MISSING; readiness flip PENDING->CLAIMABLE inputs ready'
  side: noema
history:
- 2026-12-17T17:55:24+00:00 PLANNED->PENDING minted
- 2026-12-17T20:26:32.535501+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-17T21:14:04+00:00 CLAIMABLE->CLAIMED by Learning-1557
- 2026-12-17T21:50:37+00:00 CLAIMED->KILLED passed kill_at 2026-12-17T21:34:04+00:00 (20 min)
- ? 2026-12-17T22:21:55+00:00 KILLED->CLAIMABLE reactivated broken pair (kill-scan fe453495 stale claim past kill_at, ravi copy DONE identical input, attempts 0->1, claim fields cleared, change
  : lanes claim oldest ready fresh claim, never merge partial)
- 2026-12-17T22:35:45+00:00 CLAIMABLE->CLAIMED by noema-pipeline-exec-next4 (next oldest CLAIMABLE Noema star-pair copy, ravi copy DONE, reader not in chain_makers)
- 2026-12-17T22:35:45+00:00 CLAIMED->SUBMITTED output checklist.json (17/17 pass V43 caption_px 8.06 render400 PatrickHand-Regular, renders 1-6 landed, submit fail_count 0 verdict pass)
- 2026-12-17T22:46:18+00:00 review-claim by ravi-sprint1737-xreview expires 2026-12-17T23:16:18+00:00
- 2026-12-17T22:46:26+00:00 SUBMITTED->IN_REVIEW by ravi-sprint1737-xreview
- 2026-12-17T22:46:26+00:00 IN_REVIEW->DONE
kill_at: '2026-12-17T22:55:45+00:00'
seal_output: checklist.json
skill_path: plans/job_types/_skills/PDF-LEGIBILITY.skill.md
skill_sha: db4120f88ba20e3b84344d4039c17ad3b4bb57e172931774d2da8ca0b04d7a68
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
killed_count: 1
reviewed_at: '2026-12-17T22:46:26+00:00'
review_wait_minutes: 10.7
review:
  by: ravi-sprint1737-xreview
  verdict: 'yes'
  evidence: 'cross-review sprint1737 (not maker TestB-0439, not input producer, checker noema-pipeline-exec-next4): checklist 17/17 panels pass V43 caption_px 8.06 render400 PatrickHand-Regular, pdf_sha
    6707cab0 = sha256 of pinned REG5 unit-13.pdf verified, pdffonts sole PatrickHand-Regular embedded, submit fail_count 0 verdict pass with line-wrap aspect evidence; run-checks checklist/pdf_binding/font_binding/hq_note
    exit 0; render_width/render_set fail locally only because render-1..6.png binary sync lag (missing locally plans/job_instances/PDF-LEGIBILITY-U13-noema-R19/render-1.png..render-6.png) — all 6 present
    in fresh git FETCH_HEAD, PNG width 400 each verified from git blobs'
  at: '2026-12-17T22:46:26+00:00'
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
