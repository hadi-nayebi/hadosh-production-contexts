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
  path: plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5.md
  check: python3 plans/core/jobs/pdf_fresh_check.py blind plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5.md --instances-dir plans/job_instances --pdf plans/job_instances/PDF-ASSEMBLE-U14-noema-R3/unit-14.pdf
    --sha 285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826 --transcript plans/context/units/unit-14/TRANSCRIPT_LOCKED.md --transcript-sha 4036b1c277339a77966eef5d54d2bd2ce8378996784dbf81c3c86fea321c5b10
    --video-json plans/context/STANDARDS.draft.json --video-json-sha b04207904d6e01f4e118d5bdd870f5b6302955a9eac876621c8d799b3c8d1169
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5/fresh_check_285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826.md
  check: python3 plans/core/jobs/pdf_fresh_check.py report plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5/fresh_check_285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826.md --pdf plans/job_instances/PDF-ASSEMBLE-U14-noema-R3/unit-14.pdf
    --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U14-ravi-PROD/segments.json --panels-sha f24a162d158ea988c9c42e3fe2d9ed599eb70c9f26c2fa32f6ba809441552c26 --panel-map
    plans/job_instances/PDF-ASSEMBLE-U14-noema-R3/panel_map.json --panel-map-sha 489cf07b26b0b4c1144059784a32557c4e4c7a964c7588d7bc5de22e33411eef --assemble-record plans/job_instances/PDF-ASSEMBLE-U14-noema-R3/record.txt
    --assemble-record-sha f54290757bd75a2b9415b7165f04468ed29ffcd2873e236f3d047daf994fb60b
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5/fresh_status_285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826.json
  check: python3 plans/core/jobs/pdf_fresh_check.py status plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5/fresh_status_285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826.json --pdf plans/job_instances/PDF-ASSEMBLE-U14-noema-R3/unit-14.pdf
    --report plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5/fresh_check_285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826.md --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U14-ravi-PROD/segments.json
    --panels-sha f24a162d158ea988c9c42e3fe2d9ed599eb70c9f26c2fa32f6ba809441552c26 --panel-map plans/job_instances/PDF-ASSEMBLE-U14-noema-R3/panel_map.json --panel-map-sha 489cf07b26b0b4c1144059784a32557c4e4c7a964c7588d7bc5de22e33411eef
    --assemble-record plans/job_instances/PDF-ASSEMBLE-U14-noema-R3/record.txt --assemble-record-sha f54290757bd75a2b9415b7165f04468ed29ffcd2873e236f3d047daf994fb60b
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-FRESH-CHECK-U14-ravi-R5-submit.md
  check: python3 plans/core/jobs/pdf_fresh_check.py note plans/hq/inbox_ravi/PDF-FRESH-CHECK-U14-ravi-R5-submit.md --instance PDF-FRESH-CHECK-U14-ravi-R5 --status plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5/fresh_status_285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-FRESH-CHECK-U14-ravi-R5
type_version: 11
lifecycle: DONE
held_on: ''
objective: 'PDF-FRESH-CHECK v11 round 5 unit-14 (new input; R1 U8, R2 U10, R3 U9, R4 U12): independently score the DONE PDF-ASSEMBLE output plans/job_instances/PDF-ASSEMBLE-U14-noema-R3/unit-14.pdf (sha256
  285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826) against transcript/visual/structure standards; same input both sides; noema assembly chosen so the U14 production pre-mint (ravi assembly)
  stays distinct; minted BN-2142 (noema lanes empty, Hadi 21:41)'
