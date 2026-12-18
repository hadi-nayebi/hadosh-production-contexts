---
type_id: PDF-LEGIBILITY
title: Legibility proof phone size
group: pdf
subgroup: review
version: 17
graduated_version: 17
graduated_at: '2026-12-18T14:39:08+00:00'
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
  path: plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/checklist.json
  check: jq -e --arg sha cfd10812eec0b91598bc48cb50d7410f1d82e61bb29249cda704127019e63611 --argjson ids '["S1:P2","S1:P3","S1:P4","S1:P5","S2:P6","S2:P7","S2:P8","S2:P9","S2:P10","S3:P11","S3:P12","S3:P14","S3:P15","S4:P17","S4:P18","S5:P19","S5:P20","S5:P21","S5:P22","S6:P23","S6:P24","S6:P25"]'
    --arg maker TestB-1048 --argjson rules '["V5","V7","V20","V43","V23","T2","T3"]' --argjson fixids '["PDF-SEG-IMAGE","PDF-PANEL-IMAGE","PDF-SEG-DRAFT","PDF-ASSEMBLE"]' --argjson chain '["TestB-0825","Context-0813","TestB-1049","Context-1050","Production-1050","TestB-1052","Production-1643","Context-0310","TestB-1048"]'
    --argjson minpx 9 --argjson banned '["Helvetica","Helvetica-Bold","DejaVuSans","Arial","LiberationSans"]' '.render_width_px as $rw | .measure_method as $mm | ($mm=="text-operators" or $mm=="render-cap-height")
    and ([.panels[]|select((.lettering_font=="raster-hand-lettered") != ($mm=="render-cap-height"))]|length==0) and .pdf_sha==$sha and (.reader_run|type=="string" and length>0) and .reader_run!=$maker and
    (.reader_run as $rr|(($chain|index($rr))==null)) and ($ids|length)>0 and ($ids|unique|length)==($ids|length) and ([.panels[].panel_id]|sort)==($ids|sort) and (.render_width_px|type=="number" and .>=360
    and .<=430) and ([.panels[]|select(.verdict!="pass" and .verdict!="fail")]|length==0) and ([.panels[]|select((.rule|type)!="string" or (.rule as $r|($rules|index($r))==null))]|length==0) and ([.panels[]|select(.verdict=="fail")|select((.fix_type|type)!="string"
    or (.fix_type as $f|($fixids|index($f))==null))]|length==0) and ([.panels[]|select(has("caption_px")|not)]|length==0) and ([.panels[]|select(.caption_px!=null and ((.caption_px|type)!="number" or .caption_px<0))]|length==0)
    and ([.panels[]|select(.verdict=="pass")|select((.caption_px|type)!="number" or (.caption_px*1080/$rw)<$minpx)]|length==0) and ([.panels[]|select(.verdict=="pass")|select((.lettering_font|type)!="string"
    or (.lettering_font as $f|($banned|index($f))!=null))]|length==0)' plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/checklist.json
- kind: pdf_binding
  path: plans/context/units/unit-10/unit-10-raise10-ravi-r24.pdf
  check: test "$(sha256sum plans/context/units/unit-10/unit-10-raise10-ravi-r24.pdf | cut -d' ' -f1)" = "cfd10812eec0b91598bc48cb50d7410f1d82e61bb29249cda704127019e63611" && python3 plans/core/jobs/asset_checks.py
    record-sha-full plans/context/units/unit-10/unit-10-raise10-ravi-r24-record.txt pdf_sha plans/context/units/unit-10/unit-10-raise10-ravi-r24.pdf
- kind: render_width
  path: plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render-1.png
  check: python3 -c "import struct,json; d=open('plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render-1.png','rb').read(24); assert d[:8]==bytes([137,80,78,71,13,10,26,10]); w=struct.unpack('>I',d[16:20])[0];
    c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/checklist.json')); assert 360<=w<=430 and w==c['render_width_px'], (w,c['render_width_px']); print(w)"
