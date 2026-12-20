---
type_id: PDF-LEGIBILITY
title: Legibility proof phone size
group: pdf
subgroup: review
version: 18
style_examples: true
status: draft-for-review
graduated_version: 17
graduated_at: '2026-12-18T18:28:26+00:00'
kind: atomic
children: []
owner: lane
role: reviewer
default_lane: reviewer
side_chats:
- builder
- reviewer
filter_tags:
- pdf
- forward
- transcript-or-pdf-ready
ready_when: 'anchor mode (v12, r-1079): approved anchor PDF pinned by its approval record (STAMPS/APPROVED sha) with mint-written record_file carrying that pdf_sha pin and panel_ids minted page-qualified
  anchor-p<page>, no producer instance needed; OR depends_on PDF-ASSEMBLE instance DONE at sha (its record_file pdf_sha pin is read by the pdf_binding check, v7 r7-1) AND PDF-SEG-IMAGE pages_files DONE
  at shas (panel_ids producer, segment-qualified); reader is not maker (chain_makers/maker_run fill refuses match at claim)'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: held_on input missing, frozen span, maker would review own work
inputs:
- 'anchor mode: approved PDF + approval-record sha pin + mint-written record_file (pdf_sha) + anchor-p<page> panel_ids (v12)'
- PDF-ASSEMBLE instance DONE at sha + its record_file (pdf_sha pin, read in pdf_binding v7)
- PDF-SEG-IMAGE pages_files DONE at shas (panel_ids minted from pages[].panel_ids, segment-qualified)
output: 'legibility checklist naming every panel pass or fail with rule and fix type, bound to the PDF-ASSEMBLE record pdf_sha pin; submit note carries fail_count (no-lettering nulls excluded, v18) and
  verdict bound to the checklist for the consumer gate (v7 r7-2); ab_role none (v8, r8-1): never creates a variant, judges only the current PDF named by the record pdf_sha pin, and its verdict binds that
  pdf_sha only — a variant PDF is judged by its own instance minted against that variant record, never by this base verdict'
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
info_flow: transcript->PDF
compartment: unit
ab_role: none
ab_existing: replace
deliverables:
- kind: checklist
  path: plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/checklist.json
  check: jq -e --arg sha b9b91e981e420c1c3e021e1c129ce268b75adb7c58b014c8c4fda1f680420248 --argjson ids "$(cat plans/job_instances/PDF-LEGIBILITY-U7-noema-R57.files/panel_ids.txt)" --arg maker approved-anchor
    --argjson rules '["V5","V7","V20","V43","V23","T2","T3"]' --argjson fixids '["PDF-SEG-IMAGE","PDF-PANEL-IMAGE","PDF-SEG-DRAFT","PDF-ASSEMBLE"]' --argjson chain '[]' --argjson minpx 9 --argjson banned
    '["Helvetica","Helvetica-Bold","DejaVuSans","Arial","LiberationSans"]' '.render_width_px as $rw | .measure_method as $mm | ($mm=="text-operators" or $mm=="render-cap-height") and ([.panels[]|select((.lettering_font=="raster-hand-lettered")
    != ($mm=="render-cap-height"))]|length==0) and .pdf_sha==$sha and (.reader_run|type=="string" and length>0) and .reader_run!=$maker and (.reader_run as $rr|(($chain|index($rr))==null)) and ($ids|length)>0
    and ($ids|unique|length)==($ids|length) and ([.panels[].panel_id]|sort)==($ids|sort) and (.render_width_px|type=="number" and .>=360 and .<=430) and ([.panels[]|select(.verdict!="pass" and .verdict!="fail")]|length==0)
    and ([.panels[]|select((.rule|type)!="string" or (.rule as $r|($rules|index($r))==null))]|length==0) and ([.panels[]|select(.verdict=="fail")|select((.fix_type|type)!="string" or (.fix_type as $f|($fixids|index($f))==null))]|length==0)
    and ([.panels[]|select(has("caption_px")|not)]|length==0) and ([.panels[]|select(.caption_px!=null and ((.caption_px|type)!="number" or .caption_px<0))]|length==0) and ([.panels[]|select(.verdict=="pass")|select(if
    .caption_px==null then (.no_lettering!=true or .lettering_font!="raster-hand-lettered" or $mm!="render-cap-height") else ((.caption_px|type)!="number" or (.caption_px*1080/$rw)<$minpx or .no_lettering==true)
    end)]|length==0) and ([.panels[]|select(has("no_lettering") and (.no_lettering|type)!="boolean")]|length==0) and ([.panels[]|select(.no_lettering==true)|select(.caption_px!=null or .verdict!="pass"
    or .lettering_font!="raster-hand-lettered" or $mm!="render-cap-height")]|length==0) and ([.panels[]|select(.verdict=="pass")|select((.lettering_font|type)!="string" or (.lettering_font as $f|($banned|index($f))!=null))]|length==0)'
    plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/checklist.json
