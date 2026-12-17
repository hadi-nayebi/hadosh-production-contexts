---
type_id: PDF-FRESH-CHECK
title: Independently score one exact PDF sha against the standards
group: pdf
subgroup: pdf-80-path
version: 11
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats:
- reviewer
filter_tags:
- pdf
- review
- fresh
- atomic
ready_when: 'a unit PDF sha made by a DONE PDF-ASSEMBLE, PDF-RAISE10 or PDF-APPLY instance AND no fresh_status*.json in the unit dir carries that sha256 (the unit dir is the registry) AND the instance''s
  chain_makers is filled AND the transcript and standards are pinned at sha AND panel_list is <unit_dir>/segments.json from PDF-SEGMENT pinned by segments_sha (sha256 at mint, panel identity only) AND the
  PDF-ASSEMBLE producer''s panel_map.json + record.txt for this exact PDF sha are pinned at mint (panel_map_sha + assemble_record_sha, sha256; page truth: cover p1, page = 2 + panel_map index//visual panels_per_page)'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: a fresh_status*.json for this exact sha256 already exists; the worker is in chain_makers (made or edited this sha or any earlier sha of the unit's current raise chain)
inputs:
- unit PDF @sha (made by PDF-ASSEMBLE, PDF-RAISE10 or PDF-APPLY)
- unit TRANSCRIPT_LOCKED.md @sha (Hadi's lock or the newest TX-AMEND DONE)
- video standards{} @sha (transcript, visual, structure groups)
- panel_list = <unit_dir>/segments.json @<segments_sha> (produced by PDF-SEGMENT; panel identity only, never pages)
- panel_map = PDF-ASSEMBLE panel_map.json @<panel_map_sha> + assemble_record = its record.txt @<assemble_record_sha> (order = panel order; record pdf_sha/panel_count/expected_pages bind the layout, cover
  p1, page = 2 + index//visual panels_per_page)
output: 'plans/job_instances/<instance_id>/fresh_check_<sha>.md (v11 per-instance seal target: both sides judge the same PDF sha, so a shared unit_dir target made the second seal overwrite the first and
  the status check refuse on newest-file; canonical unit_dir fresh_status promotion for pdfscore is a lead act after cross-review, never the worker seal) (full sha256, one PASS/FAIL line with page evidence
  per standard id of the three groups, one PASS/FAIL line per panel with what is seen, panels without a visual) and fresh_status_<sha>.json (sha256_checked, done = weighted PASS share (standard verdicts
  weigh structure fresh_standard_weight, panel verdicts weigh 1), off = FAIL ids), the file pdfscore reads'
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: 'lead samples 5 verdicts (standards or panels) against the PDF pages; pass if at most 1 is wrong. Report substance is reviewer-only: the format check proves shape and a 3-distinct-word floor
  per description/evidence, never that the words are true — the lead sample is the substance check, stated plainly so no one reads format-pass as proof'
film_or_system: film
skills_to_load: []
standards_groups:
- transcript
- visual
- structure
instance_fill:
- scope.unit
- source=[<pdf> @<sha>, <transcript> @<transcript_sha>, <video_json> @<video_json_sha>] (exact minted paths+shas, blind-checked)
- chain_makers=[maker_run of every instance that made or edited a PDF sha of this unit's current raise chain; verified at check time against plans/job_instances registry, omission refuses]
- target_files=[plans/job_instances/<instance_id>/fresh_check_<sha>.md, plans/job_instances/<instance_id>/fresh_status_<sha>.json, plans/hq/<lead_inbox>/<instance_id>-submit.md]
- may_create_paths=[plans/job_instances/<instance_id>/fresh_check_<sha>.md, plans/job_instances/<instance_id>/fresh_status_<sha>.json]
- resolve={unit, unit_dir, pdf, sha, transcript, video_json, panel_list=<unit_dir>/segments.json (PDF-SEGMENT), segments_sha=sha256 of segments.json pinned at mint, panel_map=<assemble instance dir>/panel_map.json,
  panel_map_sha=its sha256 pinned at mint, assemble_record=<assemble instance dir>/record.txt, assemble_record_sha=its sha256 pinned at mint, transcript_sha, video_json_sha, lead_inbox, instance_id, chain_makers}
info_flow: review
compartment: unit
deliverables:
- kind: gate
  path: plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3.md
  check: python3 plans/core/jobs/pdf_fresh_check.py blind plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3.md --instances-dir plans/job_instances --pdf plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/unit-09.pdf
    --sha 80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e --transcript plans/context/units/unit-09/TRANSCRIPT_LOCKED.md --transcript-sha 42e208e4dfe4cb3d7ae4aa3781bd279801fdae14d55d09937664f2fc4a7d07e1
    --video-json plans/context/STANDARDS.draft.json --video-json-sha b04207904d6e01f4e118d5bdd870f5b6302955a9eac876621c8d799b3c8d1169
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3/fresh_check_80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e.md
  check: python3 plans/core/jobs/pdf_fresh_check.py report plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3/fresh_check_80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e.md --pdf plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/unit-09.pdf
    --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json --panels-sha 8882965da5c4952d2e17039349af91f28e356b6375dbfd3056300fd7a7ea51d1 --panel-map
    plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/panel_map.json --panel-map-sha a1e5d96744ecb27316d3eedccbb84181ac50b50535d6ee7c285b186dc7ca1ded --assemble-record plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/record.txt
    --assemble-record-sha 598361d9fe398b4f0ea893841682082f1101fa35990b910f994570c0b5e9d89c
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3/fresh_status_80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e.json
  check: python3 plans/core/jobs/pdf_fresh_check.py status plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3/fresh_status_80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e.json --pdf plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/unit-09.pdf
    --report plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3/fresh_check_80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e.md --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
    --panels-sha 8882965da5c4952d2e17039349af91f28e356b6375dbfd3056300fd7a7ea51d1 --panel-map plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/panel_map.json --panel-map-sha a1e5d96744ecb27316d3eedccbb84181ac50b50535d6ee7c285b186dc7ca1ded
    --assemble-record plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/record.txt --assemble-record-sha 598361d9fe398b4f0ea893841682082f1101fa35990b910f994570c0b5e9d89c
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-FRESH-CHECK-U9-ravi-R3-submit.md
  check: python3 plans/core/jobs/pdf_fresh_check.py note plans/hq/inbox_ravi/PDF-FRESH-CHECK-U9-ravi-R3-submit.md --instance PDF-FRESH-CHECK-U9-ravi-R3 --status plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3/fresh_status_80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-FRESH-CHECK-U9-ravi-R3
type_version: 11
lifecycle: DONE
held_on: ''
objective: 'PDF-FRESH-CHECK v11 round 3 unit-09 (new input; R1 unit-08, R2 unit-10): independently score the DONE PDF-ASSEMBLE output plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/unit-09.pdf (sha256 80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e)
  cold against transcript/visual/structure standards and the locked transcript; blind, non-maker; both sides run this same input (noema copy-mint at claim); mint-ahead fill enqueued 2026-12-16 (ravi-reviewer
  FRESH-CHECK 0/2)'
source:
- plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/unit-09.pdf @80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e
- plans/context/units/unit-09/TRANSCRIPT_LOCKED.md @42e208e4dfe4cb3d7ae4aa3781bd279801fdae14d55d09937664f2fc4a7d07e1
- plans/context/STANDARDS.draft.json @b04207904d6e01f4e118d5bdd870f5b6302955a9eac876621c8d799b3c8d1169
scope:
  video: section-zero
  unit: unit-09
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3/fresh_check_80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e.md
- plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3/fresh_status_80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e.json
- plans/hq/inbox_ravi/PDF-FRESH-CHECK-U9-ravi-R3-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3/fresh_check_80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e.md
- plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3/fresh_status_80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e.json
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
maker_run: ''
held_since: '2026-12-16T23:23:32+00:00'
held_minutes: 0
done_at: '2026-12-17T00:33:23+00:00'
own_minutes: 11.6
attempts: 1
unit: unit-09
unit_dir: plans/context/units/unit-09
pdf: plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/unit-09.pdf
sha: 80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e
transcript: plans/context/units/unit-09/TRANSCRIPT_LOCKED.md
transcript_sha: 42e208e4dfe4cb3d7ae4aa3781bd279801fdae14d55d09937664f2fc4a7d07e1
video_json: plans/context/STANDARDS.draft.json
video_json_sha: b04207904d6e01f4e118d5bdd870f5b6302955a9eac876621c8d799b3c8d1169
panel_list: plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
segments_sha: 8882965da5c4952d2e17039349af91f28e356b6375dbfd3056300fd7a7ea51d1
panel_map: plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/panel_map.json
panel_map_sha: a1e5d96744ecb27316d3eedccbb84181ac50b50535d6ee7c285b186dc7ca1ded
assemble_record: plans/job_instances/PDF-ASSEMBLE-U9-ravi-R2/record.txt
assemble_record_sha: 598361d9fe398b4f0ea893841682082f1101fa35990b910f994570c0b5e9d89c
chain_makers:
- Forward-1048
- TestB-1042
lead_inbox: inbox_ravi
side: ravi
run_kind: test
priority: 1
input_sha: cb096375154a70d7dbb7764e8c8b2c452c5ef3f4
history:
- 2026-12-16T23:20:00+00:00 PLANNED->PENDING minted
- 2026-12-16T23:20:57+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T23:21:00+00:00 CLAIMABLE->CLAIMED by TestB-1819
- '2026-12-16T23:23:32+00:00 CLAIMED->BLOCKED step1 source sha mismatch: minted STANDARDS.draft.json 2e94a43691abd42278a06a103fcf1276e626aacb0a5531a04cc98d22bf1617ba != actual 887720cd17a0f89dc35293a38b9d40632348addf464614c884e2cc3ac82f0975;
  blind check exit1; owner mint remint at current standards sha'
- '2026-12-16T23:32:10+00:00 BLOCKED->CLAIMABLE attempt 1: repinned STANDARDS b0420790 current; all source shas verified match 18:3x sprint; A-14'
- 2026-12-17T00:21:48+00:00 CLAIMABLE->CLAIMED by TestB-1919
- 2026-12-17T00:33:23+00:00 CLAIMED->RUNNING
- 2026-12-17T00:33:23+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3/fresh_status_80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e.json
- 2026-12-17T01:01:31+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent (C110, MAIN-1950r)
- '2026-12-17T03:19:58+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> fallback-lane: review deadline 30m exceeded: submitted 2026-12-17T00:33:23+00:00, age 167m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-17T04:08:46+00:00 IN_REVIEW->DONE
attempt_history:
- id: PDF-FRESH-CHECK-U9-ravi-R3
  by: TestB-1819
  at: '2026-12-16T23:32:10+00:00'
  verdict: killed/reactivated
  cause: repinned STANDARDS b0420790 current; all source shas verified match 18:3x sprint; A-14
changes:
- repinned STANDARDS b0420790 current; all source shas verified match 18:3x sprint; A-14
claimed_by: TestB-1919
claimed_at: '2026-12-17T00:21:48+00:00'
kill_at: '2026-12-17T00:41:48+00:00'
chain_strikes: 0
skill_path: plans/job_types/_skills/PDF-FRESH-CHECK.skill.md
skill_sha: f8e7dc10af7a1ca6a202a7848781f45e7765e6d7fd3d435d6be9afd4f962dbfc
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
seal_output: plans/job_instances/PDF-FRESH-CHECK-U9-ravi-R3/fresh_status_80090bf82699df565271335f4f5058f61cbe5697eea0c4d41adbc71456cfc91e.json
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: 'backfill from hq/lane_tldr/TestB/20261216-1919-resp.md (decision: accept, written after seal): RESPOND v12 gave test runs no stamp (MAIN-1950r)'
  at: '2026-12-17T00:56:44+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-17T00:56:44+00:00'
reassigned_from: noema-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-17T00:33:23+00:00, age 167m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-17T03:19:58+00:00'
reviewed_at: '2026-12-17T04:08:46+00:00'
review_wait_minutes: 215.4
review:
  by: ravi-sprint2304b-agent
  verdict: 'yes'
  evidence: 'sprint2304b fallback-lane cross-review (reassigned_from noema-cross-review, reassigned_to fallback-lane, 30m deadline exceeded, D59 judgment drain, no star): deliverable checks 4/4 rerun verbatim
    exit 0, pdf sha256 80090bf8 recomputed match, done 0.759; sampled 5 verdicts vs rendered p2/p4 0 wrong: V5 FAIL typed captions no balloons, V8 FAIL pdfimages 760x428, V40 FAIL P3 torn-paper left edge,
    P11 FAIL blank sheets no 2017 paper identity, P3 PASS boat on globe Spanish caption'
  at: '2026-12-17T04:08:46+00:00'
---

# PDF-FRESH-CHECK — Independently score one exact PDF sha against the standards

## 1. Start
Open the PDF cold, as Hadi would, and judge it only against the standards and the transcript. Blind: you do not read the maker's report, RAISE10 lists, the previous score or any target score; the instance gives you only the PDF sha, transcript and standards.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the PDF itself, every page rendered with `pdftoppm -r 100 -png <pdf>` into scratch (never committed)
2. the unit transcript at its pinned sha
3. video standards{} transcript + visual + structure at the pinned sha: list every standard id of the three groups, each gets one verdict; structure fresh_standard_weight names the standard-verdict weight (missing, non-positive or duplicated = STOP; each group an object or entry list of objects, a banana/integer group = STOP)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Render every page (page 1 is the panel-less cover; panel pages follow the ASSEMBLE layout: cover + visual panels_per_page grid in panel_map order, page = 2 + index//panels_per_page — segments.json gives panel identity only, a segment is not a page); for each panel write `- <panel id> p<page> PASS|FAIL: <what you see, at least 3 distinct words; the truth of the description is reviewer judgment, format-checked only>` under `## Panels` (4 min; sized for pages × panels_per_page panels; a PDF that does not fit means the unit is mis-sized: seal BLOCKED with the page count).
3. Under `## Standards` write `- <id> PASS|FAIL p<n>: <evidence, at least 3 distinct words; reviewer judgment, format-checked only>` for every standard id of the three groups; under `## Panels without a visual` list those panels (each FAIL above) or `none` alone, never both; the report is exactly sha256 first line then ## Standards, ## Panels, ## Panels without a visual — no extra section, no prose outside (3 min).
4. Put `sha256: <full sha>` on the first line of fresh_check_<sha>.md; write fresh_status_<sha>.json with sha256_checked, done = weighted PASS share (standard verdicts weigh structure fresh_standard_weight, panel verdicts weigh 1, 3 decimals — many easy panel PASSes cannot dilute a standard FAIL), off = FAIL ids as `std:<id>` / `panel:<id>`; run the blind, report and status checks until all exit 0 (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- blind check exit 0: chain_makers filled (no duplicate entries) and verified complete against the job instance registry (every PDF-ASSEMBLE/PDF-RAISE10/PDF-APPLY maker for this unit is listed, sealed or unsealed (only dead lifecycles excluded), producer type_id read case-insensitively including a quoted "type_id" key; omitting an unsealed, lowercase-typed or quoted-type_id producer refuses), checker not in it (identity normalised by the shared canonicalisation (NFKC/NFKD, zero-width/format and combining marks stripped, homoglyphs folded to Latin including Cyrillic ghe, dash variants and underscore folded to hyphen, casefolded): RUN-1 and zero-width, fullwidth, combining-mark, en-dash, underscore and Cyrillic-ghe run-1 cannot check their own chain; a second front-matter block in the instance file refuses, so a bound identity cannot hide outside the parsed front matter; claimed_by/maker_run must be strings, list/dict identities refuse), duplicate YAML keys and capitalised, quoted, flow-mapping, hyphenated or indented repeats of bound front-matter keys refuse ("Claimed_by":, chain-makers:, scope {unit, Unit}), registry producer instances that are unreadable, maker-empty or scope.unit-mismatched (including naming variants u7/unit_07 for unit-07) refuse instead of being skipped, source exactly the minted pdf/transcript/video_json paths+shas and each minted sha is the actual sha256 of that file (banana shas refuse)
- report check exit 0: exact shape only (sha256 exactly one line and first naming the full sha, then ## Standards, ## Panels, ## Panels without a visual in that order and case; extra sections and prose outside refuse), every standard id of the groups has one verdict with pages inside the PDF, duplicate standard ids across groups refuse, duplicate fresh_standard_weight entries refuse, each of transcript/visual/structure a group shape (object or entry list of objects; a banana string or integer group refuses in report and status, never silently unjudged; dict-form group values are entry objects, a banana scalar definition such as visual {V7: banana} refuses), panel ids exactly equal PDF-SEGMENT segments.json at the pinned segments_sha (identity only) parsed with strict duplicate-key refusal, panel pages exactly equal the ASSEMBLE layout recomputed from panel_map order at panel_map_sha + record.txt at assemble_record_sha (record pdf_sha = judged PDF, panel_count = panel_map size, expected_pages = cover + ceil(panels/panels_per_page) = PDF pages; cover p1 carries no panel), exact segments.json key sets (top transcript_sha/unit/segments, segment id/beats/panels[/consolidations], panel id/beats, consolidation panel/beats/why; extra winner/evil/page/verdict keys and missing unit/transcript_sha refuse) and string panel ids (numeric ids refuse, invented panel_list refuses), every page after the cover has a described panel with a verdict, panels without a visual listed (each FAIL) or none alone (none-plus-list refuses), each description/evidence at least 3 distinct words (substance truth is reviewer-only, sampled by the lead)
- status check exit 0: sha256_checked is the full PDF sha, strict JSON (duplicate keys and unknown keys refuse, shape sha256_checked/done/off), done a non-bool number 0..1 equal to the weighted PASS share (fresh_standard_weight per standard verdict, 1 per panel; missing or duplicate weight = STOP), off equal to the FAIL ids, and pdfscore takes this file for this sha when it is the newest PDF
- submit note bound by pdf_fresh_check note: exact shape only — instance, result and done lines once each, exact case, no indent, no extra lines, result an exact sealed token (DONE but nothing was checked, Result: FAILED and indented repeats refuse), done equal to fresh_status done read strictly with non-bool done (done: banana, done: nan/NaN/inf non-finite, duplicate status done keys and status done true refuse)

## 5. Report + git stamp
Subject: `<instance_id> fresh check pdf sha`
Trailers: `Job-Type: PDF-FRESH-CHECK@v10` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Sha mismatch with the newest PDF: the check still stands for its sha; never relabel it to another sha.
