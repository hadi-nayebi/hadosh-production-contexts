---
type_id: PDF-ASSEMBLE
title: Assemble unit PDF
group: pdf
subgroup: production
version: 10
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: 'depends_on PDF-SEG-IMAGE instances DONE at shas for every segment AND page-1 score source runnable: `python3 plans/context/pdfscore.py <unit_num>` exits 0 and prints JSON (the only PDF score
  source; no downstream score/stamp type is a dependency, either edge cycles) AND PDF-SEGMENT segments.json DONE at sha (segments_file producer: segment order + scene ids, one scene per segment, scene id
  = the segment''s scene_id else its id, in segment order, re-read from segments_file at check time, never a mint-time count or id list)'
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
- pdfscore JSON for <unit_num> run in-step (`python3 plans/context/pdfscore.py <unit_num>`; score/label/raw copied verbatim, null score on first assembly copied as pending, never invented)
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
review_method: non-maker reruns python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/unit-09.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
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
compartment: unit
info_flow: transcript->PDF
deliverables:
- kind: pdf
  path: plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/unit-09.pdf
  check: python3 plans/core/jobs/pdf_checks.py assembled plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/unit-09.pdf --pages 4 --require-page1 score,changes,gaps
- kind: sha_record
  path: plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/record.txt
  check: python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/record.txt pdf_sha plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/unit-09.pdf