- kind: pdf_binding
  path: plans/context/units/unit-07/unit-07-ravi-v17.pdf
  check: test "$(sha256sum plans/context/units/unit-07/unit-07-ravi-v17.pdf | cut -d' ' -f1)" = "b9b91e981e420c1c3e021e1c129ce268b75adb7c58b014c8c4fda1f680420248" && python3 plans/core/jobs/asset_checks.py
    record-sha-full plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/anchor-record.txt pdf_sha plans/context/units/unit-07/unit-07-ravi-v17.pdf
- kind: render_width
  path: plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-1.png
  check: python3 -c "import struct,json; d=open('plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-1.png','rb').read(24); assert d[:8]==bytes([137,80,78,71,13,10,26,10]); w=struct.unpack('>I',d[16:20])[0];
    c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/checklist.json')); assert 360<=w<=430 and w==c['render_width_px'], (w,c['render_width_px']); print(w)"
- kind: render_set
  path: plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render
  check: python3 -c "import glob,struct; fs=sorted(glob.glob('plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-*.png')); assert len(fs)==22, len(fs); import json; cw=json.load(open('plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/checklist.json'))['render_width_px'];
    ws=[struct.unpack('>I',open(f,'rb').read(24)[16:20])[0] for f in fs]; assert all(w==cw for w in ws), (ws,cw); print(len(fs),ws)"
- kind: font_binding
  path: plans/context/units/unit-07/unit-07-ravi-v17.pdf
  check: python3 -c "import subprocess,json,sys; out=subprocess.run(['pdffonts','plans/context/units/unit-07/unit-07-ravi-v17.pdf'],capture_output=True,text=True).stdout; fonts=sorted({l.split()[0].split('+')[-1]
    for l in out.splitlines()[2:] if l.strip()}); c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/checklist.json')); mm=c['measure_method']; ok=(fonts==[]) if mm=='render-cap-height' else
    (bool(fonts) and all(p['lettering_font'] in fonts for p in c['panels'])); print(fonts,mm); sys.exit(0 if ok else 1)"
- kind: hq_note
  path: plans/job_instances/PDF-LEGIBILITY-U7-noema-R57.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-LEGIBILITY-U7-noema-R57.files/submit.md --instance PDF-LEGIBILITY-U7-noema-R57 --keys result,fail_count,verdict && python3
    -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U7-noema-R57.files/submit.md').read(); f=sum(1
    for p in c['panels'] if p['verdict']=='fail' and not (p.get('no_lettering') is True and p.get('caption_px') is None)); m=dict(re.findall(r'^(fail_count|verdict):\s*(\S+)\s*$',n,re.M)); sys.exit(0 if
    m.get('fail_count')==str(f) and m.get('verdict')==('fail' if f else 'pass') else 1)"
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-LEGIBILITY-U7-noema-R57
type_version: 18
lifecycle: DONE
held_on: ''
objective: 'LEGIBILITY anchor round R57 unit-07, noema side: judge the Hadi final-100 PDF plans/context/units/unit-07/unit-07-ravi-v17.pdf sha256 b9b91e981e420c1c3e021e1c129ce268b75adb7c58b014c8c4fda1f680420248
  pinned in plans/context/units/unit-07/STAMPS.md, anchor mode, 22 pages anchor-p1..anchor-p22, min_caption_px 9. Same input both sides. accept_output false. Calibration anchor on final sha, no legibility
  record on b9b91e98 yet.'
