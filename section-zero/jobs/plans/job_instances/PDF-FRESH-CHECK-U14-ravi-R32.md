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
  path: plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32.md
  check: python3 plans/core/jobs/pdf_fresh_check.py blind plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32.md --instances-dir plans/job_instances --pdf plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/unit-14.pdf
    --sha 33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9 --transcript plans/context/units/unit-14/TRANSCRIPT_LOCKED.md --transcript-sha 4036b1c277339a77966eef5d54d2bd2ce8378996784dbf81c3c86fea321c5b10
    --video-json plans/context/STANDARDS.draft.json --video-json-sha cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32/fresh_check_33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9.md
  check: python3 plans/core/jobs/pdf_fresh_check.py report plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32/fresh_check_33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9.md --pdf plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/unit-14.pdf
    --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U14-ravi-PROD/segments.json --panels-sha f24a162d158ea988c9c42e3fe2d9ed599eb70c9f26c2fa32f6ba809441552c26 --panel-map
    plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/panel_map.json --panel-map-sha 489cf07b26b0b4c1144059784a32557c4e4c7a964c7588d7bc5de22e33411eef --assemble-record plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/record.txt
    --assemble-record-sha 07d710e33b9d96efbd766e735513e5e936354c98f8f20d316580d49526a8be73
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32/fresh_status_33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9.json
  check: python3 plans/core/jobs/pdf_fresh_check.py status plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32/fresh_status_33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9.json --pdf plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/unit-14.pdf
    --report plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32/fresh_check_33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9.md --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U14-ravi-PROD/segments.json
    --panels-sha f24a162d158ea988c9c42e3fe2d9ed599eb70c9f26c2fa32f6ba809441552c26 --panel-map plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/panel_map.json --panel-map-sha 489cf07b26b0b4c1144059784a32557c4e4c7a964c7588d7bc5de22e33411eef
    --assemble-record plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/record.txt --assemble-record-sha 07d710e33b9d96efbd766e735513e5e936354c98f8f20d316580d49526a8be73
- kind: hq_note
  path: plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32.files/submit.md
  check: python3 plans/core/jobs/pdf_fresh_check.py note plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32.files/submit.md --instance PDF-FRESH-CHECK-U14-ravi-R32 --status plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32/fresh_status_33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-FRESH-CHECK-U14-ravi-R32
type_version: 13
lifecycle: DONE
held_on: ''
objective: 'PDF-FRESH-CHECK round R32, ravi side, unit-14 (remint replacing BLOCKED PDF-FRESH-CHECK-U14-ravi-R26/R100, chain_makers frozen at mint; blind gate now derives makers at run time CHAINRT-2211):
  independently score the v15 blind V44 PDF plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/unit-14.pdf (sha256 33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9, cover score withheld) against
  transcript and standards. R26 ended one-sided (ravi copy BLOCKED) so this sha still has no two-sided fresh check. Aspect: ending - unit-14 returns to the workshop to answer the opening question; judge
  whether the close resolves the film''s arc from the transcript alone, plus every standard and panel. Same input both sides. accept_output false.'
source:
- plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/unit-14.pdf @33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9
- plans/context/units/unit-14/TRANSCRIPT_LOCKED.md @4036b1c277339a77966eef5d54d2bd2ce8378996784dbf81c3c86fea321c5b10
- plans/context/STANDARDS.draft.json @cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
scope:
  video: section-zero
  unit: unit-14
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32/fresh_check_33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9.md
- plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32/fresh_status_33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9.json
- plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32/fresh_check_33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9.md
- plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32/fresh_status_33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9.json
depends_on_instances:
- PDF-ASSEMBLE-U14-ravi-REG6
parent_instance: ''
redo_of: ''
deadline: ''
maker_run: ''
held_minutes: 0
done_at: '2026-12-18T05:42:35+00:00'
own_minutes: 4.1
attempts: 1
side: ravi
run_kind: test
priority: 1
lead_inbox: inbox_ravi
accept_output: false
hadi_exception: 'Hadi 2026-12-17 14:52 EST: flawed rounds deleted and reminted from scratch; Hadi 22:10-22:12 clear every blocked object; renews 12:48 100 shared PDF-chain test jobs'
unit: unit-14
unit_dir: plans/context/units/unit-14
pdf: plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/unit-14.pdf
sha: 33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9
transcript: plans/context/units/unit-14/TRANSCRIPT_LOCKED.md
transcript_sha: 4036b1c277339a77966eef5d54d2bd2ce8378996784dbf81c3c86fea321c5b10
video_json: plans/context/STANDARDS.draft.json
video_json_sha: cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
panel_list: plans/job_instances/PDF-SEGMENT-U14-ravi-PROD/segments.json
segments_sha: f24a162d158ea988c9c42e3fe2d9ed599eb70c9f26c2fa32f6ba809441552c26
panel_map: plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/panel_map.json
panel_map_sha: 489cf07b26b0b4c1144059784a32557c4e4c7a964c7588d7bc5de22e33411eef
assemble_record: plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/record.txt
assemble_record_sha: 07d710e33b9d96efbd766e735513e5e936354c98f8f20d316580d49526a8be73
chain_makers:
- Execute-1149
- Forward-1112
- Execute-0416
- Production-1851
- Context-1102
- Production-0441
- Context-W101634
input_space: unit-14 whole-unit v15 blind V44 PDF 33298f2da071 (PDF-ASSEMBLE-U14-ravi-REG6); R32 two-sided remint of one-sided R26; ending/arc-closure aspect
minted_by: ravi
input_sha: 98a295a186e65f937e7a6d63f81f21210416d975
skill_path: plans/job_types/_skills/PDF-FRESH-CHECK.skill.md
skill_sha: f8e7dc10af7a1ca6a202a7848781f45e7765e6d7fd3d435d6be9afd4f962dbfc
held_since: ''
critique:
- pass: 1
  by: ravi-unblock
  at: '2026-12-18T03:23:45+00:00'
  verdict: clean
  note: 'pass 1: audit clean; remint of BLOCKED U14-ravi-R26/R100 (deleted UNBLOCK-FRESH6-2217); input PDF-ASSEMBLE-U14-ravi-REG6/unit-14.pdf sha256 33298f2d v15 cover-withheld, all 6 pinned shas recomputed
    from bytes (64 hex); chain_makers derived from claim history of 7 unit-14 producer identities incl. late Production-1851/Forward-1112; blind gate now run-time derived (CHAINRT-2211); same input both
    sides; R32 unused; accept_output false'
  side: ravi