- kind: segment_coverage
  path: plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/record.txt
  check: 'grep -Fxq ''segment_ids: ["S1","S2","S3","S4","S5"]'' plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/record.txt && jq -e --argjson ids ''["S1","S2","S3","S4","S5"]'' ''(((.segments // .) | map(.id))
    == $ids and ($ids|length)>0)'' plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json && python3 -c ''import json,sys; ids=["S1","S2","S3","S4","S5"]; files=["plans/job_instances/PDF-SEG-IMAGE-U9S1-ravi-R3/pages.json",
    "plans/job_instances/PDF-SEG-IMAGE-U9S2-ravi-PROD/pages.json", "plans/job_instances/PDF-SEG-IMAGE-U9S3-ravi-PROD/pages.json", "plans/job_instances/PDF-SEG-IMAGE-U9S4-ravi-PROD/pages.json", "plans/job_instances/PDF-SEG-IMAGE-U9S5-ravi-PROD/pages.json"];
    docs=[json.load(open(f)) for f in files]; ok=len(ids)>0 and len(ids)==len(files) and [d.get("segment") for d in docs]==ids and all(d.get("panel_count")==len(d.get("panel_ids",[])) for d in docs) and
    sum(d["panel_count"] for d in docs)==12; sys.exit(0 if ok else 1)'''
- kind: scene_lines
  path: plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/unit-09.pdf
  check: python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/unit-09.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
- kind: panel_map
  path: plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/panel_map.json
  check: python3 -c 'import subprocess,sys; files=["plans/job_instances/PDF-SEG-IMAGE-U9S1-ravi-R3/pages.json", "plans/job_instances/PDF-SEG-IMAGE-U9S2-ravi-PROD/pages.json", "plans/job_instances/PDF-SEG-IMAGE-U9S3-ravi-PROD/pages.json",
    "plans/job_instances/PDF-SEG-IMAGE-U9S4-ravi-PROD/pages.json", "plans/job_instances/PDF-SEG-IMAGE-U9S5-ravi-PROD/pages.json"]; sys.exit(subprocess.call([sys.executable,"plans/core/jobs/pdf_checks.py","panel-map","plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/panel_map.json","--segments","plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json","--pages",",".join(files),"--pdf","plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/unit-09.pdf","--map-name","panel_map.json","--record","plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/record.txt"]))'
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-ASSEMBLE-U9-noema-R2-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-ASSEMBLE-U9-noema-R2-submit.md --instance PDF-ASSEMBLE-U9-noema-R2 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-ASSEMBLE-U9-noema-R2
type_version: 10
lifecycle: DONE
held_on: ''
objective: 'ASSEMBLE round 2 test on Unit 9: every segment SEG-IMAGE DONE in files (S1-S5), segments.json DONE, pdfscore 9 runnable; same canonical input both sides, skill pinned, mint by TLDR-1021 after
  R1 star 1 (ravi DONE 4.6 own-min, noema DONE 15.2 own-min incl kill/reactivate); CLAIMABLE for lane pick, no hand run'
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
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-09
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-ASSEMBLE-U9-noema-R2.md
- plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/unit-09.pdf
- plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/record.txt
- plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/panel_map.json
- plans/hq/inbox_noema/PDF-ASSEMBLE-U9-noema-R2-submit.md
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
claimed_by: Forward-1048
claimed_at: '2026-12-16T15:51:36+00:00'
done_at: '2026-12-16T15:54:18+00:00'
own_minutes: 2.7
attempts: 0
writer: Noema
reviewer_writer: Ravi
pdf_file: plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/unit-09.pdf
record_file: plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/record.txt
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
panel_map_file: plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/panel_map.json
lead_inbox: inbox_noema
side: noema
run_kind: test
priority: 10
history:
- 2026-12-16T15:42:38+00:00 PLANNED->PENDING minted
- 2026-12-16T15:42:49+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T15:51:36+00:00 CLAIMABLE->CLAIMED by Forward-1048
- 2026-12-16T15:54:18+00:00 CLAIMED->RUNNING
- 2026-12-16T15:54:18+00:00 RUNNING->SUBMITTED output /home/hatch/workspace/forward-20261216-1048/repo/section-zero/jobs/plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/unit-09.pdf
- 2026-12-16T16:00:20+00:00 SUBMITTED->IN_REVIEW by ravi-main
- 2026-12-16T16:00:20+00:00 IN_REVIEW->DONE
kill_at: '2026-12-16T16:11:36+00:00'
skill_path: plans/job_types/_skills/PDF-ASSEMBLE.skill.md
skill_sha: 62f65827833bd8e095e4e09fc0c626d4cf5f1fc2eb2d9ae166dfe503254c1556
seal_output: /home/hatch/workspace/forward-20261216-1048/repo/section-zero/jobs/plans/job_instances/PDF-ASSEMBLE-U9-noema-R2/unit-09.pdf
reviewed_at: '2026-12-16T16:00:20+00:00'
review_wait_minutes: 6.0
review:
  by: ravi-main
  verdict: 'yes'
  evidence: 'cross-review R2: deliverable checks rerun 6/6 exit 0; sample 5/5 (4 pages, 12 panels P1-P12, S1-S5, panel_map P1-P12, pdf_sha bound); divergence vs ravi R2: score_source null/no-PDF vs v4 79/91
    - pdfscore reads local context/units, differs per VM; finding L4xI3=12 [L:input] owner Noema, fix between rounds, both runs pass type as written'
  at: '2026-12-16T16:00:20+00:00'
---
# PDF-ASSEMBLE — Assemble unit PDF
## 1. Start
Assemble unit PDF. Ready when: PDF-SEG-IMAGE for every segment AND PDF-SEGMENT segments.json AND pdfscore runnable for <unit_num>; assembling before the segment plan exists is refused at claim, not improvised. No dependency on UNIT-SCORE or PDF-FINAL100: both sit downstream of the assembled PDF, so either edge cycles and no new unit PDF can ever assemble (r-861). Mint STOP on duplicate segment_ids, on segment_ids not equal to the segment ids of segments_file in order, and on a segment in segments_file with no scene_id/id or a duplicate scene id (scene id = scene_id else id); no mint-time scene count or id list is carried, the checker re-reads segments_file. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser); claimed_by/at commit before work. Mint rule: target_files must include every deliverable path + note path, mint refuses otherwise; panel_map_file is the concrete path <record_file dir>/panel_map.json (never a <pdf_sha> template — r10 problem 1: a template target admits neither the honest file nor a wrong one), pre-created at mint as {panel_id: null} for every panel in segments_file PDF order with target_paths exactly ['/<panel_id>', ...] in that order and may_create_paths [] (r10 problem 2: target_paths are JSON pointers, never directories; filling null values seals inside target_paths, any key add/remove refuses). (~1 min)
2. Assemble PDF in segment_ids story order, each segment exactly once; page 1 carries score/changes/gaps from `python3 plans/context/pdfscore.py <unit_num>` run in this step: score, raw and label copied verbatim from its JSON (a null score before any storyboard PDF exists is copied as score pending first assembly, never invented or borrowed from a UNIT-SCORE record), changes = its why[] lines, gaps = why[] plus fresh/label state; the exact pdfscore JSON is pasted into the record file under score_source: so the reviewer samples page 1 against it - marker words alone are not the values; expected_pages = 1 + ceil(panel_count / panels_per_page) derived at mint, panel_count summed from pages[].panel_ids lengths across the depends_on PDF-SEG-IMAGE pages_files (pages_files fill copied at mint in segment_ids order from those instances; segment_coverage check recomputes segment order and the panel_count sum from the sealed pages files, never an unnamed number), panels_per_page from injected visual standards, STOP if that standard is missing; emit into the PDF text layer exactly one whole line `scene: <scene_id>` per segment in segment order, the id being that segment's scene_id else its id read from segments_file (PDF-SEGMENT producer, one scene per segment, never invented by the worker, never a mint-time list), so `pdf_checks.py scene-lines <pdf_file> --expect-ids-from <segments_file>` passes at assembly and the PDF-FINAL100/UNIT-PDF gates pass on these bytes, not after the stamp cycle; write record file with pdf_sha: full sha256 line and segment_ids: <segment_ids> exact line (JSON array literal, story order); emit the panel map in the same seal commit by running the deliverable-5 check command with --emit appended inside its argument list (the check derives the pages csv from the single pages_files fill at run time — r10 problem 3: no second pages_files_csv copy exists to diverge; --map-name panel_map.json fixes the concrete minted basename and --record binds record_file pdf_sha to sha256(pdf_file), so map+record+PDF are one bound triple); the map is exactly {panel_id: content_sha256} in PDF order, hash over beat_ids + lettering words + panel image_sha — words AND picture, r-868 — never hand-written: the deliverable check recomputes it from segments_file + pages_files, so UNIT-SYNC-PDF old/new maps are producer records, not claims (old/new lookup is by the minted panel_map_file path at each assembly's seal sha, the pdf_sha binding lives in record_file). Declared segment order is machine-checked; that the PDF pages truly follow it is reviewer-judged against the segment images. (~6 min)
3. Seal final commit; readback `git show FETCH_HEAD:<path> | cmp - <path>` per target file; submit note carries `instance: <instance_id>` and `result: <...>` lines. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable checks pass; planted wrong page count, page 1 missing score/changes/gaps, sha record not matching PDF, duplicate/missing/reordered segment_ids line, duplicate segment_ids in the minted fill itself, scene lines not equal to the segment scene ids of segments_file (invented ids such as scene: banana / scene: potato at the right count, wrong order, short or duplicate list, segment with no scene_id/id, duplicate scene ids in segments_file), line-less PDF, hand-written/stale panel map (hash not recomputing from segments+pages), reordered/empty panel map, panel map basename not panel_map.json, record pdf_sha not equal sha256(pdf), panel_map key add/remove outside the mint target_paths and empty note refuse; planted duplicate-segment assembly at the same page count passed v3, a line-less v4-compliant PDF passed v4 (scene emission owed, v5 deliverable) and banana/potato at the right count passed the v5 count-bound check (id list now bound by --expect-ids-from, re-read from segments_file at check time, not reviewer-sampled).
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:PDF-ASSEMBLE@v10 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause; a scene-lines refusal is fixed in this assembly's emission (this type is the emission owner), never by editing segments_file or inventing ids — segments_file missing/sha-mismatched or carrying missing/duplicate scene ids is HELD held_on that file, naming its PDF-SEGMENT producer. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
