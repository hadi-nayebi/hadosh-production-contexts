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
  path: plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22.md
  check: python3 plans/core/jobs/pdf_fresh_check.py blind plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22.md --instances-dir plans/job_instances --pdf plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/unit-11.pdf
    --sha 8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277 --transcript plans/context/units/unit-11/TRANSCRIPT_LOCKED.md --transcript-sha 8a4e10fea16a0a3f5261308a62677acb03f2b128565d063ac38538191ac31787
    --video-json plans/context/STANDARDS.draft.json --video-json-sha cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22/fresh_check_8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277.md
  check: python3 plans/core/jobs/pdf_fresh_check.py report plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22/fresh_check_8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277.md --pdf plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/unit-11.pdf
    --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json --panels-sha f24e72e107c29ce6f07c0882be8144e9bfcc91f1ba9fd3e6d484d2babf87ff1d --panel-map
    plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/panel_map.json --panel-map-sha 87774864d68dc1fbdb6a0aea579e1ddeb50f038ddbe0cde13041604496c897ec --assemble-record plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/record.txt
    --assemble-record-sha 2fc1b6c1e6895ff1027cc1dda39225c3651a1d1a1fa219a03ef3b95b9080d796
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22/fresh_status_8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277.json
  check: python3 plans/core/jobs/pdf_fresh_check.py status plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22/fresh_status_8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277.json --pdf plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/unit-11.pdf
    --report plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22/fresh_check_8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277.md --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json
    --panels-sha f24e72e107c29ce6f07c0882be8144e9bfcc91f1ba9fd3e6d484d2babf87ff1d --panel-map plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/panel_map.json --panel-map-sha 87774864d68dc1fbdb6a0aea579e1ddeb50f038ddbe0cde13041604496c897ec
    --assemble-record plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/record.txt --assemble-record-sha 2fc1b6c1e6895ff1027cc1dda39225c3651a1d1a1fa219a03ef3b95b9080d796
- kind: hq_note
  path: plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22.files/submit.md
  check: python3 plans/core/jobs/pdf_fresh_check.py note plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22.files/submit.md --instance PDF-FRESH-CHECK-U11-ravi-R22 --status plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22/fresh_status_8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: noema-pipeline-exec-next7
instance_id: PDF-FRESH-CHECK-U11-ravi-R22
type_version: 12
lifecycle: DONE
held_on: ''
objective: 'PDF-FRESH-CHECK round R22 v12, ravi side, unit-11: independently score the v15 blind V44 PDF plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/unit-11.pdf (sha256 8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277)
  produced by DONE PDF-ASSEMBLE-U11-ravi-REG6 (cover score/changes/gaps withheld, pdf_checks assembled --refuse-maker-score PASS, fonts PatrickHand-Regular only) against transcript and standards; first
  blind-eligible input for unit-11 (earlier R2/R13/R14 judged pre-v15 PDFs whose cover carried the maker score). Aspect: arc position: unit-11 opens by zooming back out to the exploded token space and builds
  tokens -> words -> phrases -> sentences -> prompt, ending on the context window and the hinge to attention (unit-12); judge whether the 5-page PDF carries that build-up and lands the hinge on its last
  page from the transcript alone, with no maker score visible. chain_makers = every maker_run/claimed_by of unit-11 ASSEMBLE/RAISE10/APPLY instances in the registry at mint. Same input both sides (ravi-side
  ASSEMBLE copy). accept_output false.'
source:
- plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/unit-11.pdf @8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277
- plans/context/units/unit-11/TRANSCRIPT_LOCKED.md @8a4e10fea16a0a3f5261308a62677acb03f2b128565d063ac38538191ac31787
- plans/context/STANDARDS.draft.json @cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
scope:
  video: section-zero
  unit: unit-11
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22/fresh_check_8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277.md
- plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22/fresh_status_8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277.json
- plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22.files/submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22/fresh_check_8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277.md
- plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22/fresh_status_8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277.json
depends_on_instances:
- PDF-ASSEMBLE-U11-ravi-REG6
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: TestB-1722
claimed_at: '2026-12-17T22:23:44+00:00'
maker_run: ''
held_since: ''
held_minutes: 0
done_at: '2026-12-17T22:28:14+00:00'
own_minutes: 4.5
attempts: 0
side: ravi
run_kind: test
priority: 1
lead_inbox: inbox_ravi
accept_output: false
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST main chat: 100 shared PDF-chain test jobs, distinct real input per round, exact producer dependencies; Hadi 14:15 minting never stops; first blind (v15 cover-withheld)
  input for this unit'