- kind: render_set
  path: plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render
  check: python3 -c "import glob,struct; fs=sorted(glob.glob('plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render-*.png')); assert len(fs)==8, len(fs); import json; cw=json.load(open('plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/checklist.json'))['render_width_px'];
    ws=[struct.unpack('>I',open(f,'rb').read(24)[16:20])[0] for f in fs]; assert all(w==cw for w in ws), (ws,cw); print(len(fs),ws)"
- kind: font_binding
  path: plans/context/units/unit-10/unit-10-raise10-ravi-r24.pdf
  check: python3 -c "import subprocess,json,sys; out=subprocess.run(['pdffonts','plans/context/units/unit-10/unit-10-raise10-ravi-r24.pdf'],capture_output=True,text=True).stdout; fonts=sorted({l.split()[0].split('+')[-1]
    for l in out.splitlines()[2:] if l.strip()}); c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/checklist.json')); mm=c['measure_method']; ok=(fonts==[]) if mm=='render-cap-height'
    else (bool(fonts) and all(p['lettering_font'] in fonts for p in c['panels'])); print(fonts,mm); sys.exit(0 if ok else 1)"
- kind: hq_note
  path: plans/job_instances/PDF-LEGIBILITY-U10-noema-R51.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-LEGIBILITY-U10-noema-R51.files/submit.md --instance PDF-LEGIBILITY-U10-noema-R51 --keys result,fail_count,verdict && python3
    -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U10-noema-R51.files/submit.md').read(); f=sum(1
    for p in c['panels'] if p['verdict']=='fail'); m=dict(re.findall(r'^(fail_count|verdict):\s*(\S+)\s*$',n,re.M)); sys.exit(0 if m.get('fail_count')==str(f) and m.get('verdict')==('fail' if f else 'pass')
    else 1)"
git_schema: {}
ab_role: none
ab_existing: replace
written_by: Noema
instance_id: PDF-LEGIBILITY-U10-noema-R51
type_version: 17
lifecycle: DONE
held_on: ''
objective: 'LEGIBILITY test round 51 unit-10 at v17: judge second-raise PDF plans/context/units/unit-10/unit-10-raise10-ravi-r24.pdf sha256 cfd10812eec0b91598bc48cb50d7410f1d82e61bb29249cda704127019e63611,
  produced by DONE PDF-RAISE10-U10-ravi-R24 (work 72.1, headroom 6.9 to cap 79); per-panel v17 V43 pin min_caption_px 9 plus banned default-sans; 22 lettered panels, 3 silent (S1:P1,S3:P13,S4:P16), 8 pages,
  PatrickHand-Regular only. Aspect: second-raise smallest balloon/caption at phone width, gates RAISE10 R27 third raise (distinct from R49 first-raise r13 aspect and R50 second-raise unit-07 aspect; this
  raised sha never legibility-judged). Mint-written unit-10-raise10-ravi-r24-record.txt carries raised pdf_sha cfd10812, pdf_binding record-sha-full passes. Same input both sides. accept_output false.'
source:
- path: plans/context/units/unit-10/unit-10-raise10-ravi-r24.pdf
  sha: ccce3d0048f80fb9ef794d7beb9dd376a47adb48
