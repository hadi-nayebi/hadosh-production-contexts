---
type_id: PDF-FRESH-CHECK
title: Independently score one exact PDF sha against the standards
group: pdf
subgroup: pdf-80-path
version: 13
style_examples: true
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
  path: plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42.md
  check: python3 plans/core/jobs/pdf_fresh_check.py blind plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42.md --instances-dir plans/job_instances --pdf plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
    --sha 7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09 --transcript plans/context/units/unit-07/TRANSCRIPT_LOCKED.md --transcript-sha e53c4aa8db917dc70a7d1e7dc6166f374faf98d5f94e56f14180791c499a5c40
    --video-json plans/context/STANDARDS.draft.json --video-json-sha 183d4a336ca8c6d6fd3123d103bc56937c4d072971ea3ab834b20a0e359d5171
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42/fresh_check_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.md
  check: python3 plans/core/jobs/pdf_fresh_check.py report plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42/fresh_check_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.md --pdf plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
    --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json --panels-sha d0439df6568868a206d1d9a48080e62e8842651e09c146123acf23d1a6d8459c --panel-map
    plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/panel_map.json --panel-map-sha dd5c3515c0e9231f5b20530f3a092cbbcd254524d12611121b30a9c0b69761d0 --assemble-record plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt
    --assemble-record-sha cf27650ff9f8dd316e663638916d45e162adab2565f8d78c627cd7c31e693d3a
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42/fresh_status_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.json
  check: python3 plans/core/jobs/pdf_fresh_check.py status plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42/fresh_status_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.json --pdf plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
    --report plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42/fresh_check_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.md --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
    --panels-sha d0439df6568868a206d1d9a48080e62e8842651e09c146123acf23d1a6d8459c --panel-map plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/panel_map.json --panel-map-sha dd5c3515c0e9231f5b20530f3a092cbbcd254524d12611121b30a9c0b69761d0
    --assemble-record plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt --assemble-record-sha cf27650ff9f8dd316e663638916d45e162adab2565f8d78c627cd7c31e693d3a
- kind: hq_note
  path: plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42.files/submit.md
  check: python3 plans/core/jobs/pdf_fresh_check.py note plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42.files/submit.md --instance PDF-FRESH-CHECK-U7-ravi-R42 --status plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42/fresh_status_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-FRESH-CHECK-U7-ravi-R42
type_version: 13
lifecycle: DONE
held_on: ''
objective: 'PDF-FRESH-CHECK round R42 v13, unit-07: independently score the first chain-assembled blind V44 PDF plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf (sha256 7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09)
  produced by DONE PDF-ASSEMBLE-U7-ravi-REG7 (cover score/changes/gaps withheld, pdf_checks assembled --pages 4 --refuse-maker-score PASS, fonts PatrickHand-Regular only, PDF-LEGIBILITY-U7-noema-R40 DONE
  verdict pass fail_count 0 on this sha) against transcript and standards; first fresh check ever minted for unit-07, baseline score for the RAISE10 R23 pair on this sha. Aspect: third-axis split: homes
  spread by floor area and age, timber cabin and stone cottage land close, materials axis pulls them apart and same-material homes point together, then both house and boat local maps feed the shared concept
  space; judge whether the 4-page PDF makes that split-and-regroup readable from the transcript alone, with no maker score visible. chain_makers = maker_run/claimed_by of unit-07 ASSEMBLE/RAISE10/APPLY
  chain at mint (same list as LEGIBILITY R40). Same input both sides (ravi-side ASSEMBLE copy, identical bytes both copies). accept_output false.'
source:
- plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf @7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09
- plans/context/units/unit-07/TRANSCRIPT_LOCKED.md @e53c4aa8db917dc70a7d1e7dc6166f374faf98d5f94e56f14180791c499a5c40
- plans/context/STANDARDS.draft.json @183d4a336ca8c6d6fd3123d103bc56937c4d072971ea3ab834b20a0e359d5171
scope:
  video: section-zero
  unit: unit-07
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42.md
- plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42/fresh_check_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.md
- plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42/fresh_status_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.json
- plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42/fresh_check_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.md
- plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42/fresh_status_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.json
depends_on_instances:
- PDF-ASSEMBLE-U7-ravi-REG7
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-0750
claimed_at: '2026-12-18T12:51:17+00:00'
maker_run: ''
held_minutes: 0
done_at: '2026-12-18T12:55:40+00:00'
own_minutes: 4.4
attempts: 0
side: ravi
run_kind: test
priority: 2
lead_inbox: inbox_ravi
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs, distinct real input per round, exact producer dependencies; Hadi 14:15 minting never stops; first fresh-check
  input for unit-07'
unit: unit-07
unit_dir: plans/context/units/unit-07
pdf: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
sha: 7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09
transcript: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
transcript_sha: e53c4aa8db917dc70a7d1e7dc6166f374faf98d5f94e56f14180791c499a5c40
video_json: plans/context/STANDARDS.draft.json
video_json_sha: 183d4a336ca8c6d6fd3123d103bc56937c4d072971ea3ab834b20a0e359d5171
panel_list: plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
segments_sha: d0439df6568868a206d1d9a48080e62e8842651e09c146123acf23d1a6d8459c
panel_map: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/panel_map.json
panel_map_sha: dd5c3515c0e9231f5b20530f3a092cbbcd254524d12611121b30a9c0b69761d0
assemble_record: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/record.txt
assemble_record_sha: cf27650ff9f8dd316e663638916d45e162adab2565f8d78c627cd7c31e693d3a
chain_makers:
- Production-1905
- Production-W101636
- Production-1635
- TestB-0525
- Context-0635
input_space: 'unit-07 whole-unit blind V44 PDF 7ca23f3786ee (PDF-ASSEMBLE-U7-ravi-REG7); aspect third-axis split: homes by floor area/age, materials axis splits cabin/cottage and regroups by material, house+boat
  maps feed concept space'