source:
- path: plans/context/units/unit-07/unit-07-ravi-v17.pdf
  sha: 4bd907fab27804ded6cbb361217468f4e500d9a8
- path: plans/job_instances/PDF-LEGIBILITY-U7-ravi-R57/anchor-record.txt
  sha: 0c79e60c3225e98a825a14c4228947e10a9c7740
- path: plans/context/units/unit-07/STAMPS.md
  sha: e6ebfe4f5110ed410b569e9ff79f219e462f5e37
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
scope:
  video: section-zero
  unit: unit-07
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57.md
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/checklist.json
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-1.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-2.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-3.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-4.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-5.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-6.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-7.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-8.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-9.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-10.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-11.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-12.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-13.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-14.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-15.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-16.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-17.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-18.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-19.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-20.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-21.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-22.png
- plans/job_instances/PDF-LEGIBILITY-U7-noema-R57.files/submit.md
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
claimed_by: Context-2358
claimed_at: '2026-12-20T05:00:03+00:00'
maker_run: Context-2358
held_since: ''
held_minutes: 0
done_at: '2026-12-20T05:06:02+00:00'
own_minutes: 6.0
attempts: 0
writer: ''
reviewer_writer: ''
checklist_file: plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/checklist.json
pdf_file: plans/context/units/unit-07/unit-07-ravi-v17.pdf
pdf_sha256: b9b91e981e420c1c3e021e1c129ce268b75adb7c58b014c8c4fda1f680420248
record_file: plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/anchor-record.txt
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
chain_makers: []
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
render_prefix: plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render
render_file: plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/render-1.png
lead_inbox: inbox_noema
min_caption_px: 9
expected_pages: 22
banned_fonts:
- Helvetica
- Helvetica-Bold
- DejaVuSans
- Arial
- LiberationSans
side: noema
run_kind: test
priority: 1
hadi_exception: 'Hadi 2026-12-17 12:35-12:42 EST main chat: mint ALL star-farming test rounds for every ungraduated PDF-chain type at once, now (all of them, not two or three at a time); renews Hadi 2026-12-16
  23:38-23:50 mint-all and D67 reservoir'
skill_path: plans/job_types/_skills/PDF-LEGIBILITY.skill.md
accept_output: false
pdf_sha: b9b91e981e420c1c3e021e1c129ce268b75adb7c58b014c8c4fda1f680420248
flaw_checks:
- name: panel-ids-count-matches-pdf-pages
  check: panel id count equals the pinned PDF page count
input_sha: 7ddcf27db712cd70431c94d2c2bc406490c65810
skill_sha: db4120f88ba20e3b84344d4039c17ad3b4bb57e172931774d2da8ca0b04d7a68
critique:
- pass: 1
  by: mint-a1568
  at: '2026-12-20T04:29:03+00:00'
  verdict: clean
  note: pass1 minter audit p0 clean; FINAL anchor input exists at sha in STAMPS, same source both sides, panel_ids count = PDF pages, objective same except side, accept_output false, no hold