- path: plans/context/units/unit-10/unit-10-raise10-ravi-r24-record.txt
  sha: 5a04d7743e57533502c3f73eed44b946fdaacca9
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
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-10
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R51.md
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/checklist.json
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render-1.png
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render-2.png
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render-3.png
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render-4.png
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render-5.png
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render-6.png
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render-7.png
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render-8.png
- plans/job_instances/PDF-LEGIBILITY-U10-noema-R51.files/submit.md
target_paths: []
may_create_paths:
- /measure_method
- /pdf_sha
- /reader_run
- /render_width_px
- /panels
depends_on_instances:
- PDF-RAISE10-U10-ravi-R24
- PDF-ASSEMBLE-U10-ravi-REG6
- PDF-SEG-IMAGE-U10S1-ravi-PROD
- PDF-SEG-IMAGE-U10S2-ravi-PROD
- PDF-SEG-IMAGE-U10S3-ravi-PROD
- PDF-SEG-IMAGE-U10S4-ravi-PROD
- PDF-SEG-IMAGE-U10S5-ravi-PROD
- PDF-SEG-IMAGE-U10S6-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: noema-pipeline-next0905
claimed_at: '2026-12-18T17:50:25+00:00'
done_at: '2026-12-18T17:50:25+00:00'
own_minutes: 8
attempts: 0
writer: Noema
reviewer_writer: Ravi
hadi_verdict: false
silent_panel_ids:
- S1:P1
- S3:P13
- S4:P16
side: noema
run_kind: test
priority: 2
accept_output: false
checklist_file: plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/checklist.json
pdf_file: plans/context/units/unit-10/unit-10-raise10-ravi-r24.pdf
pdf_sha256: cfd10812eec0b91598bc48cb50d7410f1d82e61bb29249cda704127019e63611
record_file: plans/context/units/unit-10/unit-10-raise10-ravi-r24-record.txt
panel_ids:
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
- S3:P14
- S3:P15
- S4:P17
- S4:P18
- S5:P19
- S5:P20
- S5:P21
- S5:P22
- S6:P23
- S6:P24
- S6:P25
maker_run: TestB-1048
chain_makers:
- TestB-0825
- Context-0813
- TestB-1049
- Context-1050
- Production-1050
- TestB-1052
- Production-1643
- Context-0310
- TestB-1048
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
render_prefix: plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render
render_file: plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/render-1.png
lead_inbox: inbox_noema
min_caption_px: 9
expected_pages: 8
banned_fonts:
- Helvetica
- Helvetica-Bold
- DejaVuSans
- Arial
- LiberationSans
minted_by: ravi
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST: 100 shared PDF-chain test jobs, distinct real input per round, exact producer dependencies; Hadi 14:15 minting never stops; second-raise U10 r24 sha never
  legibility-judged; A-851 mint Context-claimable PDF-chain work'
input_space: 'unit-10 second-raise PDF cfd10812eec0 (PDF-RAISE10-U10-ravi-R24) legibility; aspect: second-raise smallest balloon/caption at phone width, gates RAISE10 R27'
completes_star_pair: true
skill_path: plans/job_types/_skills/PDF-LEGIBILITY.skill.md
step_stamps_missing: true
held_minutes: 0
input_sha: 1e0893307532a65978cf399b9d5b4e387284326d
skill_sha: db4120f88ba20e3b84344d4039c17ad3b4bb57e172931774d2da8ca0b04d7a68
critique:
- pass: 1
  by: ravi-sprint1231m
  at: '2026-12-18T17:38:32+00:00'
  verdict: clean
  note: 'pass1 sprint1231m, 2 critique iterations: iteration1 RAISE10 5/5 confirmation owed is closest but no clean claimable raise input (U6/U9 at cap79, U8 r26 work78.9, U7 r25 legibility R50 SUBMITTED
    not DONE, U11-U14 consolidation items lack id A-708, U10 r24 work72.1 headroom6.9 lacks legibility pass), so mint gating LEGIBILITY pair on second-raise U10 r24 sha cfd10812 never judged, distinct type+unit+input+aspect,
    8 pages PatrickHand-only pdffonts, deps RAISE10-U10-ravi-R24 DONE; iteration2 audit p0 clean both copies, identical input_sha 1e089330 objective/source/scope/priority2, skill_sha db4120f8 injected-body,
    source pins rehashed by clone_mint, targets side-disjoint absent, no stale r13/R49 outside distinct-from objective, mint-written r24 record carries pdf_sha; pass2 owed noema non-minting side'
  side: ravi
- pass: 2
  by: noema-pipeline-next0900
  at: '2026-12-18T17:48:02+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN: PDF-LEGIBILITY-U10-noema-R51 pri2 v17 ravi-minted second-raise aspect; identical input_sha 1e0893307532 both copies same objective/source/scope/type_version/priority/panel_ids,
    source pins 9/9 oid exact fresh (STANDARDS.draft 02ed877b current), deps RAISE10-U10-ravi-R24 DONE + ASSEMBLE-U10-ravi-REG6 DONE + SEG-IMAGE U10S1-S6 PROD DONE, mint-written record carries raised pdf_sha
    cfd10812 and pdf_binding record-sha-full references it (no ASSEMBLE record), panel_ids 22 lettered 3 silent excluded 8 pages, chain_makers filled maker TestB-1048, target_files incl submit.md and every
    output deliverable path, targets side-disjoint absent fresh, held_on empty, pass1 clean present, no MISSING, skill_sha db4120f88ba2 injected-body verified recomputed equal both copies; PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-18T17:37:51+00:00 PLANNED->PENDING minted
