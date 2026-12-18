---
type_id: PDF-ASSEMBLE
title: Assemble unit PDF
group: pdf
subgroup: production
version: 16
style_examples: true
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
output: 'assembled PDF opens, page count from panels_per_page, page 1 carries the score/changes/gaps markers with values withheld (v15 blindness: no maker score rendered anywhere in the PDF, values only
  in record_file score_source; pdf_checks.py assembled --refuse-maker-score), text layer carries exactly one whole line scene: <scene_id> per segment, the ids equal in order to each segment''s scene_id
  else id in segments_file (pdf_checks.py scene-lines --expect-ids-from <segments_file> exits 0; no invented, duplicate, missing or reordered ids), sha256 recorded in record file (pdf_sha key) for LEGIBILITY/FRESH
  binding, and panel_map.json (concrete minted path beside record_file, pre-created at mint with every panel_id key null in PDF order) emitted in the same seal commit: exactly {panel_id: content_sha256}
  in PDF order, content hash over beat_ids + lettering words + panel image_sha, recomputed by pdf_checks.py panel-map from segments_file + pages_files so a hand-written map refuses (PJ-PANELMAP-1, r-868)'
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: non-maker reruns python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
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
  path: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
  check: python3 plans/core/jobs/pdf_checks.py assembled plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf --pages 4 --require-page1 score,changes,gaps --refuse-maker-score
- kind: sha_record
  path: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt
  check: python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt pdf_sha plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