minted_by: ravi
same_input_reason: ''
skill_path: plans/job_types/_skills/PDF-FRESH-CHECK.skill.md
step_stamps_missing: true
input_sha: 1875710435b66c935a7532b7a2aa94cfe3cfd0bd
skill_sha: f8e7dc10af7a1ca6a202a7848781f45e7765e6d7fd3d435d6be9afd4f962dbfc
critique:
- pass: 1
  by: mint0734
  at: '2026-12-18T12:40:18+00:00'
  verdict: clean
  note: 'pass1 mint0734, 2 critique iterations: iter1 dry-fill pair diff only side/inbox/targets, no stale U9/R28/REG6/sha refs, source pins 3/3 sha256 verified (pdf 7ca23f37, transcript e53c4aa8, STANDARDS.draft
    183d4a33 current), panel_map dd5c3515 + record cf27650f + segments d0439df6 (SEGMENT-U7-ravi-R4 DONE) pinned, deps ASSEMBLE-U7-ravi-REG7 DONE, LEGIBILITY-U7-noema-R40 DONE pass fail_count 0 same sha,
    pdf_checks assembled --pages 4 --refuse-maker-score PASS, pdffonts PatrickHand-Regular only (no banned font), no prior FRESH U7 / no fresh_status registry for sha (not duplicate), chain_makers = LEGIBILITY
    R40 list, targets side-disjoint absent; iter2 minted R41 audit p0 C62 target_files lacked instance file (template flaw) so pair cancelled + reminted R42 with instance file first in target_files (Hadi
    14:52 batch delete+remint), R42 audit p0 clean both, identical input_sha 1875710435b6 + identical objective/source both copies, skill_sha f8e7dc10af7a pinned, pri2; pass2 owed non-maker side (noema)
    before CLAIMABLE'
  side: ravi
- pass: 2
  by: noema-pipeline-next0570
  at: '2026-12-18T12:48:19+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN: PDF-FRESH-CHECK-U7-ravi-R42 pri2 v13 ravi-minted; identical input_sha 1875710435b6 both copies same objective/source/scope/chain_makers/input_space, source sha256 pins
    3/3 verified (pdf 7ca23f37 in ASSEMBLE-U7-ravi-REG7 record, transcript and standards recomputed current) plus segments/panel_map/record sha256 recomputed exact, dep ASSEMBLE-U7-ravi-REG7 DONE, chain_makers
    5 filled, blind cover-withheld distinct third-axis input_space aspect, target_files incl instance file + submit.md both copies, targets side-disjoint absent fresh, held_on empty, pass1 clean present,
    no MISSING, skill_sha f8e7dc10af7a injected-body verified recomputed equal both copies; PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-18T12:39:42+00:00 PLANNED->PENDING minted
- 2026-12-18T12:48:19+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next0570
- 2026-12-18T12:51:17+00:00 CLAIMABLE->CLAIMED by TestB-0750
- 2026-12-18T12:55:40+00:00 CLAIMED->RUNNING
- 2026-12-18T12:55:40+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42/fresh_status_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.json
- 2026-12-18T12:57:40+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
- 2026-12-18T13:01:22+00:00 IN_REVIEW->DONE cross-review yes noema-pipeline-next0585 sample5 0 wrong
held_since: ''
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
kill_at: '2026-12-18T13:11:17+00:00'
seal_output: plans/job_instances/PDF-FRESH-CHECK-U7-ravi-R42/fresh_status_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.json
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: TestB 0750 checks 4/4 done 0.643
  at: '2026-12-18T12:57:40+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-18T12:57:40+00:00'
review:
  by: noema-pipeline-next0585
  verdict: 'yes'
  evidence: 'cross-review noema sample5 0 wrong viewed cold rendered PDF sha256 7ca23f37 verified: T1 FAIL P7 caption omits houseboat cutter patrol sentences, V5 FAIL typed PatrickHand captions below plates zero hand-lettered balloons, V44 PASS sole PatrickHand-Regular embedded subset pdffonts, P7 FAIL boats coloured steps houseboat cutter patrol unidentifiable unlabelled, P12 FAIL many coloured directions radiate unlabelled thirteen anchors cannot be counted; check/status/submit bound pdf sha done 0.643 recomputed 18/28 standards 10 pass 6 fail panels 8 pass 4 fail off equals FAIL ids panels without visual none; pins sha256 recomputed transcript e53c4aa8 standards 183d4a33 segments d0439df6 panel_map dd5c3515 record cf27650f exact dep ASSEMBLE-U7-ravi-REG7 DONE record pdf_sha bound; blind maker TestB-0750 absent chain_makers side-review yes TestB-agent cover score withheld; skill_sha f8e7dc10 injected-body verified; verdict yes'
  at: '2026-12-18T13:01:22+00:00'
reviewed_at: '2026-12-18T13:01:22+00:00'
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