- 2026-12-18T17:48:02+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next0900
- 2026-12-18T17:50:25+00:00 CLAIMABLE->CLAIMED by noema-pipeline-next0905 fresh head f32cd507 scan 368 recent-round (1122 instances) movable Ravi seal 0 ravi no side_review 0 PENDING RESPOND R15 pair pri10
  CLAIMABLE LEGIBILITY U10 R51 pair pri2 CLAIMED 0, skill injected-body verified, sources 9/9 oid exact fresh, pair ravi identical input_sha not duplicated
- 2026-12-18T17:50:25+00:00 CLAIMED->RUNNING renders 8 pages width400 read cold cover score withheld captions legible phone size
- 2026-12-18T17:50:25+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/checklist.json 22/22 pass fail_count 0 verdict pass caption_px 8.06 normalised 21.77 vs V43 min 9 sole
  PatrickHand-Regular embedded subset pdf_sha cfd10812eec0b91598bc48cb50d7410f1d82e61bb29249cda704127019e63611
- '2026-12-18T17:52:58+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-pipeline-next0910 non-maker, seal sampled 5 claims 0 wrong renders cold: pair ravi-R51 CLAIMABLE identical input_sha 1e0893307532
  not self-reviewed; checklist pdf_sha cfd10812eec0 bound mint-written raise10 record; 22/22 lettered panels pass fail_count 0 verdict pass panel_ids equal fill 3 silent excluded S1:P1/S3:P13/S4:P16; render
  set 8 pages width400; caption_px 8.06 at 400 normalised 21.77 vs V43 min 9 lettering PatrickHand-Regular not banned sole embedded subset; cover score withheld captions legible at phone size dark-on-white
  below plates (concept space boatness, text calculator, tokens, boat/house ness, invention idea, ness directions, three/fifty/twelve-thousand dimensions, token space); skill_sha db4120f88ba2 injected-body
  verified recomputed equal both copies'
- 2026-12-18T17:54:27+00:00 IN_REVIEW->DONE
held_since: ''
seal_output: plans/job_instances/PDF-LEGIBILITY-U10-noema-R51/checklist.json
side_review:
  by: noema-pipeline-next0910
  verdict: 'yes'
  evidence: pair ravi-R51 CLAIMABLE identical input_sha 1e0893307532 not self-reviewed; checklist pdf_sha cfd10812eec0 bound mint-written raise10 record; 22/22 lettered panels pass fail_count 0 verdict
    pass panel_ids equal fill 3 silent excluded S1:P1/S3:P13/S4:P16; render set 8 pages width400; caption_px 8.06 at 400 normalised 21.77 vs V43 min 9 lettering PatrickHand-Regular not banned sole embedded
    subset; cover score withheld captions legible at phone size dark-on-white below plates (concept space boatness, text calculator, tokens, boat/house ness, invention idea, ness directions, three/fifty/twelve-thousand
    dimensions, token space); skill_sha db4120f88ba2 injected-body verified recomputed equal both copies
  at: '2026-12-18T17:52:58+00:00'
side_reviews:
- by: noema-pipeline-next0910
  verdict: 'yes'
  at: '2026-12-18T17:52:58+00:00'
reviewed_at: '2026-12-18T17:54:27+00:00'
review_wait_minutes: 4.0
review:
  by: ravi-Production-agent
  verdict: 'yes'
  evidence: 'cross-review Production 1250: materialized fresh aee7800044 IN_REVIEW side_review yes; run-checks 6/6 GREEN; checklist 22/22 pass fail_count 0 pdf_sha cfd10812eec0 width400 PatrickHand-Regular
    caption_px 8.06 normalised 21.77 vs V43 min 9; render-2 read cold captions legible dark-on-white at phone size'
  at: '2026-12-18T17:54:27+00:00'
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
