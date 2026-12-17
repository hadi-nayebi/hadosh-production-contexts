---
type_id: PDF-ASSEMBLE
title: Assemble unit PDF
group: pdf
subgroup: production
version: 14
status: draft-for-review
graduated_version: 12
graduated_at: '2026-12-16T18:57:33+00:00'
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: 'depends_on PDF-SEG-IMAGE instances DONE at shas for every segment AND page-1 score source pinned at mint: score_source_json + score_source_sha256 fills carry the exact `python3 plans/context/pdfscore.py
  <unit_num>` JSON the lead ran at mint (the only PDF score source; pdfscore reads ambient unit-PDF state that differs per VM, so the worker never re-runs it in-step — R1/R2 same-input rounds diverged on
  page 1 only, r-1047; no downstream score/stamp type is a dependency, either edge cycles) AND PDF-SEGMENT segments.json DONE at sha (segments_file producer: segment order + scene ids, one scene per segment,
  scene id = the segment''s scene_id else its id, in segment order, re-read from segments_file at check time, never a mint-time count or id list)'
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
- PDF-SEG-IMAGE instances DONE at shas for every segment in segment_ids (pages_file panel_ids summed = panel_count)
- score_source_json + score_source_sha256 fills pinned at mint from `python3 plans/context/pdfscore.py <unit_num>` run by the minting lead (both round sides pinned to the same JSON+sha; score/label/raw
  copied verbatim from the pin, null score on first assembly copied as pending, never invented, never re-run in-step)
- PDF-SEGMENT segments.json DONE at sha (segments_file; segment_ids are its segment ids in its order, and the scene list is each segment's scene_id else its id in segment order, re-read from segments_file
  at check time)
output: 'assembled PDF opens, page count from panels_per_page, page 1 carries score changes gaps, text layer carries exactly one whole line scene: <scene_id> per segment, the ids equal in order to each
  segment''s scene_id else id in segments_file (pdf_checks.py scene-lines --expect-ids-from <segments_file> exits 0; no invented, duplicate, missing or reordered ids), sha256 recorded in record file (pdf_sha
  key) for LEGIBILITY/FRESH binding, and panel_map.json (concrete minted path beside record_file, pre-created at mint with every panel_id key null in PDF order) emitted in the same seal commit: exactly
  {panel_id: content_sha256} in PDF order, content hash over beat_ids + lettering words + panel image_sha, recomputed by pdf_checks.py panel-map from segments_file + pages_files so a hand-written map refuses
  (PJ-PANELMAP-1, r-868)'
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: non-maker reruns python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
  on the sealed PDF (ids equal each segment's scene_id else id, in segment order) and samples 5 claims from report; pass only if <=1/5 wrong, with evidence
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
- pdf_file
- record_file
- expected_pages
- panel_count
- segment_ids
- pages_files
- segments_file
- unit_num
- panel_map_file
- lead_inbox
- score_source_json
- score_source_sha256
- caption_font
compartment: unit
info_flow: transcript->PDF
deliverables:
- kind: pdf
  path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf
  check: python3 plans/core/jobs/pdf_checks.py assembled plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf --pages 4 --require-page1 score,changes,gaps
- kind: sha_record
  path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt
  check: python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt pdf_sha plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf
- kind: segment_coverage
  path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt
  check: 'grep -Fxq ''segment_ids: ["S1","S2","S3","S4","S5"]'' plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt && jq -e --argjson ids ''["S1","S2","S3","S4","S5"]'' ''(((.segments // .) | map(.id))
    == $ids and ($ids|length)>0)'' plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json && python3 -c ''import json,sys; ids=["S1","S2","S3","S4","S5"]; files=["plans/job_instances/PDF-SEG-IMAGE-U9S1-ravi-R3/pages.json","plans/job_instances/PDF-SEG-IMAGE-U9S2-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U9S3-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U9S4-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U9S5-ravi-PROD/pages.json"];
    docs=[json.load(open(f)) for f in files]; ok=len(ids)>0 and len(ids)==len(files) and [d.get("segment") for d in docs]==ids and all(d.get("panel_count")==len(d.get("panel_ids",[])) for d in docs) and
    sum(d["panel_count"] for d in docs)==12; sys.exit(0 if ok else 1)'''
- kind: scene_lines
  path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf
  check: python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
- kind: panel_map
  path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/panel_map.json
  check: python3 -c 'import subprocess,sys; files=["plans/job_instances/PDF-SEG-IMAGE-U9S1-ravi-R3/pages.json","plans/job_instances/PDF-SEG-IMAGE-U9S2-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U9S3-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U9S4-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U9S5-ravi-PROD/pages.json"];
    sys.exit(subprocess.call([sys.executable,"plans/core/jobs/pdf_checks.py","panel-map","plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/panel_map.json","--segments","plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json","--pages",",".join(files),"--pdf","plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf","--map-name","panel_map.json","--record","plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt"]))'
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-ASSEMBLE-U9-ravi-REG5-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/PDF-ASSEMBLE-U9-ravi-REG5-submit.md --instance PDF-ASSEMBLE-U9-ravi-REG5 --keys result
- kind: score_source
  path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt
  check: 'test "$(grep -c ''^score_source: '' plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt)" = 1 && test "$(sed -n ''s/^score_source: //p'' plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt
    | tr -d ''\n'' | sha256sum | cut -d'' '' -f1)" = "8ab3742ee7ea1a809c12807e508c6d3aaf04b6e218bd61c3bc2e21da11a7e822" && sed -n ''s/^score_source: //p'' plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt
    | jq -e ''.unit == 9'' >/dev/null'
- kind: caption_font
  path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf
  check: python3 -c "import subprocess,sys,re; out=subprocess.run(['pdffonts','plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf'],capture_output=True,text=True).stdout; rows=[l for l in out.splitlines()[2:]
    if l.strip()]; fonts=sorted({l.split()[0].split('+')[-1] for l in rows}); emb=all(re.findall(r'\b(yes|no)\b',l)[:2]==['yes','yes'] for l in rows); print(fonts,'emb-sub',emb); sys.exit(0 if fonts==['PatrickHand-Regular']
    and emb else 1)"
git_schema: {}
written_by: Noema
instance_id: PDF-ASSEMBLE-U9-ravi-REG5
type_version: 14
lifecycle: DONE
held_on: ''
objective: 'V44 ASSEMBLE unit-09 (Hadi 2026-12-17 02:12-02:15 PDF push: every unit PDF within hours): assemble the whole unit from one consistent DONE ravi chain (segments_file PDF-SEGMENT-U9-ravi-R6, SEG-IMAGE
  PDF-SEG-IMAGE-U9S1-ravi-R3, PDF-SEG-IMAGE-U9S2-ravi-PROD, PDF-SEG-IMAGE-U9S3-ravi-PROD, PDF-SEG-IMAGE-U9S4-ravi-PROD, PDF-SEG-IMAGE-U9S5-ravi-PROD), caption_font PatrickHand-Regular per standard V44,
  embedded subset, no other font; A-212: U+2192 is absent from PatrickHand - draw caption text through font_pin_check.safe_text (-> ASCII) or the build_unit_pdf.py vector overlay, never a blank glyph; verify
  with python3 plans/core/jobs/font_pin_check.py --glyphs <pdf> (strict) or --overlay-ok for overlay renders. Use plans/core/pdf/build_unit_pdf.py (standard S9) if present.'
source:
- path: plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
  sha: 589593996184f63b2319c49a0c17a88c38c2d8de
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
- path: plans/context/STANDARDS.json
  sha: 2054fc45701a34dd4173a8a690a77ea0ead0348d
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
- path: plans/context/units/unit-01/fonts/PatrickHand-Regular.ttf
  sha: fb45ccdbd344ab7f9f4ae98792521405e48cda3e
scope:
  video: section-zero
  unit: unit-09
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5.md
- plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf
- plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt
- plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/panel_map.json
- plans/hq/inbox_ravi/PDF-ASSEMBLE-U9-ravi-REG5-submit.md
target_paths:
- /P1
- /P2
- /P3
- /P4
- /P5
- /P6
- /P7
- /P8
- /P9
- /P10
- /P11
- /P12
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U9-ravi-R6
- PDF-SEG-IMAGE-U9S1-ravi-R3
- PDF-SEG-IMAGE-U9S2-ravi-PROD
- PDF-SEG-IMAGE-U9S3-ravi-PROD
- PDF-SEG-IMAGE-U9S4-ravi-PROD
- PDF-SEG-IMAGE-U9S5-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Production-0400
claimed_at: '2026-12-17T09:01:42+00:00'
done_at: '2026-12-17T09:04:41+00:00'
own_minutes: 3.0
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: ravi
run_kind: test
priority: 5
pdf_file: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf
record_file: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt
expected_pages: 4
panel_count: 12
segment_ids:
- S1
- S2
- S3
- S4
- S5
pages_files:
- plans/job_instances/PDF-SEG-IMAGE-U9S1-ravi-R3/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U9S2-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U9S3-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U9S4-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U9S5-ravi-PROD/pages.json
segments_file: plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
unit_num: 9
panel_map_file: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/panel_map.json
lead_inbox: inbox_ravi
score_source_json: '{"unit":9,"ver":"v4","raw":91.0,"score":79.0,"label":"held≤79","fresh":"unverified (no fresh_status json with sha)","fresh_same_pdf":false,"narration":true,"stamped":false,"pdf_sha256":"a46f5d65bec209109a3062554a6edff129052d0867b4b48b765104d07ab912ab","why":["visuals
  not stamped → cap 79"]}'
score_source_sha256: 8ab3742ee7ea1a809c12807e508c6d3aaf04b6e218bd61c3bc2e21da11a7e822
caption_font: PatrickHand-Regular
input_space: unit-09 whole unit, caption_font PatrickHand-Regular (V44), ravi chain
hadi_exception: 'Hadi 2026-12-17 02:12-02:15 PDF push: every PDF job minted into a full reservoir now, all unit PDFs within a few hours; Hadi 2026-12-16 23:38-23:42 PDF focus (test inputs are real owed
  production)'
accept_output: false
same_input_reason: PDF-ASSEMBLE-U9-ravi-R2 assembled this input without the V44 font pin (Helvetica/DejaVuSans, banned by LEGIBILITY V5); REG5 changes only caption_font to PatrickHand-Regular and adds the
  A-212 glyph rule
input_sha: 475e68ab84abd00609d2d1747b17122d127a4b1c
critique:
- pass: 1
  by: W2-ravi
  at: '2026-12-17T07:46:35+00:00'
  verdict: clean
  note: 'pass1 mint critique: deps DONE, source blob shas match tree, segment_ids==segments_file in order, panel sum==target_paths, expected_pages=1+ceil(n/4), score pin sha+unit ok, caption_font PatrickHand-Regular
    (V44), held_on empty, sibling same-round copy identical on source/pages/segments/pin/font/ids; page-1 text needs A-212 U+2192 substitution (objective names font_pin_check.safe_text / overlay + --glyphs
    check)'
  side: ravi
- pass: 2
  by: noema-queueR385
  at: '2026-12-17T08:50:07+00:00'
  verdict: clean
  note: 'pass2 noema queueR385: 9/9 source blob pins match fresh tree (segments+5 pages+standards+draft+font), pair noema REG5 exists, v14=type_version, caption_font PatrickHand-Regular V44 + A-212 glyph
    route in objective, held_on empty. Clean.'
  side: noema
minted_by: ravi
history:
- 2026-12-17T07:30:20+00:00 PLANNED->PENDING minted
- 2026-12-17T08:58:42+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-17T09:01:42+00:00 CLAIMABLE->CLAIMED by Production-0400
- 2026-12-17T09:04:41+00:00 CLAIMED->RUNNING
- 2026-12-17T09:04:41+00:00 RUNNING->SUBMITTED output unit-09.pdf 4pp 12 panels PatrickHand-Regular embedded subset pdf_sha 6c5ca92d7633 checks 8/8 overlay-ok exit0
- 2026-12-17T09:07:26+00:00 SUBMITTED->IN_REVIEW side-review yes by Production-agent
- '2026-12-17T09:38:55+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> check-review: review deadline 30m exceeded: submitted 2026-12-17T09:04:41+00:00, age 34m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-17T09:38:56+00:00 IN_REVIEW->DONE
kill_at: '2026-12-17T09:21:42+00:00'
skill_path: plans/job_types/_skills/PDF-ASSEMBLE.skill.md
skill_sha: 9cd0b787182ef8a1af8e82046ef35126b7daff933b03bf45d684bb256e474e30
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
seal_output: unit-09.pdf 4pp 12 panels PatrickHand-Regular embedded subset pdf_sha 6c5ca92d7633 checks 8/8 overlay-ok exit0
side_review:
  by: Production-agent
  verdict: 'yes'
  evidence: checks 8/8; PDF sha 6c5ca92d 4p 12 panels PatrickHand only; F4 font wording A-271
  at: '2026-12-17T09:07:26+00:00'
side_reviews:
- by: Production-agent
  verdict: 'yes'
  at: '2026-12-17T09:07:26+00:00'
reassigned_from: noema-cross-review
reassigned_to: check-review
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-17T09:04:41+00:00, age 34m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-17T09:38:55+00:00'
reassign_check_evidence:
- check pdf exit 0
- check sha_record exit 0
- check segment_coverage exit 0
- check scene_lines exit 0
- check panel_map exit 0
- check hq_note exit 0
- check score_source exit 0
- check caption_font exit 0
- sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf 6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38
- sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt fb7f41593a295a39d78b554f4ed78bcdeea12f2e75ac43b92210b95778ea1911
- sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt fb7f41593a295a39d78b554f4ed78bcdeea12f2e75ac43b92210b95778ea1911
- sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf 6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38
- sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/panel_map.json a1e5d96744ecb27316d3eedccbb84181ac50b50535d6ee7c285b186dc7ca1ded
- sha256 plans/hq/inbox_ravi/PDF-ASSEMBLE-U9-ravi-REG5-submit.md cd7142411d007f817381307e693e8fc6a66557289d7d92e0227d6b452f1d09af
- sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt fb7f41593a295a39d78b554f4ed78bcdeea12f2e75ac43b92210b95778ea1911
- sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf 6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38
reviewed_at: '2026-12-17T09:38:56+00:00'
review_wait_minutes: 34.2
review:
  by: check-review
  verdict: 'yes'
  evidence: 'check-review after review-deadline reassignment from noema-cross-review (age 34m > 30m): deliverable checks rerun verbatim green + output hashes recomputed; check pdf exit 0; check sha_record
    exit 0; check segment_coverage exit 0; check scene_lines exit 0; check panel_map exit 0; check hq_note exit 0; check score_source exit 0; check caption_font exit 0; sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf
    6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38; sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt fb7f41593a295a39d78b554f4ed78bcdeea12f2e75ac43b92210b95778ea1911; sha256
    plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt fb7f41593a295a39d78b554f4ed78bcdeea12f2e75ac43b92210b95778ea1911; sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf 6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38;
    sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/panel_map.json a1e5d96744ecb27316d3eedccbb84181ac50b50535d6ee7c285b186dc7ca1ded; sha256 plans/hq/inbox_ravi/PDF-ASSEMBLE-U9-ravi-REG5-submit.md cd7142411d007f817381307e693e8fc6a66557289d7d92e0227d6b452f1d09af;
    sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt fb7f41593a295a39d78b554f4ed78bcdeea12f2e75ac43b92210b95778ea1911; sha256 plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf 6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38'
  at: '2026-12-17T09:38:56+00:00'
---
# PDF-ASSEMBLE — Assemble unit PDF
## 1. Start
Assemble unit PDF. Ready when: PDF-SEG-IMAGE for every segment AND PDF-SEGMENT segments.json AND score_source pinned at mint for <unit_num> (score_source_json + score_source_sha256 fills, same pin both round sides; mint STOP if either fill is empty or the sha does not hash the JSON); assembling before the segment plan exists is refused at claim, not improvised. No dependency on UNIT-SCORE or PDF-FINAL100: both sit downstream of the assembled PDF, so either edge cycles and no new unit PDF can ever assemble (r-861). Mint STOP on duplicate segment_ids, on segment_ids not equal to the segment ids of segments_file in order, and on a segment in segments_file with no scene_id/id or a duplicate scene id (scene id = scene_id else id); no mint-time scene count or id list is carried, the checker re-reads segments_file. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise; panel_map_file is the concrete path <record_file dir>/panel_map.json (never a <pdf_sha> template — r10 problem 1: a template target admits neither the honest file nor a wrong one), pre-created at mint as {panel_id: null} for every panel in segments_file PDF order with target_paths exactly ['/<panel_id>', ...] in that order and may_create_paths [] (r10 problem 2: target_paths are JSON pointers, never directories; filling null values seals inside target_paths, any key add/remove refuses at the deliverable-5 recompute, not at commit_check — r11 minor, wording fixed v11). (~1 min)
2. Assemble PDF in segment_ids story order, each segment exactly once; page 1 carries score/changes/gaps from the mint-pinned score_source_json fill (never re-run pdfscore in this step: it reads ambient unit-PDF state that differs per VM and same-input rounds diverged on page 1 in R1 and R2, r-1047): score, raw and label copied verbatim from the pinned JSON (a null score before any storyboard PDF exists is copied as score pending first assembly, never invented or borrowed from a UNIT-SCORE record), changes = its why[] lines, gaps = why[] plus fresh/label state; the exact pinned JSON is written into the record file as the whole line `score_source: <score_source_json>` so deliverable 7 hashes that exact line against score_source_sha256 and the reviewer samples page 1 against the pin - marker words alone are not the values; expected_pages = 1 + ceil(panel_count / panels_per_page) derived at mint, panel_count summed from pages[].panel_ids lengths across the depends_on PDF-SEG-IMAGE pages_files (pages_files fill copied at mint in segment_ids order from those instances; segment_coverage check recomputes segment order and the panel_count sum from the sealed pages files, never an unnamed number), panels_per_page from injected visual standards, STOP if that standard is missing; emit into the PDF text layer exactly one whole line `scene: <scene_id>` per segment in segment order, the id being that segment's scene_id else its id read from segments_file (PDF-SEGMENT producer, one scene per segment, never invented by the worker, never a mint-time list), so `pdf_checks.py scene-lines <pdf_file> --expect-ids-from <segments_file>` passes at assembly and the PDF-FINAL100/UNIT-PDF gates pass on these bytes, not after the stamp cycle; write record file with pdf_sha: full sha256 line and segment_ids: <segment_ids> exact line (JSON array literal, story order); emit the panel map in the same seal commit by running the deliverable-5 check command with --emit appended inside its argument list (the check derives the pages csv from the single pages_files fill at run time — r10 problem 3: no second pages_files_csv copy exists to diverge; --map-name panel_map.json fixes the concrete minted basename and --record binds record_file pdf_sha to sha256(pdf_file), so map+record+PDF are one bound triple); the map is exactly {panel_id: content_sha256} in PDF order, hash over beat_ids + lettering words + panel image_sha — words AND picture, r-868 — never hand-written: the deliverable check recomputes it from segments_file + pages_files, so UNIT-SYNC-PDF old/new maps are producer records, not claims (old/new lookup is by the minted panel_map_file path at each assembly's seal sha, the pdf_sha binding lives in record_file). Declared segment order is machine-checked; that the PDF pages truly follow it is reviewer-judged against the segment images. (~6 min) Caption font pinned (v12, r-1079): every typed caption/page-1 text uses exactly the minted caption_font fill (same pin both round sides, default PatrickHand-Regular (V44 standards caption_font; v14 A-214 stale-default fix)), embedded subset, no other font in the PDF; caption_font deliverable check reads pdffonts and refuses any font set other than exactly [<caption_font>] with every font object embedded+subset (emb yes sub yes; v13 r13-2: v12 read names only, unembedded base-14 Helvetica passed and renders differently without the font; duplicate subset objects of the same font dedupe, r13-3; caption_font pin canonical pdffonts name form and same-round equality gated at mint in jobs.py, r13-1/r13-3) (v11 named no font: same input produced Helvetica on one side, DejaVuSans on the other, U8/U10/U14 vs U9/U12 — ambiguous type, 5th star held until pinned). Typed captions are provisional against the approved raster hand-lettered balloons (calibration D31); pinning makes rounds comparable, it does not claim the typed form is the approved form.
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted caption font other than minted caption_font, a second font in pdffonts, or the pinned font unembedded/unsubsetted (emb/sub no, r13-2), wrong page count, page 1 missing score/changes/gaps, sha record not matching PDF, duplicate/missing/reordered segment_ids line, duplicate segment_ids in the minted fill itself, scene lines not equal to the segment scene ids of segments_file (invented ids such as scene: banana / scene: potato at the right count, wrong order, short or duplicate list, segment with no scene_id/id, duplicate scene ids in segments_file), line-less PDF, hand-written/stale panel map (hash not recomputing from segments+pages), reordered/empty panel map, panel map basename not panel_map.json, record pdf_sha not equal sha256(pdf), panel_map key add/remove (refused at deliverable-5 recompute), score_source line not exactly the mint-pinned JSON, pin sha not hashing the pinned JSON, or pinned JSON unit field not equal to unit_num (ambient re-run divergence and wrong-unit pin copy both seal in v10, refused v11; plants watchdog1118: honest exit 0, wrong-unit/fabricated-no-unit/ambient exit 1) and empty note refuse; planted duplicate-segment assembly at the same page count passed v3, a line-less v4-compliant PDF passed v4 (scene emission owed, v5 deliverable) and banana/potato at the right count passed the v5 count-bound check (id list now bound by --expect-ids-from, re-read from segments_file at check time, not reviewer-sampled).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-ASSEMBLE@v14 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause; a scene-lines refusal is fixed in this assembly's emission (this type is the emission owner), never by editing segments_file or inventing ids — segments_file missing/sha-mismatched or carrying missing/duplicate scene ids is HELD held_on that file, naming its PDF-SEGMENT producer. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