- pass: 2
  by: critic-a1568-p2
  at: '2026-12-20T04:33:27+00:00'
  verdict: clean
  note: 'pass2 independent: audit p1 clean; recomputed sha256 unit-07-ravi-v17.pdf=b9b91e98..248 matches pdf_sha256/pdf_sha/objective/own anchor-record.txt (byte-identical to ravi side, blob 0c79e60c) and
    STAMPS.md FINAL 100 row; pdfinfo 22pp = expected_pages 22 = 22 panel_ids anchor-p1..p22 (panel_ids.txt identical both sides); source list raw-identical to ravi R57, all 4 source blob pins match git
    hash-object; objective identical except side word; target_files 25 all under own id (md+checklist+render-1..22+submit), deliverables id-normalised identical to pair; v18 test PENDING accept_output false
    held_on empty depends_on [] maker approved-anchor chain []; no stale unit/version/round refs (only unit-07/v17/R57)'
minted_by: noema
history:
- 2026-12-20T04:28:00+00:00 PLANNED->PENDING minted
- 2026-12-20T04:35:21+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-20T05:00:03+00:00 CLAIMABLE->CLAIMED by Context-2358
- 2026-12-20T05:06:02+00:00 CLAIMED->RUNNING
- 2026-12-20T05:06:02+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/checklist.json
- 2026-12-20T05:09:31+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent
- 2026-12-20T05:20:07+00:00 review-claim by ravi-sprint-review expires 2026-12-20T05:50:07+00:00
- 2026-12-20T05:21:01+00:00 IN_REVIEW->DONE
kill_at: '2026-12-20T05:20:03+00:00'
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
run_by_other_side: ravi-Context Ravi-only second copy (Hadi 2026-12-19 16:42), claimable 24m
paired_makers:
- Context
- Production
step_stamps_missing: true
seal_output: plans/job_instances/PDF-LEGIBILITY-U7-noema-R57/checklist.json
side_review:
  by: Context-agent
  verdict: 'yes'
  evidence: 'sampled 5 claims: (1) balloons cap 4px pass (2) text pages no_lettering null (3) checks 6/6 exit0 (4) 22 renders present (5) sha pinned; 0/5 wrong; cites @b9b91e981e42'
  at: '2026-12-20T05:09:31+00:00'
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-20T05:09:31+00:00'
reviewed_at: '2026-12-20T05:21:01+00:00'
review_wait_minutes: 15.0
review:
  by: ravi-sprint-review
  verdict: 'yes'
  evidence: sample-5 (1) checks 6/6 exit 0 rerun (2) pdf b9b91e981e42 22pp pdffonts empty sha256 match (3) balloon p3-p17 cap 4px@400 normalised 10.8 > min 9, renders p1,p3,p18 viewed (4) text p1,p2,p19-p22
    no_lettering true caption null fail_count 0 (5) p18 classed cap4 here vs no_lettering in ravi copy, arrow-label page no balloon, ambiguity noted; wrong-count 1/5 within <=1/5
  at: '2026-12-20T05:21:01+00:00'
---

# PDF-LEGIBILITY — Legibility proof phone size

## 1. Start
Legibility proof phone size. Ready when: PDF-ASSEMBLE. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.

