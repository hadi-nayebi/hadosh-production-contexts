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
  path: plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6.md
  check: python3 plans/core/jobs/pdf_fresh_check.py blind plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6.md --instances-dir plans/job_instances --pdf plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/unit-13.pdf
    --sha a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770 --transcript plans/context/units/unit-13/TRANSCRIPT_LOCKED.md --transcript-sha 891091586b0b068682b802edec3de8a8dee53aabd6b800b49771fd1f278d3d3f
    --video-json plans/context/STANDARDS.draft.json --video-json-sha b04207904d6e01f4e118d5bdd870f5b6302955a9eac876621c8d799b3c8d1169
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6/fresh_check_a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770.md
  check: python3 plans/core/jobs/pdf_fresh_check.py report plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6/fresh_check_a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770.md --pdf plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/unit-13.pdf
    --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U13-ravi-PROD/segments.json --panels-sha a9bef04f76b6afeb7481178ceaac32df51101e1f91b7d731fd876a62670dc4b5 --panel-map
    plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/panel_map.json --panel-map-sha 8b1d8d7984afd9aa762ea8c43018db0a0835a0b7a7f0d699ef710e7238a5c98f --assemble-record plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/record.txt
    --assemble-record-sha 42f4a0465b87ced5bd1e0d70c0de2fc85695a78d4e3e393e282ddb11d78ee7ca
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6/fresh_status_a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770.json
  check: python3 plans/core/jobs/pdf_fresh_check.py status plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6/fresh_status_a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770.json --pdf plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/unit-13.pdf
    --report plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6/fresh_check_a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770.md --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U13-ravi-PROD/segments.json
    --panels-sha a9bef04f76b6afeb7481178ceaac32df51101e1f91b7d731fd876a62670dc4b5 --panel-map plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/panel_map.json --panel-map-sha 8b1d8d7984afd9aa762ea8c43018db0a0835a0b7a7f0d699ef710e7238a5c98f
    --assemble-record plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/record.txt --assemble-record-sha 42f4a0465b87ced5bd1e0d70c0de2fc85695a78d4e3e393e282ddb11d78ee7ca
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-FRESH-CHECK-U13-noema-R6-submit.md
  check: python3 plans/core/jobs/pdf_fresh_check.py note plans/hq/inbox_noema/PDF-FRESH-CHECK-U13-noema-R6-submit.md --instance PDF-FRESH-CHECK-U13-noema-R6 --status plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6/fresh_status_a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-FRESH-CHECK-U13-noema-R6
type_version: 11
lifecycle: REJECTED
held_on: ''
objective: 'PDF-FRESH-CHECK v11 round 6, real owed work: unit-13 assembled PDF plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/unit-13.pdf (sha256 a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770)
  has no fresh check yet and needs one before pdfscore can score unit-13 toward the 80 gate; independently score it against transcript/visual/structure standards. Same input both sides (R1 U8, R2 U10, R3
  U9, R4 U12, R5 U14). Hadi 2026-12-16 23:41: test output is NOT accepted into production (accept_output false); judged only to learn if the template is good, the owed fresh check is minted as production
  after graduation.'
