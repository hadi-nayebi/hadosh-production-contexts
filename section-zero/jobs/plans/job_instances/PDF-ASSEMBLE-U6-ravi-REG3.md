---
type_id: PDF-ASSEMBLE
title: Assemble unit PDF
group: pdf
subgroup: production
version: 13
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
review_method: non-maker reruns python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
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
  path: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf
  check: python3 plans/core/jobs/pdf_checks.py assembled plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf --pages 4 --require-page1 score,changes,gaps
- kind: sha_record
  path: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt
  check: python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt pdf_sha plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf
- kind: segment_coverage
  path: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt
  check: 'grep -Fxq ''segment_ids: ["S1","S2","S3","S4"]'' plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt && jq -e --argjson ids ''["S1","S2","S3","S4"]'' ''(((.segments // .) | map(.id)) == $ids
    and ($ids|length)>0)'' plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json && python3 -c ''import json,sys; ids=["S1","S2","S3","S4"]; files=["plans/job_instances/PDF-SEG-IMAGE-U6S1-ravi-R4-R/pages.json","plans/job_instances/PDF-SEG-IMAGE-U6S2-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U6S3-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U6S4-ravi-PROD/pages.json"];
    docs=[json.load(open(f)) for f in files]; ok=len(ids)>0 and len(ids)==len(files) and [d.get("segment") for d in docs]==ids and all(d.get("panel_count")==len(d.get("panel_ids",[])) for d in docs) and
    sum(d["panel_count"] for d in docs)==10; sys.exit(0 if ok else 1)'''
- kind: scene_lines
  path: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf
  check: python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
- kind: panel_map
  path: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/panel_map.json
  check: python3 -c 'import subprocess,sys; files=["plans/job_instances/PDF-SEG-IMAGE-U6S1-ravi-R4-R/pages.json","plans/job_instances/PDF-SEG-IMAGE-U6S2-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U6S3-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U6S4-ravi-PROD/pages.json"];
    sys.exit(subprocess.call([sys.executable,"plans/core/jobs/pdf_checks.py","panel-map","plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/panel_map.json","--segments","plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json","--pages",",".join(files),"--pdf","plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf","--map-name","panel_map.json","--record","plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt"]))'
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-ASSEMBLE-U6-ravi-REG3-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_ravi/PDF-ASSEMBLE-U6-ravi-REG3-submit.md --instance PDF-ASSEMBLE-U6-ravi-REG3 --keys result
- kind: score_source
  path: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt
  check: 'test "$(grep -c ''^score_source: '' plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt)" = 1 && test "$(sed -n ''s/^score_source: //p'' plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt
    | tr -d ''\n'' | sha256sum | cut -d'' '' -f1)" = "b172d49349018ffb20e2d188ce00c7df9a96018aa829dbef2878cfc161e53164" && sed -n ''s/^score_source: //p'' plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt
    | jq -e ''.unit == 6'' >/dev/null'
- kind: caption_font
  path: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf
  check: python3 -c "import subprocess,sys,re; out=subprocess.run(['pdffonts','plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf'],capture_output=True,text=True).stdout; rows=[l for l in out.splitlines()[2:]
    if l.strip()]; fonts=sorted({l.split()[0].split('+')[-1] for l in rows}); emb=all(re.findall(r'\b(yes|no)\b',l)[:2]==['yes','yes'] for l in rows); print(fonts,'emb-sub',emb); sys.exit(0 if fonts==['PatrickHand-Regular']
    and emb else 1)"
git_schema: {}
written_by: Noema
instance_id: PDF-ASSEMBLE-U6-ravi-REG3
type_version: 13
lifecycle: DONE
held_on: ''
objective: 'REGRESSION (graduated PDF-ASSEMBLE v13, no star, accept_output false): regression round 3 on the same unit-06 input as REG1 (A-138-fixed: segments_file PDF-SEGMENT-U6-ravi-PROD + matching ravi-PROD
  SEG-IMAGE pages), deliberately changed objective: caption_font pinned from standard V44 pdf_caption_font = PatrickHand-Regular (approved Unit 1 hand-lettering font, file plans/context/units/unit-01/fonts/PatrickHand-Regular.ttf)
  instead of the unsourced DejaVuSans default, which PDF-LEGIBILITY v16 bans (V5) so every assembled PDF failed legibility by construction (U10 R8 25/25 font fails). This PDF feeds the Unit 6 stamp packet
  (FRESH-CHECK + LEGIBILITY on one sha -> STAMP80). Same input + same font pin both sides. Embed the font from plans/context/units/unit-01/fonts/PatrickHand-Regular.ttf (matplotlib pdf.fonttype 42 yields
  subset PatrickHand-Regular, verified).'
source:
- path: plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
  sha: 3a7e141575a744ed378ad021ef4f18e38bd8f312
- path: plans/job_instances/PDF-SEG-IMAGE-U6S1-ravi-R4-R/pages.json
  sha: b8cad0b23ec270ac980845c85c7c096ed6c42824
- path: plans/job_instances/PDF-SEG-IMAGE-U6S2-ravi-PROD/pages.json
  sha: 52d2b2481de198549151541a600ecc1e1337df7c
- path: plans/job_instances/PDF-SEG-IMAGE-U6S3-ravi-PROD/pages.json
  sha: 9c9bc6577d9187ea86ae67b440fb9d6447ae8dea
- path: plans/job_instances/PDF-SEG-IMAGE-U6S4-ravi-PROD/pages.json
  sha: ae8a866182a95dae15eface2484d81ddf1f9928a
- path: plans/context/STANDARDS.draft.json
  sha: adc2efa65dbe670ad9ad9750bf4a9a50335ef394
- path: plans/context/units/unit-01/fonts/PatrickHand-Regular.ttf
  sha: fb45ccdbd344ab7f9f4ae98792521405e48cda3e
- path: plans/context/STANDARDS.draft.json
  sha: 3622f907a3e72433bbb7a1d5d481c367b995f712
scope:
  video: section-zero
  unit: unit-06
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3.md
- plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf
- plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt
- plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/panel_map.json
- plans/hq/inbox_ravi/PDF-ASSEMBLE-U6-ravi-REG3-submit.md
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
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U6-ravi-PROD
- PDF-SEG-IMAGE-U6S1-ravi-R4-R
- PDF-SEG-IMAGE-U6S2-ravi-PROD
- PDF-SEG-IMAGE-U6S3-ravi-PROD
- PDF-SEG-IMAGE-U6S4-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-0104
claimed_at: '2026-12-17T06:06:06+00:00'
done_at: '2026-12-17T06:08:35+00:00'
own_minutes: 2.5
attempts: 0
writer: Ravi
reviewer_writer: Ravi
run_kind: test
accept_output: false
expected_pages: 4
panel_count: 10
segment_ids:
- S1
- S2
- S3
- S4
pages_files:
- plans/job_instances/PDF-SEG-IMAGE-U6S1-ravi-R4-R/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U6S2-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U6S3-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U6S4-ravi-PROD/pages.json
segments_file: plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
unit_num: 6
score_source_json: '{"unit":6,"ver":"v5","raw":81.4,"score":79.0,"label":"held≤79","fresh":"unverified (no fresh_status json with sha)","fresh_same_pdf":false,"narration":true,"stamped":false,"pdf_sha256":"be18a76ebd1f095ed713cf54b0a20c11c14d7e6e2d39778d7858c3284f6e9abc","why":["visuals
  not stamped → cap 79"]}'
score_source_sha256: b172d49349018ffb20e2d188ce00c7df9a96018aa829dbef2878cfc161e53164
side: ravi
lead_inbox: inbox_ravi
priority: 15
caption_font: PatrickHand-Regular
hadi_exception: 'Hadi 2026-12-16 23:38-23:42 PDF focus: all 14 PDF-system types tested incl graduated, first block next two rounds both sides in git within the hour, real owed input, regression earns no
  star, FAIL reopens type (proposal to Noema, not settled)'
input_space: unit-06 whole unit, caption_font PatrickHand-Regular (V44) - first assembly with sourced lettering font
pdf_file: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf
record_file: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt
panel_map_file: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/panel_map.json
same_input_reason: REG1 ran with unsourced DejaVuSans caption pin that LEGIBILITY bans; REG3 changes only caption_font to V44 so the Unit 6 stamp packet can pass
input_sha: dce1191e6269e3f24ad2a3a7dffdf552a91eac18
history:
- 2026-12-17T06:05:53+00:00 PLANNED->PENDING minted
- 2026-12-17T06:06:01+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-17T06:06:06+00:00 CLAIMABLE->CLAIMED by TestB-0104
- 2026-12-17T06:08:35+00:00 CLAIMED->RUNNING
- 2026-12-17T06:08:35+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf
- 2026-12-17T06:11:08+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
- '2026-12-17T06:40:46+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> check-review: review deadline 30m exceeded: submitted 2026-12-17T06:08:35+00:00, age 32m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-17T06:40:48+00:00 IN_REVIEW->DONE
kill_at: '2026-12-17T06:26:06+00:00'
skill_path: plans/job_types/_skills/PDF-ASSEMBLE.skill.md
skill_sha: 9cd0b787182ef8a1af8e82046ef35126b7daff933b03bf45d684bb256e474e30
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
seal_output: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: checks 8/8, page2 viewed 5/10 hand captions mixed kind
  at: '2026-12-17T06:11:08+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-17T06:11:08+00:00'
reassigned_from: noema-cross-review
reassigned_to: check-review
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-17T06:08:35+00:00, age 32m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-17T06:40:46+00:00'
reassign_check_evidence:
- check pdf exit 0
- check sha_record exit 0
- check segment_coverage exit 0
- check scene_lines exit 0
- check panel_map exit 0
- check hq_note exit 0
- check score_source exit 0
- check caption_font exit 0
- sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2
- sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt 86ddd3792db9a8e7cf2281efb94ae861c8339f78c919bf3ee9aeff27800312eb
- sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt 86ddd3792db9a8e7cf2281efb94ae861c8339f78c919bf3ee9aeff27800312eb
- sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2
- sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/panel_map.json db7b04ba2d183385830adb41c1de484d71a3494f9162b6bdd7e28985d1345d84
- sha256 plans/hq/inbox_ravi/PDF-ASSEMBLE-U6-ravi-REG3-submit.md 6ffdb62cfd1aa13e5beb44bb3be188ef624b7c5eb02c09844f0ba507716d0988
- sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt 86ddd3792db9a8e7cf2281efb94ae861c8339f78c919bf3ee9aeff27800312eb
- sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2
- sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2
reviewed_at: '2026-12-17T06:40:48+00:00'
review_wait_minutes: 32.2
review:
  by: check-review
  verdict: 'yes'
  evidence: 'check-review after review-deadline reassignment from noema-cross-review (age 32m > 30m): deliverable checks rerun verbatim green + output hashes recomputed; check pdf exit 0; check sha_record
    exit 0; check segment_coverage exit 0; check scene_lines exit 0; check panel_map exit 0; check hq_note exit 0; check score_source exit 0; check caption_font exit 0; sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf
    430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2; sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt 86ddd3792db9a8e7cf2281efb94ae861c8339f78c919bf3ee9aeff27800312eb; sha256
    plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt 86ddd3792db9a8e7cf2281efb94ae861c8339f78c919bf3ee9aeff27800312eb; sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2;
    sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/panel_map.json db7b04ba2d183385830adb41c1de484d71a3494f9162b6bdd7e28985d1345d84; sha256 plans/hq/inbox_ravi/PDF-ASSEMBLE-U6-ravi-REG3-submit.md 6ffdb62cfd1aa13e5beb44bb3be188ef624b7c5eb02c09844f0ba507716d0988;
    sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/record.txt 86ddd3792db9a8e7cf2281efb94ae861c8339f78c919bf3ee9aeff27800312eb; sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2;
    sha256 plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf 430976d4821ab4af7edf955ab086e9a448d78fbecca3acc83b9da087e68338d2'
  at: '2026-12-17T06:40:48+00:00'
---
# PDF-ASSEMBLE — Assemble unit PDF
## 1. Start
Assemble unit PDF. Ready when: PDF-SEG-IMAGE for every segment AND PDF-SEGMENT segments.json AND score_source pinned at mint for <unit_num> (score_source_json + score_source_sha256 fills, same pin both round sides; mint STOP if either fill is empty or the sha does not hash the JSON); assembling before the segment plan exists is refused at claim, not improvised. No dependency on UNIT-SCORE or PDF-FINAL100: both sit downstream of the assembled PDF, so either edge cycles and no new unit PDF can ever assemble (r-861). Mint STOP on duplicate segment_ids, on segment_ids not equal to the segment ids of segments_file in order, and on a segment in segments_file with no scene_id/id or a duplicate scene id (scene id = scene_id else id); no mint-time scene count or id list is carried, the checker re-reads segments_file. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise; panel_map_file is the concrete path <record_file dir>/panel_map.json (never a <pdf_sha> template — r10 problem 1: a template target admits neither the honest file nor a wrong one), pre-created at mint as {panel_id: null} for every panel in segments_file PDF order with target_paths exactly ['/<panel_id>', ...] in that order and may_create_paths [] (r10 problem 2: target_paths are JSON pointers, never directories; filling null values seals inside target_paths, any key add/remove refuses at the deliverable-5 recompute, not at commit_check — r11 minor, wording fixed v11). (~1 min)
2. Assemble PDF in segment_ids story order, each segment exactly once; page 1 carries score/changes/gaps from the mint-pinned score_source_json fill (never re-run pdfscore in this step: it reads ambient unit-PDF state that differs per VM and same-input rounds diverged on page 1 in R1 and R2, r-1047): score, raw and label copied verbatim from the pinned JSON (a null score before any storyboard PDF exists is copied as score pending first assembly, never invented or borrowed from a UNIT-SCORE record), changes = its why[] lines, gaps = why[] plus fresh/label state; the exact pinned JSON is written into the record file as the whole line `score_source: <score_source_json>` so deliverable 7 hashes that exact line against score_source_sha256 and the reviewer samples page 1 against the pin - marker words alone are not the values; expected_pages = 1 + ceil(panel_count / panels_per_page) derived at mint, panel_count summed from pages[].panel_ids lengths across the depends_on PDF-SEG-IMAGE pages_files (pages_files fill copied at mint in segment_ids order from those instances; segment_coverage check recomputes segment order and the panel_count sum from the sealed pages files, never an unnamed number), panels_per_page from injected visual standards, STOP if that standard is missing; emit into the PDF text layer exactly one whole line `scene: <scene_id>` per segment in segment order, the id being that segment's scene_id else its id read from segments_file (PDF-SEGMENT producer, one scene per segment, never invented by the worker, never a mint-time list), so `pdf_checks.py scene-lines <pdf_file> --expect-ids-from <segments_file>` passes at assembly and the PDF-FINAL100/UNIT-PDF gates pass on these bytes, not after the stamp cycle; write record file with pdf_sha: full sha256 line and segment_ids: <segment_ids> exact line (JSON array literal, story order); emit the panel map in the same seal commit by running the deliverable-5 check command with --emit appended inside its argument list (the check derives the pages csv from the single pages_files fill at run time — r10 problem 3: no second pages_files_csv copy exists to diverge; --map-name panel_map.json fixes the concrete minted basename and --record binds record_file pdf_sha to sha256(pdf_file), so map+record+PDF are one bound triple); the map is exactly {panel_id: content_sha256} in PDF order, hash over beat_ids + lettering words + panel image_sha — words AND picture, r-868 — never hand-written: the deliverable check recomputes it from segments_file + pages_files, so UNIT-SYNC-PDF old/new maps are producer records, not claims (old/new lookup is by the minted panel_map_file path at each assembly's seal sha, the pdf_sha binding lives in record_file). Declared segment order is machine-checked; that the PDF pages truly follow it is reviewer-judged against the segment images. (~6 min) Caption font pinned (v12, r-1079): every typed caption/page-1 text uses exactly the minted caption_font fill (same pin both round sides, default DejaVuSans), embedded subset, no other font in the PDF; caption_font deliverable check reads pdffonts and refuses any font set other than exactly [<caption_font>] with every font object embedded+subset (emb yes sub yes; v13 r13-2: v12 read names only, unembedded base-14 Helvetica passed and renders differently without the font; duplicate subset objects of the same font dedupe, r13-3; caption_font pin canonical pdffonts name form and same-round equality gated at mint in jobs.py, r13-1/r13-3) (v11 named no font: same input produced Helvetica on one side, DejaVuSans on the other, U8/U10/U14 vs U9/U12 — ambiguous type, 5th star held until pinned). Typed captions are provisional against the approved raster hand-lettered balloons (calibration D31); pinning makes rounds comparable, it does not claim the typed form is the approved form.
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted caption font other than minted caption_font, a second font in pdffonts, or the pinned font unembedded/unsubsetted (emb/sub no, r13-2), wrong page count, page 1 missing score/changes/gaps, sha record not matching PDF, duplicate/missing/reordered segment_ids line, duplicate segment_ids in the minted fill itself, scene lines not equal to the segment scene ids of segments_file (invented ids such as scene: banana / scene: potato at the right count, wrong order, short or duplicate list, segment with no scene_id/id, duplicate scene ids in segments_file), line-less PDF, hand-written/stale panel map (hash not recomputing from segments+pages), reordered/empty panel map, panel map basename not panel_map.json, record pdf_sha not equal sha256(pdf), panel_map key add/remove (refused at deliverable-5 recompute), score_source line not exactly the mint-pinned JSON, pin sha not hashing the pinned JSON, or pinned JSON unit field not equal to unit_num (ambient re-run divergence and wrong-unit pin copy both seal in v10, refused v11; plants watchdog1118: honest exit 0, wrong-unit/fabricated-no-unit/ambient exit 1) and empty note refuse; planted duplicate-segment assembly at the same page count passed v3, a line-less v4-compliant PDF passed v4 (scene emission owed, v5 deliverable) and banana/potato at the right count passed the v5 count-bound check (id list now bound by --expect-ids-from, re-read from segments_file at check time, not reviewer-sampled).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-ASSEMBLE@v13 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause; a scene-lines refusal is fixed in this assembly's emission (this type is the emission owner), never by editing segments_file or inventing ids — segments_file missing/sha-mismatched or carrying missing/duplicate scene ids is HELD held_on that file, naming its PDF-SEGMENT producer. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