## 3. Steps (stamp each step's start time in the job file)
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise; claim compares claiming run id against maker_run/chain_makers and refuses a match (reader is never the maker). rule_ids minted from the injected standards ids (e.g. T1/V5/V7 shape), never free text; fix_type_ids minted from the catalog types a legibility fail can route to (e.g. PDF-SEG-IMAGE), never free text; chain_makers minted as maker_run of the PDF-ASSEMBLE instance plus maker_runs of the PDF-SEG-IMAGE instances whose panels are judged; record_file minted from the PDF-ASSEMBLE instance (its pdf_sha pin; pdf_binding re-reads it, v7 r7-1: a paired swap of pdf+checklist+fill sha refuses against the producer pin); render_prefix/render_file minted and EVERY page render (<render_prefix>-<page>.png, count = expected_pages minted from the ASSEMBLE record) in target_files so render width and panel verdicts are sampled from named artifacts, not self-reported (v10 queueR273: R1/R2 seals carried only render-1 = score page, panel verdicts rested on unlanded renders); banned_fonts minted containing at least the default-sans set [Helvetica, Helvetica-Bold, DejaVuSans, Arial, LiberationSans] (v13 r11-5: v12 mint [Helvetica] let DejaVuSans typed captions pass on size alone against V5 handwritten lettering; typed sans failing legibility until hand lettering lands is the honest verdict, D31); min_caption_px minted by the lead as the standards V43 pdf_lettering_min_cap_px value RAW (cap height in px with the page width normalised to 1080, 9 in STANDARDS.draft.json proposed; v16 MAIN-1800v, Hadi 2026-12-16 17:59 'choose ranges based on studies': sourced range floor 9 / typical 11 from Hadi's LETTERING_STANDARD 10 pt floor on the A4 page + approved U1–U5 measurement, context/standards_research/V22-lettering.md; V22 label_min_px is the video-frame label standard for MG-LABEL and is never a PDF page pin, because a page pin above the approved pages fails Hadi-stamped work by construction), same pin both round sides (score-pin shape, ASSEMBLE v11); the checklist check normalises measured caption_px to 1080p (caption_px*1080/render_width_px) before comparing, so the pin is never pre-scaled by hand and either side may render at any phone width 360-430 (v11 queueR275, r-1077 scale flaw: v10 left the 1080p-to-phone conversion to the minting lead, a judgement call inside a deterministic check). A mint whose injected standards carry no numeric V43 STOPs naming that gap instead of inventing a threshold in the type. Anchor mode (v12, r-1079 calibration): mint writes record_file {pdf_sha: <approval-record pin>} so pdf_binding binds unchanged, panel_ids = anchor-p<page> for every page, maker_run = approved-anchor, chain_makers = [], expected_pages = anchor page count; min_caption_px source named in objective (standards V43 proposed, itself anchor-derived from the approved U1–U5 balloons, v16) — an anchor round minted before that derivation is a measurement round, its verdict binds the measurement, never a quality pass/fail of the approved unit. (~1 min)
2. Render pages at phone size with pdftoppm (poppler) `pdftoppm -png -scale-to-x <render_width_px> -scale-to-y -1 <pdf_file> <render_prefix>` and read the renders; balloon coverage; contrast. Checklist schema: {pdf_sha, reader_run, render_width_px: actual PNG width rendered at (360-430, bound to every landed render PNG width by render_width/render_set checks, v13 r11-2), measure_method: top-level field (v13 r11-3: schema text placed it inside panels[] while the check read top level, two honest readers diverged), panels:[{panel_id, verdict: pass|fail, rule: one of minted rule_ids cited, fix_type: one of minted fix_type_ids, required on fail, lettering_font: PDF BaseFont name of the caption lettering (pdffonts / text operators), caption_px: measured caption cap height in px at render_width_px, null only when the panel carries no caption lettering at all, no_lettering: explicit true marker required on a panel with no caption lettering at all, absent or false on every lettered panel (v18)}]}; measure_method (v12, r-1079): text-operators when the PDF carries a text layer (caption font size in pt x render_width_px / page width in pt, read from the PDF text operators, lettering_font = PDF BaseFont name), render-cap-height when pdffonts is empty / no text layer (approved anchors are fully raster, hand-lettered balloons on the art: lettering_font = raster-hand-lettered, caption_px = cap height in px of the smallest balloon lettering measured on the landed phone render at render_width_px, same normalisation caption_px*1080/render_width_px against min_caption_px); checklist check refuses raster-hand-lettered under text-operators and any other lettering_font under render-cap-height, so the method cannot be claimed without the font shape that proves it; font_binding deliverable (v13 r11-1) runs pdffonts on pdf_file itself: render-cap-height requires an empty font list (typed PDF claiming raster evades banned_fonts in v12), text-operators requires every panel lettering_font present in the PDF font list; verdict pass with caption_px null refuses unless the panel carries explicit no_lettering: true with lettering_font raster-hand-lettered under measure_method render-cap-height (v18: approved anchors carry no-lettering text/title pages beside balloon pages, so a truthful null must pass while an invented number must not be needed; a lettered panel with caption_px null and no marker, no_lettering on a numeric-caption or verdict-fail panel, a non-boolean no_lettering, or no_lettering under text-operators all refuse, and fail_count excludes no-lettering nulls); verdict pass with caption_px normalised to 1080p (caption_px*1080/render_width_px) below minted min_caption_px, or lettering_font in minted banned_fonts (default sans, e.g. Helvetica — V5 handwritten lettering standard), refuses in the checklist check (v10 queueR273: R2 same PDF, ravi reader pass 12/12, noema reader fail 12/12 at measured ~4.8px — no numeric threshold existed anywhere, verdict was unbound judgement; r-1063 major agreed); pdf_sha is bound to the real pdf_file by the pdf_binding check, not only to the fill; pdf_sha256 fill is unquoted 64-hex (sha256 by design, renamed v9 queueR271: mint pin-form gate refuses 64-hex *_sha fills, watchdog1203; record key and checklist field stay pdf_sha), panel_ids fill is a JSON array literal, panel_id is segment-qualified on assembled PDFs, anchor-p<page> in anchor mode (v13 r11-4). Anchor rounds scale with pages (U4 anchor 29 pages/renders/measurements): estimate bucket 10 kill 20 from v13, never the v12 5/10 that made an honest anchor round unkillable-in-budget. (~6 min)
3. Seal (1 min): final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance:`, `result:`, `fail_count: <n>` and `verdict: pass|fail` lines, fail_count/verdict machine-bound to the checklist (v7 r7-2; fail_count counts verdict-fail panels excluding no-lettering nulls, v18) so the consumer mint gates on them; a fail verdict routes by the checklist fix_type and PDF-RAISE10/PDF-STAMP80 must refuse verdict fail (consumer half, Ravi types)..

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted verdict outside pass/fail, rule BANANA or V55 (not in minted rule_ids), fix_type BANANA or invented FOO-BAR (not in minted fix_type_ids), fail without a minted fix_type, reader_run in chain_makers, render_file PNG width outside 360-430, empty or duplicate panel_ids, empty reader_run, reader_run == maker_run, render_width_px outside phone range, pdf_sha not matching pdf_file, pass verdict with caption_px normalised to 1080p below min_caption_px (planted, v16 pin: 3px at width 400 = 8.1 at 1080 refuses against min 9; 4px at 400 = 10.8 passes; same caption at width 360 and 430 judges identically), pass with caption_px null and no no_lettering marker (lettered panel, null caption), pass with caption_px null + no_lettering true under text-operators or with a typed lettering_font, no_lettering true with numeric caption_px or verdict fail, non-boolean no_lettering, planted no-lettering pass (caption_px null + no_lettering true + raster-hand-lettered + render-cap-height) accepted and excluded from fail_count (v18), pass with banned lettering_font, measure_method outside text-operators|render-cap-height, raster-hand-lettered under text-operators, typed lettering_font under render-cap-height, panel missing caption_px, render count != expected_pages, a page render width outside 360-430 or != checklist render_width_px (width-lie: 430 renders claimed 360 normalising a fail to pass, r11-2), typed PDF claiming render-cap-height/raster-hand-lettered or text-operators lettering_font absent from pdffonts (r11-1), measure_method inside panels[] only (r11-3) and empty note refuse; planted banana rule + empty reader + duplicate panel passed v3 exit 0; v4 regex refused real T1/V5/V7 while BANANA passed (inverted, now minted rule_ids).

## 5. Report + git stamp
Subject: `<instance_id> change`
Trailers: `Job-Type: PDF-LEGIBILITY@v18` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: Report readiness stage, evidence, claimed_at/done_at.

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Kill value is kill_at_minutes 20 (2x size_bucket 10; v15: section 6 literal was stale bucket-5 value, front matter/step 2 already kill 20 since v13).