source:
- plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/unit-13.pdf @a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770
- plans/context/units/unit-13/TRANSCRIPT_LOCKED.md @891091586b0b068682b802edec3de8a8dee53aabd6b800b49771fd1f278d3d3f
- plans/context/STANDARDS.draft.json @b04207904d6e01f4e118d5bdd870f5b6302955a9eac876621c8d799b3c8d1169
scope:
  video: section-zero
  unit: unit-13
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6/fresh_check_a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770.md
- plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6/fresh_status_a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770.json
- plans/hq/inbox_noema/PDF-FRESH-CHECK-U13-noema-R6-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6/fresh_check_a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770.md
- plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6/fresh_status_a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770.json
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Reviews-0108
claimed_at: '2026-12-17T06:10:32+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-17T06:13:53+00:00'
own_minutes: 3.4
attempts: 0
side: noema
run_kind: test
priority: 2
lead_inbox: inbox_noema
unit: unit-13
unit_dir: plans/context/units/unit-13
pdf: plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/unit-13.pdf
sha: a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770
transcript: plans/context/units/unit-13/TRANSCRIPT_LOCKED.md
transcript_sha: 891091586b0b068682b802edec3de8a8dee53aabd6b800b49771fd1f278d3d3f
video_json: plans/context/STANDARDS.draft.json
video_json_sha: b04207904d6e01f4e118d5bdd870f5b6302955a9eac876621c8d799b3c8d1169
panel_list: plans/job_instances/PDF-SEGMENT-U13-ravi-PROD/segments.json
segments_sha: a9bef04f76b6afeb7481178ceaac32df51101e1f91b7d731fd876a62670dc4b5
panel_map: plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/panel_map.json
panel_map_sha: 8b1d8d7984afd9aa762ea8c43018db0a0835a0b7a7f0d699ef710e7238a5c98f
assemble_record: plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/record.txt
assemble_record_sha: 42f4a0465b87ced5bd1e0d70c0de2fc85695a78d4e3e393e282ddb11d78ee7ca
chain_makers:
- Forward-1330
- TestB-1325
accept_output: false
input_sha: 9a6f1e90d63608befb90d5024fed6bb3883959f7
history:
- 2026-12-17T04:46:55+00:00 PLANNED->PENDING minted
- 2026-12-17T04:48:20+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-17T06:10:32+00:00 CLAIMABLE->CLAIMED by Reviews-0108
- 2026-12-17T06:13:53+00:00 CLAIMED->RUNNING
- 2026-12-17T06:13:53+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6/fresh_status_a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770.json
- '2026-12-17T06:49:19+00:00 SUBMITTED->SUBMITTED review reassigned ravi-cross-review -> fallback-lane: review deadline 30m exceeded: submitted 2026-12-17T06:13:53+00:00, age 35m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-17T06:50:20+00:00 SUBMITTED->IN_REVIEW by ravi-main-xreview
- '2026-12-17T06:50:20+00:00 IN_REVIEW->REJECTED Ravi-side lead cross-review hq/lane_wakeup/Main/20261217-0650-xreview-PDF-FRESH-CHECK-U13-noema-R6.md: checks pass at pinned standards, but lead sample 5
  verdicts vs pages 2-3: P7 PASS and P8 PASS wrong (fields/town/village never lettered), S6 scope wrong; >1 wrong per review_method. Type ambiguity: 9/24 items diverge from ravi copy on same input (video-layer
  standards at PDF layer)'
kill_at: '2026-12-17T06:30:32+00:00'
skill_path: plans/job_types/_skills/PDF-FRESH-CHECK.skill.md
skill_sha: f8e7dc10af7a1ca6a202a7848781f45e7765e6d7fd3d435d6be9afd4f962dbfc
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
claimed_head: e654f7f9663827e3af105b4f10ea3581c58c313f
seal_output: plans/job_instances/PDF-FRESH-CHECK-U13-noema-R6/fresh_status_a2f7ce633c7ed3eb22787d50ab54d417168dfb2bf9226b82c35c5d93d32a4770.json
reassigned_from: ravi-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-17T06:13:53+00:00, age 35m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-17T06:49:19+00:00'
reviewed_at: '2026-12-17T06:50:20+00:00'
reviewed_by_fallback: main after ?m deadline
review_wait_minutes: 36.5
review:
  by: ravi-main-xreview
  verdict: 'no'
  evidence: 'Ravi-side lead cross-review hq/lane_wakeup/Main/20261217-0650-xreview-PDF-FRESH-CHECK-U13-noema-R6.md: checks pass at pinned standards, but lead sample 5 verdicts vs pages 2-3: P7 PASS and
    P8 PASS wrong (fields/town/village never lettered), S6 scope wrong; >1 wrong per review_method. Type ambiguity: 9/24 items diverge from ravi copy on same input (video-layer standards at PDF layer)'
  at: '2026-12-17T06:50:20+00:00'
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
