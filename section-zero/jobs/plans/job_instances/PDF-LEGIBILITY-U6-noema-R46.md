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
  path: plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/checklist.json
  check: jq -e --arg sha 10ad5e30f6e6b9d0a65485c16366da3cd27b811de9128f134f3fd9065f0bd6fb --argjson ids '["S1:P1","S1:P2","S2:P3","S2:P4","S2:P5","S3:P6","S4:P7","S4:P8","S4:P9","S4:P10"]' --arg maker Production-0617
    --argjson rules '["V5","V7","V20","V43","V23","T2","T3"]' --argjson fixids '["PDF-SEG-IMAGE","PDF-PANEL-IMAGE","PDF-SEG-DRAFT","PDF-ASSEMBLE"]' --argjson chain '["Production-1725","Context-0502","Context-0841","Production-0844","Context-0825","Production-0617"]'
    --argjson minpx 9 --argjson banned '["Helvetica","Helvetica-Bold","DejaVuSans","Arial","LiberationSans"]' '.render_width_px as $rw | .measure_method as $mm | ($mm=="text-operators" or $mm=="render-cap-height")
    and ([.panels[]|select((.lettering_font=="raster-hand-lettered") != ($mm=="render-cap-height"))]|length==0) and .pdf_sha==$sha and (.reader_run|type=="string" and length>0) and .reader_run!=$maker and
    (.reader_run as $rr|(($chain|index($rr))==null)) and ($ids|length)>0 and ($ids|unique|length)==($ids|length) and ([.panels[].panel_id]|sort)==($ids|sort) and (.render_width_px|type=="number" and .>=360
    and .<=430) and ([.panels[]|select(.verdict!="pass" and .verdict!="fail")]|length==0) and ([.panels[]|select((.rule|type)!="string" or (.rule as $r|($rules|index($r))==null))]|length==0) and ([.panels[]|select(.verdict=="fail")|select((.fix_type|type)!="string"
    or (.fix_type as $f|($fixids|index($f))==null))]|length==0) and ([.panels[]|select(has("caption_px")|not)]|length==0) and ([.panels[]|select(.caption_px!=null and ((.caption_px|type)!="number" or .caption_px<0))]|length==0)
    and ([.panels[]|select(.verdict=="pass")|select((.caption_px|type)!="number" or (.caption_px*1080/$rw)<$minpx)]|length==0) and ([.panels[]|select(.verdict=="pass")|select((.lettering_font|type)!="string"
    or (.lettering_font as $f|($banned|index($f))!=null))]|length==0)' plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/checklist.json
- kind: pdf_binding
  path: plans/context/units/unit-06/unit-06-raise10-ravi-r21.pdf
  check: test "$(sha256sum plans/context/units/unit-06/unit-06-raise10-ravi-r21.pdf | cut -d' ' -f1)" = "10ad5e30f6e6b9d0a65485c16366da3cd27b811de9128f134f3fd9065f0bd6fb" && python3 plans/core/jobs/asset_checks.py
    record-sha-full plans/context/units/unit-06/unit-06-raise10-ravi-r21-record.txt pdf_sha plans/context/units/unit-06/unit-06-raise10-ravi-r21.pdf
- kind: render_width
  path: plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/render-1.png
  check: python3 -c "import struct,json; d=open('plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/render-1.png','rb').read(24); assert d[:8]==bytes([137,80,78,71,13,10,26,10]); w=struct.unpack('>I',d[16:20])[0];
    c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/checklist.json')); assert 360<=w<=430 and w==c['render_width_px'], (w,c['render_width_px']); print(w)"
- kind: render_set
  path: plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/render
  check: python3 -c "import glob,struct; fs=sorted(glob.glob('plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/render-*.png')); assert len(fs)==4, len(fs); import json; cw=json.load(open('plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/checklist.json'))['render_width_px'];
    ws=[struct.unpack('>I',open(f,'rb').read(24)[16:20])[0] for f in fs]; assert all(w==cw for w in ws), (ws,cw); print(len(fs),ws)"