source:
- plans/job_instances/PDF-ASSEMBLE-U14-noema-R3/unit-14.pdf @285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826
- plans/context/units/unit-14/TRANSCRIPT_LOCKED.md @4036b1c277339a77966eef5d54d2bd2ce8378996784dbf81c3c86fea321c5b10
- plans/context/STANDARDS.draft.json @b04207904d6e01f4e118d5bdd870f5b6302955a9eac876621c8d799b3c8d1169
scope:
  video: section-zero
  unit: unit-14
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5/fresh_check_285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826.md
- plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5/fresh_status_285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826.json
- plans/hq/inbox_ravi/PDF-FRESH-CHECK-U14-ravi-R5-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5/fresh_check_285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826.md
- plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5/fresh_status_285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826.json
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-2150
claimed_at: '2026-12-17T02:51:52+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-17T02:56:02+00:00'
own_minutes: 4.2
attempts: 0
unit: unit-14
unit_dir: plans/context/units/unit-14
pdf: plans/job_instances/PDF-ASSEMBLE-U14-noema-R3/unit-14.pdf
sha: 285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826
transcript: plans/context/units/unit-14/TRANSCRIPT_LOCKED.md
transcript_sha: 4036b1c277339a77966eef5d54d2bd2ce8378996784dbf81c3c86fea321c5b10
video_json: plans/context/STANDARDS.draft.json
video_json_sha: b04207904d6e01f4e118d5bdd870f5b6302955a9eac876621c8d799b3c8d1169
panel_list: plans/job_instances/PDF-SEGMENT-U14-ravi-PROD/segments.json
segments_sha: f24a162d158ea988c9c42e3fe2d9ed599eb70c9f26c2fa32f6ba809441552c26
panel_map: plans/job_instances/PDF-ASSEMBLE-U14-noema-R3/panel_map.json
panel_map_sha: 489cf07b26b0b4c1144059784a32557c4e4c7a964c7588d7bc5de22e33411eef
assemble_record: plans/job_instances/PDF-ASSEMBLE-U14-noema-R3/record.txt
assemble_record_sha: f54290757bd75a2b9415b7165f04468ed29ffcd2873e236f3d047daf994fb60b
chain_makers:
- Context-1102
- Execute-1149
run_kind: test
priority: 2
side: ravi
lead_inbox: inbox_ravi
completes_star_pair: pairs PDF-FRESH-CHECK-U14-noema-R5 (same input/version both sides) BN-2142
input_sha: 98a295a186e65f937e7a6d63f81f21210416d975
history:
- 2026-12-17T02:49:28+00:00 PLANNED->PENDING minted
- 2026-12-17T02:49:43+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-17T02:51:52+00:00 CLAIMABLE->CLAIMED by TestB-2150
- 2026-12-17T02:56:02+00:00 CLAIMED->RUNNING
- 2026-12-17T02:56:02+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5/fresh_status_285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826.json
- 2026-12-17T02:57:42+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
- '2026-12-17T03:41:33+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> fallback-lane: review deadline 30m exceeded: submitted 2026-12-17T02:56:02+00:00, age 46m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-17T04:08:46+00:00 IN_REVIEW->DONE
kill_at: '2026-12-17T03:11:52+00:00'
skill_path: plans/job_types/_skills/PDF-FRESH-CHECK.skill.md
skill_sha: f8e7dc10af7a1ca6a202a7848781f45e7765e6d7fd3d435d6be9afd4f962dbfc
style_sha: f0105a9228c2ead5d3ad8077128488ebadd8a2f48ae45bcf4d43af4e183481c9
seal_output: plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R5/fresh_status_285de95c9332b188e614dffb62fb986992283f0afacd5e77d4083ed78d807826.json
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: checks 4/4, done 0.779 17 off as reported
  at: '2026-12-17T02:57:42+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-17T02:57:42+00:00'
reassigned_from: noema-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-17T02:56:02+00:00, age 46m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-17T03:41:33+00:00'
reviewed_at: '2026-12-17T04:08:46+00:00'
review_wait_minutes: 72.7
review:
  by: ravi-sprint2304b-agent
  verdict: 'yes'
  evidence: 'sprint2304b fallback-lane cross-review (reassigned_from noema-cross-review, reassigned_to fallback-lane, 30m deadline exceeded, D59 judgment drain, no star): deliverable checks 4/4 rerun verbatim
    exit 0, pdf sha256 285de95c recomputed match, done 0.779; sampled 5 verdicts vs rendered p2/p3 0 wrong: V8 FAIL pdfimages 960x540, V25 FAIL P3 two arrows never thirteen, V41 FAIL dark void vs workshop
    space, P6 FAIL blank glowing paper transformer unlettered, P3 PASS canoe kayak two tray arrows'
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
