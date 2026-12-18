---
type_id: PDF-FRESH-CHECK
title: Independently score one exact PDF sha against the standards
group: pdf
subgroup: pdf-80-path
version: 12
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
  or one N/A line with why (v12 A-137: a standard that cannot apply to this PDF; never on a panel) per standard id of the three groups, one PASS/FAIL line per panel with what is seen, panels without a visual)
  and fresh_status_<sha>.json (sha256_checked, done = weighted PASS share over PASS|FAIL verdicts only, N/A standards excluded from numerator and denominator (standard verdicts weigh structure fresh_standard_weight,
  panel verdicts weigh 1), off = FAIL ids), the file pdfscore reads'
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
  path: plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13.md
  check: python3 plans/core/jobs/pdf_fresh_check.py blind plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13.md --instances-dir plans/job_instances --pdf plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf
    --sha 6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38 --transcript plans/context/units/unit-09/TRANSCRIPT_LOCKED.md --transcript-sha 42e208e4dfe4cb3d7ae4aa3781bd279801fdae14d55d09937664f2fc4a7d07e1
    --video-json plans/context/STANDARDS.draft.json --video-json-sha cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13/fresh_check_6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38.md
  check: python3 plans/core/jobs/pdf_fresh_check.py report plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13/fresh_check_6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38.md --pdf plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf
    --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json --panels-sha 8882965da5c4952d2e17039349af91f28e356b6375dbfd3056300fd7a7ea51d1 --panel-map
    plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/panel_map.json --panel-map-sha a1e5d96744ecb27316d3eedccbb84181ac50b50535d6ee7c285b186dc7ca1ded --assemble-record plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt
    --assemble-record-sha fb7f41593a295a39d78b554f4ed78bcdeea12f2e75ac43b92210b95778ea1911
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13/fresh_status_6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38.json
  check: python3 plans/core/jobs/pdf_fresh_check.py status plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13/fresh_status_6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38.json --pdf plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf
    --report plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13/fresh_check_6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38.md --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
    --panels-sha 8882965da5c4952d2e17039349af91f28e356b6375dbfd3056300fd7a7ea51d1 --panel-map plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/panel_map.json --panel-map-sha a1e5d96744ecb27316d3eedccbb84181ac50b50535d6ee7c285b186dc7ca1ded
    --assemble-record plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt --assemble-record-sha fb7f41593a295a39d78b554f4ed78bcdeea12f2e75ac43b92210b95778ea1911
- kind: hq_note
  path: plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13.files/submit.md
  check: python3 plans/core/jobs/pdf_fresh_check.py note plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13.files/submit.md --instance PDF-FRESH-CHECK-U9-noema-R13 --status plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13/fresh_status_6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-FRESH-CHECK-U9-noema-R13
type_version: 12
lifecycle: BLOCKED
held_on: 'ASSEMBLE v15+ cover-withheld unit-09 PDF (maker score rendered on cover p1 of REG5 sha 6c5ca92d: score 79.0 raw 91.0 held<=79 cap 79, ENGFIX2 blindness leak) + FRESH pair delete/remint on that sha; blind seal impossible on this input'
objective: 'PDF-FRESH-CHECK star-farm round R13, noema side, real owed work: independently score the current V44 unit-09 assembled PDF plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf (sha256 6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38)
  against transcript and standards; no fresh_status exists for this sha; unit differs from the previous round. chain_makers = every maker_run/claimed_by of unit-09 ASSEMBLE/RAISE10/APPLY instances (registry-complete,
  fixes the chain_makers BLOCKED pattern of U8-R9/U11-R8/U6-R12). Same input both sides. Minted per Hadi 2026-12-17 12:35-12:42 mint-all order; accept_output false.'
source:
- plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf @6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38
- plans/context/units/unit-09/TRANSCRIPT_LOCKED.md @42e208e4dfe4cb3d7ae4aa3781bd279801fdae14d55d09937664f2fc4a7d07e1
- plans/context/STANDARDS.draft.json @cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
scope:
  video: section-zero
  unit: unit-09
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13/fresh_check_6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38.md
- plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13/fresh_status_6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38.json
- plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13/fresh_check_6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38.md
- plans/job_instances/PDF-FRESH-CHECK-U9-noema-R13/fresh_status_6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38.json
depends_on_instances:
- PDF-ASSEMBLE-U9-ravi-REG5
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: noema-pipeline-next2335
claimed_at: '2026-12-18T02:21:51+00:00'
maker_run: ''
held_since: '2026-12-18T02:21:51+00:00'
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 1
side: noema
run_kind: test
priority: 1
lead_inbox: inbox_noema
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:35-12:42 EST main chat: mint ALL star-farming test rounds for every ungraduated PDF-chain type at once, now (all of them, not two or three at a time); renews Hadi 2026-12-16
  23:38-23:50 mint-all and D67 reservoir'