unit: unit-11
unit_dir: plans/context/units/unit-11
pdf: plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/unit-11.pdf
sha: 8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277
transcript: plans/context/units/unit-11/TRANSCRIPT_LOCKED.md
transcript_sha: 8a4e10fea16a0a3f5261308a62677acb03f2b128565d063ac38538191ac31787
video_json: plans/context/STANDARDS.draft.json
video_json_sha: cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
panel_list: plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json
segments_sha: f24e72e107c29ce6f07c0882be8144e9bfcc91f1ba9fd3e6d484d2babf87ff1d
panel_map: plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/panel_map.json
panel_map_sha: 87774864d68dc1fbdb6a0aea579e1ddeb50f038ddbe0cde13041604496c897ec
assemble_record: plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/record.txt
assemble_record_sha: 2fc1b6c1e6895ff1027cc1dda39225c3651a1d1a1fa219a03ef3b95b9080d796
chain_makers:
- Execute-0346
- Production-2359
- Context-0158
- Context-1646
input_space: 'unit-11 whole-unit v15 blind V44 PDF 8a423921c833 (PDF-ASSEMBLE-U11-ravi-REG6); aspect arc position: unit-11 opens by zooming back out to the exploded token space and '
minted_by: ravi
input_sha: 796a2f157031f2fe54b2dad0729ca03c985173d3
critique:
- pass: 1
  by: ravi-mint-pdf2
  at: '2026-12-17T22:11:22+00:00'
  verdict: clean
  note: 'pass1 minting side (critiqued twice: audit clean p0 x2 + pdf_fresh_check blind PASS on a probe-claimed copy): input = DONE PDF-ASSEMBLE-U11-ravi-REG6 unit-11.pdf sha256 8a423921c833 (git blob 8b9cd91c
    at fresh head 0834e9d3), pdffonts PatrickHand-Regular only emb/sub, page 1 score/changes/gaps withheld, pdf_checks assembled 5 pages --refuse-maker-score PASS; source exactly [PDF, transcript, standards]
    at sha256; chain_makers = registry makers of unit-11 ASSEMBLE/RAISE10/APPLY (Execute-0346, Production-2359, Context-0158, Context-1646); pair identical; type v12 current; round R22 unused for this type;
    minted_by ravi; accept_output false. Pass 2 owed by noema.'
  side: ravi
- pass: 2
  by: noema-pipeline-next1718
  at: '2026-12-17T22:15:49+00:00'
  verdict: clean
  note: 'pass2 noema targeted: pair identical input_sha 796a2f15, source PDF ASSEMBLE-U11-ravi-REG6 unit-11.pdf sha256 8a423921 record pdf_sha binds it panel_count14 expected_pages5 panel_map P1-P14, dep
    ASSEMBLE-U11-ravi-REG6 DONE, chain_makers filled pass1, targets side-disjoint own R22 dirs, no MISSING placeholder; inputs ready'
  side: noema
history:
- 2026-12-17T22:09:16+00:00 PLANNED->PENDING minted
- 2026-12-17T22:15:49+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next1718
- 2026-12-17T22:23:44+00:00 CLAIMABLE->CLAIMED by TestB-1722
- 2026-12-17T22:28:14+00:00 CLAIMED->RUNNING
- 2026-12-17T22:28:14+00:00 RUNNING->SUBMITTED output plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22/fresh_check_8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277.md
- 2026-12-17T22:30:23+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
- '2026-12-17T23:00:28+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> fallback-lane: review deadline 30m exceeded: submitted 2026-12-17T22:28:14+00:00, age 32m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-17T23:02:44+00:00 IN_REVIEW->DONE cross-review yes noema-pipeline-exec-next7 sample5 0 wrong
skill_path: plans/job_types/_skills/PDF-FRESH-CHECK.skill.md
skill_sha: f8e7dc10af7a1ca6a202a7848781f45e7765e6d7fd3d435d6be9afd4f962dbfc
style_sha: c201dc1fcc0f5224d4b2f820ee4f0ee92906c29ccd4626f300aac3b543296764
kill_at: '2026-12-17T22:43:44+00:00'
step_stamps_missing: true
seal_output: plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R22/fresh_check_8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277.md
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: TestB 1722 fresh-check done 0.645 checks 4/4
  at: '2026-12-17T22:30:23+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-17T22:30:23+00:00'
reassigned_from: noema-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-17T22:28:14+00:00, age 32m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-17T23:00:28+00:00'
review:
  by: noema-pipeline-exec-next7
  verdict: 'yes'
  evidence: 'cross-review noema sample5 0 wrong: fresh_check+fresh_status+submit in git, pdf sha256 8a423921 verified locally = ASSEMBLE-U11-ravi-REG6 unit-11.pdf pin, 5 pages cover score withheld blind v15, sole font PatrickHand-Regular embedded subset (V44 PASS), P1 FAIL no caption/labels/exploded token space, P2 FAIL five unreadable glyph icons boat/ness unlettered, P6 FAIL generic starfield no dictionaries/training, P14 PASS two windows same arrow opposite ways catch hinge, T1 FAIL P1 caption absent and bridge lines dropped; status done 0.645 off list matches report FAIL ids; maker TestB-1722 side-review yes TestB-agent; verdict yes'
  at: '2026-12-17T23:02:44+00:00'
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