- kind: font_binding
  path: plans/context/units/unit-06/unit-06-raise10-ravi-r21.pdf
  check: python3 -c "import subprocess,json,sys; out=subprocess.run(['pdffonts','plans/context/units/unit-06/unit-06-raise10-ravi-r21.pdf'],capture_output=True,text=True).stdout; fonts=sorted({l.split()[0].split('+')[-1]
    for l in out.splitlines()[2:] if l.strip()}); c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/checklist.json')); mm=c['measure_method']; ok=(fonts==[]) if mm=='render-cap-height' else
    (bool(fonts) and all(p['lettering_font'] in fonts for p in c['panels'])); print(fonts,mm); sys.exit(0 if ok else 1)"
- kind: hq_note
  path: plans/job_instances/PDF-LEGIBILITY-U6-noema-R46.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-LEGIBILITY-U6-noema-R46.files/submit.md --instance PDF-LEGIBILITY-U6-noema-R46 --keys result,fail_count,verdict && python3
    -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U6-noema-R46.files/submit.md').read(); f=sum(1
    for p in c['panels'] if p['verdict']=='fail'); m=dict(re.findall(r'^(fail_count|verdict):\s*(\S+)\s*$',n,re.M)); sys.exit(0 if m.get('fail_count')==str(f) and m.get('verdict')==('fail' if f else 'pass')
    else 1)"
git_schema: {}
ab_role: none
ab_existing: replace
written_by: Noema
instance_id: PDF-LEGIBILITY-U6-noema-R46
type_version: 17
lifecycle: DONE
held_on: ''
objective: 'LEGIBILITY test round 46 unit-06 at v17: judge RAISE10-raised PDF plans/context/units/unit-06/unit-06-raise10-ravi-r21.pdf sha256 10ad5e30f6e6b9d0a65485c16366da3cd27b811de9128f134f3fd9065f0bd6fb,
  produced by DONE PDF-RAISE10-U6-ravi-R21; per-panel v17 V43 pin min_caption_px 9 plus banned default-sans; 10 lettered panels, 0 silent, 4 pages, PatrickHand-Regular only. Aspect: post-raise smallest
  balloon/caption at phone width on the story-order unit next for Hadi stamp (distinct from R21 raised-r5 sha defb3b2b and pool-PROD pre-raise REG6 sha a7974b9a; this raised sha never legibility-judged,
  verdict pass fail_count 0 gates the stamp path at consolidation score 79). Mint-written unit-06-raise10-ravi-r21-record.txt carries raised pdf_sha 10ad5e30, pdf_binding record-sha-full passes. Same input
  both sides. accept_output false.'
source:
- path: plans/context/units/unit-06/unit-06-raise10-ravi-r21.pdf
  sha: 7da6d8ee2c5a402fb06cea8ce3dc4a24a57119b5
- path: plans/context/units/unit-06/unit-06-raise10-ravi-r21-record.txt
  sha: 3f3447f883be5002e3c49cc2f6ecfebe7cdd2028
- path: plans/job_instances/PDF-SEG-IMAGE-U6S1-ravi-R4-R/pages.json
  sha: b8cad0b23ec270ac980845c85c7c096ed6c42824
- path: plans/job_instances/PDF-SEG-IMAGE-U6S2-ravi-PROD/pages.json
  sha: 52d2b2481de198549151541a600ecc1e1337df7c
- path: plans/job_instances/PDF-SEG-IMAGE-U6S3-ravi-PROD/pages.json
  sha: 9c9bc6577d9187ea86ae67b440fb9d6447ae8dea
- path: plans/job_instances/PDF-SEG-IMAGE-U6S4-ravi-PROD/pages.json
  sha: ae8a866182a95dae15eface2484d81ddf1f9928a
- path: plans/context/STANDARDS.draft.json
  sha: 0223e06ee19c997e3a7c9e4ce6af7f8bb8b403d4