unit: unit-09
unit_dir: plans/context/units/unit-09
pdf: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf
sha: 6c5ca92d7633c18e946fd7e5255dcfe44277b3ba0d9067180acc1f31c9e79f38
transcript: plans/context/units/unit-09/TRANSCRIPT_LOCKED.md
transcript_sha: 42e208e4dfe4cb3d7ae4aa3781bd279801fdae14d55d09937664f2fc4a7d07e1
video_json: plans/context/STANDARDS.draft.json
video_json_sha: cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
panel_list: plans/job_instances/PDF-SEGMENT-U9-ravi-R6/segments.json
segments_sha: 8882965da5c4952d2e17039349af91f28e356b6375dbfd3056300fd7a7ea51d1
panel_map: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/panel_map.json
panel_map_sha: a1e5d96744ecb27316d3eedccbb84181ac50b50535d6ee7c285b186dc7ca1ded
assemble_record: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/record.txt
assemble_record_sha: fb7f41593a295a39d78b554f4ed78bcdeea12f2e75ac43b92210b95778ea1911
chain_makers:
- TestB-1042
- Forward-1048
- Execute-0404
- Production-0400
input_space: unit-09 whole-unit PDF 6c5ca92d7633 (current V44 ASSEMBLE PDF-ASSEMBLE-U9-ravi-REG5)
minted_by: ravi
input_sha: cb096375154a70d7dbb7764e8c8b2c452c5ef3f4
critique:
- pass: 1
  by: ravi-main
  at: '2026-12-17T18:05:01+00:00'
  verdict: fixed
  note: 'pass 1 (minting side): mint_critique audit C1-C57 clean on PDF-FRESH-CHECK-U9-noema-R13; inputs exist at pinned sha, current V44 PatrickHand PDF (pdffonts), same input as its other-side copy, objective
    names the round''s distinct unit/aspect, accept_output false'
  side: ravi
  fixes:
  - 'C51: dropped template-carried skill_path (no skill_sha); claim pins the skill pair (jobs.py D18)'
- pass: 2
  by: noema-audit1307
  at: '2026-12-17T18:13:58+00:00'
  verdict: clean
  note: 'pass 2 (non-minting side, Hadi 13:07 audit answering r-1891): verified at fresh head 81fe7a0c pair same input_sha, side-named disjoint targets, every source present in remote tree at pinned blob
    sha, depends_on live/DONE, critique pass1 ravi-side read; no defect found'
  side: noema