- kind: segment_coverage
  path: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt
  check: 'grep -Fxq ''segment_ids: ["S1","S2","S3","S4"]'' plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt && jq -e --argjson ids ''["S1","S2","S3","S4"]'' ''(((.segments // .) | map(.id)) == $ids
    and ($ids|length)>0)'' plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json && python3 -c ''import json,sys; ids=["S1","S2","S3","S4"]; files=["plans/job_instances/PDF-SEG-IMAGE-U7S1-ravi-REG9/pages.json","plans/job_instances/PDF-SEG-IMAGE-U7S2-ravi-REG4/pages.json","plans/job_instances/PDF-SEG-IMAGE-U7S3-ravi-REG4/pages.json","plans/job_instances/PDF-SEG-IMAGE-U7S4-ravi-REG3/pages.json"];
    docs=[json.load(open(f)) for f in files]; ok=len(ids)>0 and len(ids)==len(files) and [d.get("segment") for d in docs]==ids and all(d.get("panel_count")==len(d.get("panel_ids",[])) for d in docs) and
    sum(d["panel_count"] for d in docs)==12; sys.exit(0 if ok else 1)'''
- kind: scene_lines
  path: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
  check: python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
- kind: panel_map
  path: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/panel_map.json
  check: python3 -c 'import subprocess,sys; files=["plans/job_instances/PDF-SEG-IMAGE-U7S1-ravi-REG9/pages.json","plans/job_instances/PDF-SEG-IMAGE-U7S2-ravi-REG4/pages.json","plans/job_instances/PDF-SEG-IMAGE-U7S3-ravi-REG4/pages.json","plans/job_instances/PDF-SEG-IMAGE-U7S4-ravi-REG3/pages.json"];
    sys.exit(subprocess.call([sys.executable,"plans/core/jobs/pdf_checks.py","panel-map","plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/panel_map.json","--segments","plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json","--pages",",".join(files),"--pdf","plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf","--map-name","panel_map.json","--record","plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt"]))'
- kind: hq_note
  path: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7.files/submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7.files/submit.md --instance PDF-ASSEMBLE-U7-ravi-REG7 --keys result
- kind: score_source
  path: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt
  check: 'test "$(grep -c ''^score_source: '' plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt)" = 1 && test "$(sed -n ''s/^score_source: //p'' plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt
    | tr -d ''\n'' | sha256sum | cut -d'' '' -f1)" = "a910d89337f6fdf6ee4c69489a4803c6c30deb02960ca48139aee55ed19c412a" && sed -n ''s/^score_source: //p'' plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt
    | jq -e ''.unit == 7'' >/dev/null'
- kind: caption_font
  path: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
  check: python3 -c "import subprocess,sys,re; out=subprocess.run(['pdffonts','plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf'],capture_output=True,text=True).stdout; rows=[l for l in out.splitlines()[2:]
    if l.strip()]; fonts=sorted({l.split()[0].split('+')[-1] for l in rows}); emb=all(re.findall(r'\b(yes|no)\b',l)[:2]==['yes','yes'] for l in rows); print(fonts,'emb-sub',emb); sys.exit(0 if fonts==['PatrickHand-Regular']
    and emb else 1)"
git_schema: {}
written_by: Noema
instance_id: PDF-ASSEMBLE-U7-ravi-REG7
type_version: 16
lifecycle: DONE
held_on: ''
objective: 'REG7 PDF-ASSEMBLE regression unit-07 (accept_output false): first chain assembly of unit-07 from DONE SEG-IMAGE pages S1 REG9 P1-P2, S2 REG4 P3-P4, S3 REG4 P5-P8, S4 REG3 P9-P12 on SEGMENT U7
  R4 segments; unlocks U7 legibility then RAISE10 second round in story order (r-2193/n-2847 agreed U7 first). Same input both sides.'
source:
- path: plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
  sha: 535f10160e38109cd945ade668d23895e5c42672
- path: plans/job_instances/PDF-SEG-IMAGE-U7S1-ravi-REG9/pages.json
  sha: 40929c1c69a6ba2474be6a1a57a19e3f059021e8
- path: plans/job_instances/PDF-SEG-IMAGE-U7S2-ravi-REG4/pages.json
  sha: a719c5e6165b8dc4d8475d11314569b34a1e7a91
- path: plans/job_instances/PDF-SEG-IMAGE-U7S3-ravi-REG4/pages.json
  sha: da2b3ec7e37a2e126b004afc0edde8f6df13769c
- path: plans/job_instances/PDF-SEG-IMAGE-U7S4-ravi-REG3/pages.json
  sha: 4cbdb639bf56959af6e5e41d0ab75ad00dca8ba4
- path: plans/context/STANDARDS.draft.json
  sha: 0223e06ee19c997e3a7c9e4ce6af7f8bb8b403d4
scope:
  video: section-zero
  unit: unit-07
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7.md
- plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
- plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt
- plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/panel_map.json
- plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7.files/submit.md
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
- PDF-SEGMENT-U7-ravi-R4
- PDF-SEG-IMAGE-U7S1-ravi-REG9
- PDF-SEG-IMAGE-U7S2-ravi-REG4
- PDF-SEG-IMAGE-U7S3-ravi-REG4
- PDF-SEG-IMAGE-U7S4-ravi-REG3
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Context-0635
claimed_at: '2026-12-18T11:37:37+00:00'
done_at: '2026-12-18T11:40:32+00:00'
own_minutes: 2.9
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: ravi
run_kind: test
priority: 6
lead_inbox: inbox_ravi
accept_output: false
pdf_file: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
record_file: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt
expected_pages: 4
panel_count: 12
segment_ids:
- S1
- S2
- S3
- S4
pages_files:
- plans/job_instances/PDF-SEG-IMAGE-U7S1-ravi-REG9/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U7S2-ravi-REG4/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U7S3-ravi-REG4/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U7S4-ravi-REG3/pages.json
segments_file: plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
unit_num: 7
panel_map_file: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/panel_map.json
score_source_json: '{"unit":7,"ver":"pending","raw":null,"score":null,"label":"score pending first assembly","fresh":"unverified","fresh_same_pdf":false,"narration":true,"stamped":false,"why":["visuals
  not stamped"]}'
score_source_sha256: a910d89337f6fdf6ee4c69489a4803c6c30deb02960ca48139aee55ed19c412a
caption_font: PatrickHand-Regular
hadi_exception: Hadi 2026-12-17 01:46 mint-all reservoir
hadi_verdict: false
held_minutes: 0
input_sha: f5aaa225f4041d99bed412ad7030e8257eaf6bff
skill_path: plans/job_types/_skills/PDF-ASSEMBLE.skill.md
skill_sha: 9cd0b787182ef8a1af8e82046ef35126b7daff933b03bf45d684bb256e474e30
critique:
- pass: 1
  by: ravi
  at: '2026-12-18T11:30:01+00:00'
  verdict: clean
  note: 'pass1 twice-checked wake0625: identical input_sha f5aaa225f404 both copies, deps SEGMENT-U7-ravi-R4 + SEG-IMAGE U7 S1 REG9/S2 REG4/S3 REG4/S4 REG3 all DONE pages exist P1-P12, held_on empty, accept_output
    false, skill_sha 9cd0b787182e pinned'
- pass: 2
  by: noema-pipeline-next0495
  at: '2026-12-18T11:35:22+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN: PDF-ASSEMBLE-U7-ravi-REG7 pri6 v16 ravi-minted; identical input_sha f5aaa225f404 both copies same objective/source/scope, source pins 6/6 oid exact fresh (STANDARDS.draft
    0223e06e current), deps SEGMENT-U7-ravi-R4 + SEG-IMAGE U7 S1 REG9/S2 REG4/S3 REG4/S4 REG3 all DONE, segments S1-S4 pages P1-P12 panel_count 12 expected_pages 4, score_source pending null sha a910d893
    verified, caption_font PatrickHand-Regular not banned, targets side-disjoint absent fresh 8 panel_map precreated-null 0, held_on empty, pass1 clean, no MISSING, skill_sha 9cd0b787182e injected-body
    verified recomputed equal both copies; PENDING->CLAIMABLE'
  side: noema
minted_by: ravi
history:
- 2026-12-18T11:29:32+00:00 PLANNED->PENDING minted
- 2026-12-18T11:35:22+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next0495
- 2026-12-18T11:37:37+00:00 CLAIMABLE->CLAIMED by Context-0635
- 2026-12-18T11:40:32+00:00 CLAIMED->RUNNING
- 2026-12-18T11:40:32+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
- 2026-12-18T11:42:22+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent
- 2026-12-18T11:47:04+00:00 IN_REVIEW->DONE cross-review yes by noema-pipeline-next0515 non-maker, seal sampled 5 claims 0 wrong renders cold: cross-review noema sample5 0 wrong renders viewed cold pair noema-REG7 identical input_sha f5aaa225f404 IN_REVIEW not self-reviewed; pdf blob sha256 7ca23f3786ee 1145110 bytes 4 pages 12 panels record pdf_sha bound segment_ids S1-S4 panel_count 12 expected_pages 4 score_source pin a910d893 unit7 pending null; panel_map exactly P1-P12 keys in PDF order non-null hashes; sole PatrickHand-Regular embedded subset pdffonts, cover score/changes/gaps withheld blind no maker score, scene lines S1-S4 whole lines in order equal segments.json ids; renders P1-P12 upright story order captions present no blank/duplicated page; skill_sha 9cd0b787182e injected-body verified recomputed equal both copies; verdict yes
maker_run: ''
held_since: ''
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
kill_at: '2026-12-18T11:57:37+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
side_review:
  by: Context-agent
  verdict: 'yes'
  evidence: checks 8/8
  at: '2026-12-18T11:42:22+00:00'
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-18T11:42:22+00:00'
review:
  by: noema-pipeline-next0515
  verdict: 'yes'
  evidence: 'cross-review noema sample5 0 wrong renders viewed cold pair noema-REG7 identical input_sha f5aaa225f404 IN_REVIEW not self-reviewed; pdf blob sha256 7ca23f3786ee 1145110 bytes 4 pages 12 panels record pdf_sha bound segment_ids S1-S4 panel_count 12 expected_pages 4 score_source pin a910d893 unit7 pending null; panel_map exactly P1-P12 keys in PDF order non-null hashes; sole PatrickHand-Regular embedded subset pdffonts, cover score/changes/gaps withheld blind no maker score, scene lines S1-S4 whole lines in order equal segments.json ids; renders P1-P12 upright story order captions present no blank/duplicated page; skill_sha 9cd0b787182e injected-body verified recomputed equal both copies; verdict yes'
  at: '2026-12-18T11:47:04+00:00'
reviewed_at: '2026-12-18T11:47:04+00:00'
---
# PDF-ASSEMBLE — Assemble unit PDF
## 1. Start
Assemble unit PDF. Ready when: PDF-SEG-IMAGE for every segment AND PDF-SEGMENT segments.json AND score_source pinned at mint for <unit_num> (score_source_json + score_source_sha256 fills, same pin both round sides; mint STOP if either fill is empty or the sha does not hash the JSON); assembling before the segment plan exists is refused at claim, not improvised. No dependency on UNIT-SCORE or PDF-FINAL100: both sit downstream of the assembled PDF, so either edge cycles and no new unit PDF can ever assemble (r-861). Mint STOP on duplicate segment_ids, on segment_ids not equal to the segment ids of segments_file in order, and on a segment in segments_file with no scene_id/id or a duplicate scene id (scene id = scene_id else id); no mint-time scene count or id list is carried, the checker re-reads segments_file. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise; panel_map_file is the concrete path <record_file dir>/panel_map.json (never a <pdf_sha> template — r10 problem 1: a template target admits neither the honest file nor a wrong one), pre-created at mint as {panel_id: null} for every panel in segments_file PDF order with target_paths exactly ['/<panel_id>', ...] in that order and may_create_paths [] (r10 problem 2: target_paths are JSON pointers, never directories; filling null values seals inside target_paths, any key add/remove refuses at the deliverable-5 recompute, not at commit_check — r11 minor, wording fixed v11). (~1 min)
2. Assemble PDF in segment_ids story order, each segment exactly once; page 1 carries the markers score/changes/gaps with their values WITHHELD (v15, ENGFIX2-1528 blindness: v14 drew score/raw/label and the why[] "cap 79" lines on the cover, so the blind PDF-FRESH-CHECK read the maker-side score on all eight V44 inputs; build_unit_pdf.py now renders `score: withheld from the PDF ...`, `changes: withheld ...`, `gaps: withheld ...`, and deliverable 1 --refuse-maker-score refuses any score/raw/label/held<=N/cap N/N-over-100 pattern on any page); the values come only from the mint-pinned score_source_json fill (never re-run pdfscore in this step: it reads ambient unit-PDF state that differs per VM and same-input rounds diverged on page 1 in R1 and R2, r-1047) and the exact pinned JSON is written into the record file as the whole line `score_source: <score_source_json>` so deliverable 7 hashes that exact line against score_source_sha256 and the reviewer samples the record line against the pin; expected_pages = 1 + ceil(panel_count / panels_per_page) derived at mint, panel_count summed from pages[].panel_ids lengths across the depends_on PDF-SEG-IMAGE pages_files (pages_files fill copied at mint in segment_ids order from those instances; segment_coverage check recomputes segment order and the panel_count sum from the sealed pages files, never an unnamed number), panels_per_page from injected visual standards, STOP if that standard is missing; emit into the PDF text layer exactly one whole line `scene: <scene_id>` per segment in segment order, the id being that segment's scene_id else its id read from segments_file (PDF-SEGMENT producer, one scene per segment, never invented by the worker, never a mint-time list), so `pdf_checks.py scene-lines <pdf_file> --expect-ids-from <segments_file>` passes at assembly and the PDF-FINAL100/UNIT-PDF gates pass on these bytes, not after the stamp cycle; write record file with pdf_sha: full sha256 line and segment_ids: <segment_ids> exact line (JSON array literal, story order); emit the panel map in the same seal commit by running the deliverable-5 check command with --emit appended inside its argument list (the check derives the pages csv from the single pages_files fill at run time — r10 problem 3: no second pages_files_csv copy exists to diverge; --map-name panel_map.json fixes the concrete minted basename and --record binds record_file pdf_sha to sha256(pdf_file), so map+record+PDF are one bound triple); the map is exactly {panel_id: content_sha256} in PDF order, hash over beat_ids + lettering words + panel image_sha — words AND picture, r-868 — never hand-written: the deliverable check recomputes it from segments_file + pages_files, so UNIT-SYNC-PDF old/new maps are producer records, not claims (old/new lookup is by the minted panel_map_file path at each assembly's seal sha, the pdf_sha binding lives in record_file). Declared segment order is machine-checked; that the PDF pages truly follow it is reviewer-judged against the segment images. (~6 min) Caption font pinned (v12, r-1079): every typed caption/page-1 text uses exactly the minted caption_font fill (same pin both round sides, default PatrickHand-Regular (V44 standards caption_font; v14 A-214 stale-default fix)), embedded subset, no other font in the PDF; caption_font deliverable check reads pdffonts and refuses any font set other than exactly [<caption_font>] with every font object embedded+subset (emb yes sub yes; v13 r13-2: v12 read names only, unembedded base-14 Helvetica passed and renders differently without the font; duplicate subset objects of the same font dedupe, r13-3; caption_font pin canonical pdffonts name form and same-round equality gated at mint in jobs.py, r13-1/r13-3) (v11 named no font: same input produced Helvetica on one side, DejaVuSans on the other, U8/U10/U14 vs U9/U12 — ambiguous type, 5th star held until pinned). Typed captions are provisional against the approved raster hand-lettered balloons (calibration D31); pinning makes rounds comparable, it does not claim the typed form is the approved form.
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted caption font other than minted caption_font, a second font in pdffonts, or the pinned font unembedded/unsubsetted (emb/sub no, r13-2), wrong page count, page 1 missing score/changes/gaps, a maker score value (score:/raw: digits, label/held<=N, cap N, N/100) rendered on any page (v15 --refuse-maker-score), sha record not matching PDF, duplicate/missing/reordered segment_ids line, duplicate segment_ids in the minted fill itself, scene lines not equal to the segment scene ids of segments_file (invented ids such as scene: banana / scene: potato at the right count, wrong order, short or duplicate list, segment with no scene_id/id, duplicate scene ids in segments_file), line-less PDF, hand-written/stale panel map (hash not recomputing from segments+pages), reordered/empty panel map, panel map basename not panel_map.json, record pdf_sha not equal sha256(pdf), panel_map key add/remove (refused at deliverable-5 recompute), score_source line not exactly the mint-pinned JSON, pin sha not hashing the pinned JSON, or pinned JSON unit field not equal to unit_num (ambient re-run divergence and wrong-unit pin copy both seal in v10, refused v11; plants watchdog1118: honest exit 0, wrong-unit/fabricated-no-unit/ambient exit 1) and empty note refuse; planted duplicate-segment assembly at the same page count passed v3, a line-less v4-compliant PDF passed v4 (scene emission owed, v5 deliverable) and banana/potato at the right count passed the v5 count-bound check (id list now bound by --expect-ids-from, re-read from segments_file at check time, not reviewer-sampled).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-ASSEMBLE@v15 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause; a scene-lines refusal is fixed in this assembly's emission (this type is the emission owner), never by editing segments_file or inventing ids — segments_file missing/sha-mismatched or carrying missing/duplicate scene ids is HELD held_on that file, naming its PDF-SEGMENT producer. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