scope:
  video: section-zero
  unit: unit-06
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-LEGIBILITY-U6-noema-R46.md
- plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/checklist.json
- plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/render-1.png
- plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/render-2.png
- plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/render-3.png
- plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/render-4.png
- plans/job_instances/PDF-LEGIBILITY-U6-noema-R46.files/submit.md
target_paths: []
may_create_paths:
- /measure_method
- /pdf_sha
- /reader_run
- /render_width_px
- /panels
depends_on_instances:
- PDF-RAISE10-U6-ravi-R21
- PDF-ASSEMBLE-U6-ravi-REG6
- PDF-SEG-IMAGE-U6S1-ravi-R4-R
- PDF-SEG-IMAGE-U6S2-ravi-PROD
- PDF-SEG-IMAGE-U6S3-ravi-PROD
- PDF-SEG-IMAGE-U6S4-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: noema-pipeline-next0695
claimed_at: '2026-12-18T14:34:00+00:00'
done_at: '2026-12-18T14:34:00+00:00'
own_minutes: 8
attempts: 1
writer: Noema
reviewer_writer: Ravi
hadi_verdict: false
silent_panel_ids: []
side: noema
run_kind: test
priority: 1
accept_output: false
checklist_file: plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/checklist.json
pdf_file: plans/context/units/unit-06/unit-06-raise10-ravi-r21.pdf
pdf_sha256: 10ad5e30f6e6b9d0a65485c16366da3cd27b811de9128f134f3fd9065f0bd6fb
record_file: plans/context/units/unit-06/unit-06-raise10-ravi-r21-record.txt
panel_ids:
- S1:P1
- S1:P2
- S2:P3
- S2:P4
- S2:P5
- S3:P6
- S4:P7
- S4:P8
- S4:P9
- S4:P10
maker_run: Production-0617
chain_makers:
- Production-1725
- Context-0502
- Context-0841
- Production-0844
- Context-0825
- Production-0617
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
render_prefix: plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/render
render_file: plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/render-1.png
lead_inbox: inbox_noema
min_caption_px: 9
expected_pages: 4
banned_fonts:
- Helvetica
- Helvetica-Bold
- DejaVuSans
- Arial
- LiberationSans
minted_by: ravi
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST: 100 shared PDF-chain test jobs, distinct real input per round, exact producer dependencies; Hadi 14:15 minting never stops; raised U6 r21 sha never legibility-judged'
input_space: 'unit-06 RAISE10-raised PDF 10ad5e30f6e6 (PDF-RAISE10-U6-ravi-R21) legibility; aspect: post-raise smallest balloon/caption at phone width'
completes_star_pair: true
skill_path: plans/job_types/_skills/PDF-LEGIBILITY.skill.md
step_stamps_missing: true
held_minutes: 0
input_sha: 69e0efaf5b6c2cdae151049e9c8956d83dbdd184
skill_sha: db4120f88ba20e3b84344d4039c17ad3b4bb57e172931774d2da8ca0b04d7a68
critique:
- pass: 1
  by: sprint0845m
  at: '2026-12-18T13:52:36+00:00'
  verdict: clean
  note: 'pass1 sprint0845m, 2 critique iterations: iter1 pre-mint fill pair diff only side/inbox/targets, identical objective/source/scope, neutral mint-written plans/context/units/unit-06/unit-06-raise10-ravi-r21-record.txt
    pdf_sha 10ad5e30f6e6 (no self-id path), deps RAISE10-U6-ravi-R21+ASSEMBLE REG6+4 SEG-IMAGE all DONE, maker Production-0617 in chain_makers, panel_ids from SEG-IMAGE pages.json 10 panels; iter2 post-mint
    mint_critique audit p0 clean both, identical input_sha 69e0efaf5b6c, pdfinfo 4pp PatrickHand-Regular only, raised sha never legibility-judged (grep only producer). Pass2 owed by noema (non-minting side)
    before CLAIMABLE.'
  side: ravi
- pass: 2
  by: noema-pipeline-next0635
  at: '2026-12-18T13:58:28+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN: PDF-LEGIBILITY-U6-noema-R46 pri1 v17 ravi-minted post-raise aspect; identical input_sha 69e0efaf5b6c both copies same objective/source/scope/panel_ids, source pins 7/7
    oid exact fresh (STANDARDS.draft 0223e06e current), deps RAISE10-U6-ravi-R21 DONE + ASSEMBLE-U6-ravi-REG6 DONE + SEG-IMAGE U6S1 R4-R/S2-S4 PROD DONE, mint-written record carries raised pdf_sha 10ad5e30
    and pdf_binding record-sha-full references it (no ASSEMBLE record), panel_ids 10 lettered 0 silent 4 pages, chain_makers filled maker Production-0617, target_files incl hq_note PDF-LEGIBILITY-U6-noema-R46.files/submit.md
    and every output deliverable path, targets side-disjoint absent fresh, held_on empty, pass1 clean present, no MISSING, skill_sha db4120f88ba2 injected-body verified recomputed equal both copies; PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-18T13:52:21+00:00 PLANNED->PENDING minted