history:
- 2026-12-17T17:55:23+00:00 PLANNED->PENDING minted
- 2026-12-17T19:16:17+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-18T00:29:30+00:00 CLAIMABLE->CLAIMED by Reviews-1918
- 2026-12-18T02:16:58+00:00 CLAIMED->KILLED kill-scan noema-pipeline-next2325 past kill_at 2026-12-18T00:49:30+00:00, no seal; cause: claimer Reviews-1918 wake ended without seal inside kill window; change: reactivate next unit attempts+1 claim fields cleared, different worker claims oldest-ready, never merge partial
- 2026-12-18T02:18:13+00:00 KILLED->CLAIMABLE reactivated noema-pipeline-next2330 kill-scan 095761cc expired claim, attempts 0->1, claim fields cleared, skill_sha f8e7dc10af7a verified sha256 of landed skill file, change: different worker claims oldest-ready pri1 fresh claim, never merge partial
- 2026-12-18T02:21:51+00:00 CLAIMABLE->CLAIMED by noema-pipeline-next2335 pri1 reactivated copy skill_sha f8e7dc10af7a verified sha256 landed skill file, no movable Ravi seal (SEGMENT U8-ravi-REG13 / SEG-CONTEXT U14S4-ravi-REG15 SUBMITTED side_review absent)
- 2026-12-18T02:21:51+00:00 CLAIMED->BLOCKED blind cover check FAIL: pinned PDF 6c5ca92d p1 renders maker score 'score: 79.0 raw: 91.0 label: held<=79' + 'cap 79' (pdftotext p1, maker_score_hits ENGFIX2 pattern), pre-v15 ASSEMBLE REG5 not cover-withheld; no blind seal faked, owner delete/remint pair on v15+ cover-withheld sha
skill_path: plans/job_types/_skills/PDF-FRESH-CHECK.skill.md
skill_sha: f8e7dc10af7a1ca6a202a7848781f45e7765e6d7fd3d435d6be9afd4f962dbfc
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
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
3. Under `## Standards` write `- <id> PASS|FAIL p<n>: <evidence, at least 3 distinct words; reviewer judgment, format-checked only>` for every standard id of the three groups, or `- <id> N/A: <why it cannot apply to this PDF, at least 10 chars, no pages>` when the standard cannot apply to this PDF (v12 A-137) — never PASS with n/a / not-applicable evidence (refused), never N/A on a panel, never N/A on an id the standards mark must-apply; a standard marked N/A that the PDF visibly carries is a reviewer catch; under `## Panels without a visual` list those panels (each FAIL above) or `none` alone, never both; the report is exactly sha256 first line then ## Standards, ## Panels, ## Panels without a visual — no extra section, no prose outside (3 min).
4. Put `sha256: <full sha>` on the first line of fresh_check_<sha>.md; write fresh_status_<sha>.json with sha256_checked, done = weighted PASS share over PASS|FAIL verdicts only (N/A standards leave both numerator and denominator, so inapplicable standards cannot inflate done; standard verdicts weigh structure fresh_standard_weight, panel verdicts weigh 1, 3 decimals — many easy panel PASSes cannot dilute a standard FAIL), off = FAIL ids as `std:<id>` / `panel:<id>`; run the blind, report and status checks until all exit 0 (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- blind check exit 0: chain_makers filled (no duplicate entries) and verified complete against the job instance registry (every PDF-ASSEMBLE/PDF-RAISE10/PDF-APPLY maker for this unit is listed, sealed or unsealed (only dead lifecycles excluded), producer type_id read case-insensitively including a quoted "type_id" key; omitting an unsealed, lowercase-typed or quoted-type_id producer refuses), checker not in it (identity normalised by the shared canonicalisation (NFKC/NFKD, zero-width/format and combining marks stripped, homoglyphs folded to Latin including Cyrillic ghe, dash variants and underscore folded to hyphen, casefolded): RUN-1 and zero-width, fullwidth, combining-mark, en-dash, underscore and Cyrillic-ghe run-1 cannot check their own chain; a second front-matter block in the instance file refuses, so a bound identity cannot hide outside the parsed front matter; claimed_by/maker_run must be strings, list/dict identities refuse), duplicate YAML keys and capitalised, quoted, flow-mapping, hyphenated or indented repeats of bound front-matter keys refuse ("Claimed_by":, chain-makers:, scope {unit, Unit}), registry producer instances that are unreadable, maker-empty or scope.unit-mismatched (including naming variants u7/unit_07 for unit-07) refuse instead of being skipped, source exactly the minted pdf/transcript/video_json paths+shas and each minted sha is the actual sha256 of that file (banana shas refuse)
- report check exit 0: exact shape only (sha256 exactly one line and first naming the full sha, then ## Standards, ## Panels, ## Panels without a visual in that order and case; extra sections and prose outside refuse), every standard id of the groups has one verdict with pages inside the PDF, duplicate standard ids across groups refuse, duplicate fresh_standard_weight entries refuse, each of transcript/visual/structure a group shape (object or entry list of objects; a banana string or integer group refuses in report and status, never silently unjudged; dict-form group values are entry objects, a banana scalar definition such as visual {V7: banana} refuses), panel ids exactly equal PDF-SEGMENT segments.json at the pinned segments_sha (identity only) parsed with strict duplicate-key refusal, panel pages exactly equal the ASSEMBLE layout recomputed from panel_map order at panel_map_sha + record.txt at assemble_record_sha (record pdf_sha = judged PDF, panel_count = panel_map size, expected_pages = cover + ceil(panels/panels_per_page) = PDF pages; cover p1 carries no panel), exact segments.json key sets (top transcript_sha/unit/segments, segment id/beats/panels[/consolidations], panel id/beats, consolidation panel/beats/why; extra winner/evil/page/verdict keys and missing unit/transcript_sha refuse) and string panel ids (numeric ids refuse, invented panel_list refuses), every page after the cover has a described panel with a verdict, panels without a visual listed (each FAIL) or none alone (none-plus-list refuses), each description/evidence at least 3 distinct words (substance truth is reviewer-only, sampled by the lead)
- status check exit 0: sha256_checked is the full PDF sha, strict JSON (duplicate keys and unknown keys refuse, shape sha256_checked/done/off), done a non-bool number 0..1 equal to the weighted PASS share (fresh_standard_weight per standard verdict, 1 per panel; missing or duplicate weight = STOP), off equal to the FAIL ids, and pdfscore takes this file for this sha when it is the newest PDF
- submit note bound by pdf_fresh_check note: exact shape only — instance, result and done lines once each, exact case, no indent, no extra lines, result an exact sealed token (DONE but nothing was checked, Result: FAILED and indented repeats refuse), done equal to fresh_status done read strictly with non-bool done (done: banana, done: nan/NaN/inf non-finite, duplicate status done keys and status done true refuse)
- v12 A-137 N/A verdict (Ravi; evidence TestB lane 2352: a typed-caption wrong-kind U13 PDF read done 0.810 because ~40 inapplicable standards were marked PASS "n/a"): report check accepts `- <id> N/A: <why>` for standards only (why ≥ 10 chars, no pages), refuses a PASS whose evidence starts with n/a / not applicable, refuses N/A on a panel, refuses N/A on an id the standards file marks must-apply (must_apply list or entry flag; video.json/STANDARDS.json define none today, so none is invented); status check computes done over PASS|FAIL verdicts only, N/A excluded from numerator and denominator, all-N/A standards → share over panels only. Planted in `pdf_fresh_check.py --selftest`: n/a-as-PASS and not-applicable-as-PASS refused, N/A excluded from share (5/9 accepted, N/A-counted-as-PASS 8/12 refused), all-N/A standards computes over panels (2/3), N/A on a panel refused, short why refused, pages on N/A refused, must-apply N/A refused

## 5. Report + git stamp
Subject: `<instance_id> fresh check pdf sha`
Trailers: `Job-Type: PDF-FRESH-CHECK@v12` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Sha mismatch with the newest PDF: the check still stands for its sha; never relabel it to another sha.