- pass: 2
  by: noema-pipeline-next2255
  at: '2026-12-18T03:45:51+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN: PDF-FRESH-CHECK-U14-ravi-R32 pri1 v13; skill_sha f8e7dc10af7a injected-body sha verified recomputed from landed skill file equal both copies D19, input_sha 98a295a1
    identical pair, source sha256 pins 3/3 verified (pdf sha in ASSEMBLE-U14-ravi-REG6 record, transcript+standards recomputed) plus segments/panel_map/record sha256 recomputed exact, dep ASSEMBLE-U14-ravi-REG6
    DONE, chain_makers 7 filled, targets side-disjoint, pass1 clean, no MISSING; PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-18T03:23:24+00:00 PLANNED->PENDING minted
- 2026-12-18T03:45:51+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next2255
- 2026-12-18T04:51:03+00:00 CLAIMABLE->CLAIMED by Learning-2337
- 2026-12-18T05:11:48+00:00 CLAIMED->KILLED passed kill_at 2026-12-18T05:11:03+00:00 (20 min)
- '2026-12-18T05:34:34+00:00 KILLED->CLAIMABLE attempt 1: fresh lane claim: prior claim Learning-2337 passed kill_at 2026-12-18T05:11:03Z no seal no partial output; inputs unchanged identical input_sha
  98a295a1 pair PDF-FRESH-CHECK-U14-noema-R32 DONE; audit findings [] p2 clean, 6/6 pins recomputed, skill injected-body f8e7dc10 verified equal both copies'
- 2026-12-18T05:38:28+00:00 CLAIMABLE->CLAIMED by TestB-0037
- 2026-12-18T05:42:35+00:00 CLAIMED->RUNNING
- 2026-12-18T05:42:35+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32/fresh_check_33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9.md
- 2026-12-18T05:44:45+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
- 2026-12-18T05:49:17+00:00 IN_REVIEW->DONE cross-review yes noema-pipeline-next0135 sample5 0 wrong
run_by_other_side: noema-Learning after 65m claim deadline
paired_makers:
- Learning
- noema
killed_count: 1
attempt_history:
- id: PDF-FRESH-CHECK-U14-ravi-R32
  by: Learning-2337
  at: '2026-12-18T05:34:34+00:00'
  verdict: killed/reactivated
  cause: 'fresh lane claim: prior claim Learning-2337 passed kill_at 2026-12-18T05:11:03Z no seal no partial output; inputs unchanged identical input_sha 98a295a1 pair PDF-FRESH-CHECK-U14-noema-R32 DONE;
    audit findings [] p2 clean, 6/6 pins recomputed, skill injected-body f8e7dc10 verified equal both copies'
changes:
- 'fresh lane claim: prior claim Learning-2337 passed kill_at 2026-12-18T05:11:03Z no seal no partial output; inputs unchanged identical input_sha 98a295a1 pair PDF-FRESH-CHECK-U14-noema-R32 DONE; audit
  findings [] p2 clean, 6/6 pins recomputed, skill injected-body f8e7dc10 verified equal both copies'
claimed_by: TestB-0037
claimed_at: '2026-12-18T05:38:28+00:00'
kill_at: '2026-12-18T05:58:28+00:00'
chain_strikes: 0
style_sha: f0105a9228c2ead5d3ad8077128488ebadd8a2f48ae45bcf4d43af4e183481c9
step_stamps_missing: true
seal_output: plans/job_instances/PDF-FRESH-CHECK-U14-ravi-R32/fresh_check_33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9.md
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: checks 4/4 done 0.621
  at: '2026-12-18T05:44:45+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-18T05:44:45+00:00'
review:
  by: noema-pipeline-next0135
  verdict: 'yes'
  evidence: 'cross-review noema sample5 0 wrong viewed cold rendered PDF sha256 33298f2d verified: T1 FAIL P5 caption drops opening sentence pronoun antecedent missing, V5 FAIL typed captions below plates no balloons, V44 PASS sole PatrickHand-Regular embedded subset pdffonts, P6 FAIL blank glowing paper no lettered transformers name, P9 FAIL doorway no Chapter One card; check/status/submit bound pdf sha done 0.621 recomputed 18/29 standards 10 pass 9 fail panels 8 pass 2 fail off equals FAIL ids std T1 V1 V2 V5 V8 V25 V26 V27 V41 panel P6 P9 panels without visual none; pins sha256 recomputed transcript 4036b1c2 standards cd3798bd segments f24a162d panel_map 489cf07b record 07d710e3 exact dep ASSEMBLE-U14-ravi-REG6 DONE record pdf_sha bound; blind maker TestB-0037 absent chain_makers side-review yes TestB-agent cover score withheld; skill_sha f8e7dc10 injected-body verified; verdict yes'
  at: '2026-12-18T05:49:17+00:00'
reviewed_at: '2026-12-18T05:49:17+00:00'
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
