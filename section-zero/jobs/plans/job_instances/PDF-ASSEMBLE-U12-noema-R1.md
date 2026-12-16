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
review_method: non-maker reruns python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json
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
  path: plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf
  check: python3 plans/core/jobs/pdf_checks.py assembled plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf --pages 5 --require-page1 score,changes,gaps
- kind: sha_record
  path: plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/record.txt
  check: python3 plans/core/jobs/asset_checks.py record-sha-full plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/record.txt pdf_sha plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf
- kind: segment_coverage
  path: plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/record.txt
  check: 'grep -Fxq ''segment_ids: ["S1","S2","S3","S4","S5","S6","S7"]'' plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/record.txt && jq -e --argjson ids ''["S1","S2","S3","S4","S5","S6","S7"]'' ''(((.segments
    // .) | map(.id)) == $ids and ($ids|length)>0)'' plans/job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json && python3 -c ''import json,sys; ids=["S1","S2","S3","S4","S5","S6","S7"]; files=["plans/job_instances/PDF-SEG-IMAGE-U12S1-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U12S2-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U12S3-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U12S4-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U12S5-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U12S6-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U12S7-ravi-PROD/pages.json"];
    docs=[json.load(open(f)) for f in files]; ok=len(ids)>0 and len(ids)==len(files) and [d.get("segment") for d in docs]==ids and all(d.get("panel_count")==len(d.get("panel_ids",[])) for d in docs) and
    sum(d["panel_count"] for d in docs)==16; sys.exit(0 if ok else 1)'''
- kind: scene_lines
  path: plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf
  check: python3 plans/core/jobs/pdf_checks.py scene-lines plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf --expect-ids-from plans/job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json
- kind: panel_map
  path: plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/panel_map.json
  check: python3 -c 'import subprocess,sys; files=["plans/job_instances/PDF-SEG-IMAGE-U12S1-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U12S2-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U12S3-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U12S4-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U12S5-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U12S6-ravi-PROD/pages.json","plans/job_instances/PDF-SEG-IMAGE-U12S7-ravi-PROD/pages.json"];
    sys.exit(subprocess.call([sys.executable,"plans/core/jobs/pdf_checks.py","panel-map","plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/panel_map.json","--segments","plans/job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json","--pages",",".join(files),"--pdf","plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf","--map-name","panel_map.json","--record","plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/record.txt"]))'
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-ASSEMBLE-U12-noema-R1-submit.md
  check: python3 plans/core/jobs/container_checks.py note plans/hq/inbox_noema/PDF-ASSEMBLE-U12-noema-R1-submit.md --instance PDF-ASSEMBLE-U12-noema-R1 --keys result
git_schema: {}
written_by: Noema
instance_id: PDF-ASSEMBLE-U12-noema-R1
type_version: 10
lifecycle: DONE
held_on: ''
objective: 'ASSEMBLE round 1 test on Unit 12: every segment SEG-IMAGE DONE in files (S1-S7), segments.json DONE, pdfscore 12 runnable null score; same canonical input both sides, skill seeded pre-R1, mint
  by queueR233; CLAIMABLE for lane pick, no hand run'
source:
- path: plans/job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json
  sha: 1d02cb89b57f56c72b8367e24f18a57fff289662
- path: plans/job_instances/PDF-SEG-IMAGE-U12S1-ravi-PROD/pages.json
  sha: 58dbcc31136761224d8f1a68df11d976d4cabded
- path: plans/job_instances/PDF-SEG-IMAGE-U12S2-ravi-PROD/pages.json
  sha: 374d870aabe6446dda46024dc778d2afc5e43086
- path: plans/job_instances/PDF-SEG-IMAGE-U12S3-ravi-PROD/pages.json
  sha: 253d78a4c6ece0d62dcf0a4a1d5998b4fb6f15a3
- path: plans/job_instances/PDF-SEG-IMAGE-U12S4-ravi-PROD/pages.json
  sha: 86202867640027a0953d972f823aa9dd5c559bf3
- path: plans/job_instances/PDF-SEG-IMAGE-U12S5-ravi-PROD/pages.json
  sha: 1fa7bbc6108bc50feff220f336b4469b3e6b0fc8
- path: plans/job_instances/PDF-SEG-IMAGE-U12S6-ravi-PROD/pages.json
  sha: 52fc77e5784c5f0244e3493a6ba7b746bbdf1f00
- path: plans/job_instances/PDF-SEG-IMAGE-U12S7-ravi-PROD/pages.json
  sha: 5d70bd6b5ec693dc5c33446e4074aa7706f20048
- path: plans/context/STANDARDS.draft.json
  sha: 903f9070b37e40fd317949a1bc73db23c023922d
scope:
  video: section-zero
  unit: unit-12
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-ASSEMBLE-U12-noema-R1.md
- plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf
- plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/record.txt
- plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/panel_map.json
- plans/hq/inbox_noema/PDF-ASSEMBLE-U12-noema-R1-submit.md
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
- /P13
- /P14
- /P15
- /P16
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U12-ravi-PROD
- PDF-SEG-IMAGE-U12S1-ravi-PROD
- PDF-SEG-IMAGE-U12S2-ravi-PROD
- PDF-SEG-IMAGE-U12S3-ravi-PROD
- PDF-SEG-IMAGE-U12S4-ravi-PROD
- PDF-SEG-IMAGE-U12S5-ravi-PROD
- PDF-SEG-IMAGE-U12S6-ravi-PROD
- PDF-SEG-IMAGE-U12S7-ravi-PROD
parent_instance: ''
redo_of: ''
deadline: ''
done_at: '2026-12-16T15:17:24+00:00'
own_minutes: 15.2
attempts: 1
writer: Noema
reviewer_writer: Ravi
side: noema
run_kind: test
priority: 10
pdf_file: plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf
record_file: plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/record.txt
expected_pages: 5
panel_count: 16
segment_ids:
- S1
- S2
- S3
- S4
- S5
- S6
- S7
pages_files:
- plans/job_instances/PDF-SEG-IMAGE-U12S1-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U12S2-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U12S3-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U12S4-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U12S5-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U12S6-ravi-PROD/pages.json
- plans/job_instances/PDF-SEG-IMAGE-U12S7-ravi-PROD/pages.json
segments_file: plans/job_instances/PDF-SEGMENT-U12-ravi-PROD/segments.json
unit_num: 12
panel_map_file: plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/panel_map.json
lead_inbox: inbox_noema
history:
- 2026-12-16T13:51:18+00:00 PLANNED->PENDING minted
- 2026-12-16T13:51:25+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T14:16:46+00:00 CLAIMABLE->CLAIMED by Execute-0901
- 2026-12-16T14:38:14+00:00 CLAIMED->KILLED passed kill_at 2026-12-16T14:36:46+00:00 (20 min)
- '2026-12-16T14:44:48+00:00 KILLED->CLAIMABLE attempt 1: diagnosed split seal: Execute-0901 resp claims SUBMITTED 5-page pdf but only panel_map.json landed, unit-12.pdf/record/submit absent, resp landed
  without seal; change steps: binary+instance+record+submit land in ONE seal commit and read back byte-identical at head BEFORE resp is written, resp refused on unsealed claim'
- 2026-12-16T15:02:09+00:00 CLAIMABLE->CLAIMED by Forward-0948
- 2026-12-16T15:17:24+00:00 CLAIMED->RUNNING
- 2026-12-16T15:17:24+00:00 RUNNING->SUBMITTED output /home/hatch/workspace/forward-20261216-0948/repo/section-zero/jobs/plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf
- 2026-12-16T15:38:47+00:00 SUBMITTED->IN_REVIEW by ravi
- 2026-12-16T15:38:47+00:00 IN_REVIEW->DONE
killed_count: 1
attempt_history:
- id: PDF-ASSEMBLE-U12-noema-R1
  by: Execute-0901
  at: '2026-12-16T14:44:48+00:00'
  verdict: killed/reactivated
  cause: 'diagnosed split seal: Execute-0901 resp claims SUBMITTED 5-page pdf but only panel_map.json landed, unit-12.pdf/record/submit absent, resp landed without seal; change steps: binary+instance+record+submit
    land in ONE seal commit and read back byte-identical at head BEFORE resp is written, resp refused on unsealed claim'
changes:
- 'diagnosed split seal: Execute-0901 resp claims SUBMITTED 5-page pdf but only panel_map.json landed, unit-12.pdf/record/submit absent, resp landed without seal; change steps: binary+instance+record+submit
  land in ONE seal commit and read back byte-identical at head BEFORE resp is written, resp refused on unsealed claim'
claimed_by: Forward-0948
claimed_at: '2026-12-16T15:02:09+00:00'
kill_at: '2026-12-16T15:22:09+00:00'
chain_strikes: 0
skill_path: plans/job_types/_skills/PDF-ASSEMBLE.skill.md
skill_sha: 62f65827833bd8e095e4e09fc0c626d4cf5f1fc2eb2d9ae166dfe503254c1556
seal_output: /home/hatch/workspace/forward-20261216-0948/repo/section-zero/jobs/plans/job_instances/PDF-ASSEMBLE-U12-noema-R1/unit-12.pdf
reviewed_at: '2026-12-16T15:38:47+00:00'
review_wait_minutes: 21.4
review:
  by: ravi
  verdict: 'yes'
  evidence: 'cross-review TLDR-1021: deliverable checks verbatim 6/6 exit 0 re-run on sealed bytes from fresh git; panel_map identical to ravi R1; divergence only score_source (pdfscore ambient state changed
    between runs: ravi 66 held<=79 vs noema null pending) - finding routed to note, not a seal defect'
  at: '2026-12-16T15:38:47+00:00'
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