- 2026-12-18T13:58:28+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next0635
- 2026-12-18T14:02:03+00:00 CLAIMABLE->CLAIMED by Learning-0847
- 2026-12-18T14:23:37+00:00 CLAIMED->KILLED passed kill_at 2026-12-18T14:22:03+00:00 (20 min)
- 2026-12-18T14:32:13+00:00 KILLED->CLAIMABLE inputs ready reactivate noema-pipeline-next0690 attempts 0->1 claim fields cleared cause claim-expiry kill Learning-0847 claimed 2026-12-18T14:02:03+00:00 no
  seal by kill_at 14:22:03Z checklist target absent fresh, change main-pipeline execution renders cold next push within kill window never merge partial, pair ravi-R46 DONE identical input_sha, skill injected-body
  verified, sources 7/7 oid exact fresh, fresh head b3e7b749 scan 350 recent-round (1104 instances) movable Ravi seal 0 PENDING FRESH-CHECK U6 R48 pair + orphan R47 pass2-flagged CLAIMABLE 0 CLAIMED 0
- 2026-12-18T14:34:00+00:00 CLAIMABLE->CLAIMED by noema-pipeline-next0695
- 2026-12-18T14:34:00+00:00 CLAIMED->RUNNING renders 4 pages width400 read cold cover score withheld captions legible phone size
- 2026-12-18T14:34:00+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/checklist.json 10/10 pass fail_count 0 verdict pass caption_px 8.06 normalised 21.77 vs V43 min 9 sole
  PatrickHand-Regular embedded subset pdf_sha 10ad5e30f6e6b9d0a65485c16366da3cd27b811de9128f134f3fd9065f0bd6fb
- ? 2026-12-18T14:35:50+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-pipeline-next0700 non-maker, seal sampled 5 claims 0 wrong renders cold
  : pair ravi-R46 DONE identical input_sha 69e0efaf; checklist pdf_sha 10ad5e30 bound to mint-written raise10 record and sha256 recomputed from unit-06.pdf; 10/10 lettered panels pass fail_count 0 verdict
    pass panel_ids equal fill 0 silent; caption_px 8.06 at width 400 normalised 21.77 vs V43 min 9 lettering PatrickHand-Regular not banned; renders viewed cold 4 pages cover score withheld captions legible
    phone size dark-on-white below plates (houseboat-cutter size-age-speed, three dimensions, slot-machine, house-cluster, no truncation) sole PatrickHand-Regular embedded subset
- 2026-12-18T14:39:08+00:00 IN_REVIEW->DONE
held_since: ''
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
claimed_head: ''
kill_at: ''
killed_count: 1
seal_output: plans/job_instances/PDF-LEGIBILITY-U6-noema-R46/checklist.json
side_review:
  by: noema-pipeline-next0700
  verdict: 'yes'
  evidence: pair ravi-R46 DONE identical input_sha 69e0efaf; checklist pdf_sha 10ad5e30 bound to mint-written raise10 record and sha256 recomputed from unit-06.pdf; 10/10 lettered panels pass fail_count
    0 verdict pass panel_ids equal fill 0 silent; caption_px 8.06 at width 400 normalised 21.77 vs V43 min 9 lettering PatrickHand-Regular not banned; renders viewed cold 4 pages cover score withheld captions
    legible phone size dark-on-white below plates (houseboat-cutter size-age-speed, three dimensions, slot-machine, house-cluster, no truncation) sole PatrickHand-Regular embedded subset
  at: '2026-12-18T14:35:50+00:00'
side_reviews:
- by: noema-pipeline-next0700
  verdict: 'yes'
  at: '2026-12-18T14:35:50+00:00'
reviewed_at: '2026-12-18T14:39:08+00:00'
review_wait_minutes: 5.1
review:
  by: ravi-testb-agent
  verdict: 'yes'
  evidence: checks 6/6 rerun exit0; 10/10 panels pass fail_count 0; pdf sha256 10ad5e30 recomputed match 4pp; caption_px 8.06 normalised 21.77 vs V43 min 9 PatrickHand sole; render-2 viewed legible; partner
    ravi-R46 same input identical pass DONE
  at: '2026-12-18T14:39:08+00:00'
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
