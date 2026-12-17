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
  path: plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R8.md
  check: python3 plans/core/jobs/pdf_fresh_check.py blind plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R8.md --instances-dir plans/job_instances --pdf plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG2/unit-11.pdf
    --sha 65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538 --transcript plans/context/units/unit-11/TRANSCRIPT_LOCKED.md --transcript-sha 8a4e10fea16a0a3f5261308a62677acb03f2b128565d063ac38538191ac31787
    --video-json plans/context/STANDARDS.draft.json --video-json-sha cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R8/fresh_check_65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538.md
  check: python3 plans/core/jobs/pdf_fresh_check.py report plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R8/fresh_check_65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538.md --pdf plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG2/unit-11.pdf
    --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json --panels-sha f24e72e107c29ce6f07c0882be8144e9bfcc91f1ba9fd3e6d484d2babf87ff1d --panel-map
    plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG2/panel_map.json --panel-map-sha 87774864d68dc1fbdb6a0aea579e1ddeb50f038ddbe0cde13041604496c897ec --assemble-record plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG2/record.txt
    --assemble-record-sha 0b61d85b7ad56a567a550a3038837ca6f855ec3ea0799716e1dbe5fb20000540
- kind: file
  path: plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R8/fresh_status_65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538.json
  check: python3 plans/core/jobs/pdf_fresh_check.py status plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R8/fresh_status_65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538.json --pdf plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG2/unit-11.pdf
    --report plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R8/fresh_check_65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538.md --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json
    --panels-sha f24e72e107c29ce6f07c0882be8144e9bfcc91f1ba9fd3e6d484d2babf87ff1d --panel-map plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG2/panel_map.json --panel-map-sha 87774864d68dc1fbdb6a0aea579e1ddeb50f038ddbe0cde13041604496c897ec
    --assemble-record plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG2/record.txt --assemble-record-sha 0b61d85b7ad56a567a550a3038837ca6f855ec3ea0799716e1dbe5fb20000540
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-FRESH-CHECK-U11-ravi-R8-submit.md
  check: python3 plans/core/jobs/pdf_fresh_check.py note plans/hq/inbox_ravi/PDF-FRESH-CHECK-U11-ravi-R8-submit.md --instance PDF-FRESH-CHECK-U11-ravi-R8 --status plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R8/fresh_status_65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-FRESH-CHECK-U11-ravi-R8
type_version: 12
lifecycle: PENDING
held_on: ''
objective: 'PDF-FRESH-CHECK v12 round 8, real owed work: unit-11 assembled PDF plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG2/unit-11.pdf (sha256 65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538)
  has no fresh check on this exact sha yet and needs one before pdfscore can score unit-11 toward the 80 gate; independently score it against transcript/visual/structure standards. Same input both sides.
  Unit-11 has no fresh-check instance at all (R1 U8, R2 U10, R3 U9, R4 U12, R5 U14, R6 U13 noema assembly, R7 queued U13 ravi assembly); distinct from the PDF-FRESH-CHECK-U6-*-R8 stamp-chain pair on unit-06.
  Hadi 2026-12-16 23:41: test output is NOT accepted into production (accept_output false); judged only to learn if the template is good, the owed fresh check is minted as production after graduation. Reservoir
  fill (Hadi 2026-12-17 01:46 mint-all reservoir): mint-on-claim consumes only when graduation-cap room opens (a round resolves without a star); if earlier rounds earn stars to 5/5 this fill never mints.'
source:
- plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG2/unit-11.pdf @65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538
- plans/context/units/unit-11/TRANSCRIPT_LOCKED.md @8a4e10fea16a0a3f5261308a62677acb03f2b128565d063ac38538191ac31787
- plans/context/STANDARDS.draft.json @cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
scope:
  video: section-zero
  unit: unit-11
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R8/fresh_check_65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538.md
- plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R8/fresh_status_65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538.json
- plans/hq/inbox_ravi/PDF-FRESH-CHECK-U11-ravi-R8-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R8/fresh_check_65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538.md
- plans/job_instances/PDF-FRESH-CHECK-U11-ravi-R8/fresh_status_65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538.json
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
maker_run: ''
held_since: ''
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
side: ravi
run_kind: test
priority: 2
lead_inbox: inbox_ravi
unit: unit-11
unit_dir: plans/context/units/unit-11
pdf: plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG2/unit-11.pdf
sha: 65eb160ee3ceaad4816ad57da2a74fa46390c3ef33a575cd8d0d375f2bb09538
transcript: plans/context/units/unit-11/TRANSCRIPT_LOCKED.md
transcript_sha: 8a4e10fea16a0a3f5261308a62677acb03f2b128565d063ac38538191ac31787
video_json: plans/context/STANDARDS.draft.json
video_json_sha: cd3798bd7fcfc65c4bf007e73796d5898aa9cf58835092b87e465ce0e2d2b91d
panel_list: plans/job_instances/PDF-SEGMENT-U11-ravi-PROD/segments.json
segments_sha: f24e72e107c29ce6f07c0882be8144e9bfcc91f1ba9fd3e6d484d2babf87ff1d
panel_map: plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG2/panel_map.json
panel_map_sha: 87774864d68dc1fbdb6a0aea579e1ddeb50f038ddbe0cde13041604496c897ec
assemble_record: plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG2/record.txt
assemble_record_sha: 0b61d85b7ad56a567a550a3038837ca6f855ec3ea0799716e1dbe5fb20000540
chain_makers:
- Production-2359
- Context-0158
accept_output: false
hadi_exception: Hadi 2026-12-17 01:46 mint-all reservoir (D67) + 02:15 'Create a reservoir of the minted jobs so that they get picked up' — reservoir minted CLAIMABLE now
input_sha: 796a2f157031f2fe54b2dad0729ca03c985173d3
critique:
- pass: 1
  by: ravi-pdfpush-audit
  at: '2026-12-17T07:35:12+00:00'
  verdict: clean
  note: pass1 deterministic audit C1-C10 clean (inputs exist, same input both sides, pins, version, held_on) at 02:3x EST
  side: ravi
- pass: 1
  by: Production
  at: '2026-12-17T07:36:09+00:00'
  verdict: flagged
  note: 'audit p1 clean, but manual pin check: pdf/transcript/segments/panel_map/record sha256 all match pins and pair same input both sides v12 priority2; FLAG blind check+video_json_sha abf1da27 vs STANDARDS.draft.json source pin and actual sha256 cd3798bd both copies, blind check will refuse; objective says v11 vs type_version12; ravi PENDING vs noema CLAIMABLE asymmetry. Remint/repin standards sha in check+resolve both copies, align objective version.'
  side: ravi
- pass: 2
  by: Learning
  at: '2026-12-17T08:50:03+00:00'
  verdict: flagged
  note: 'pass2: mint_critique audit p2 clean after fetching remote-present pdf/panel_map/record (local sync gap, not mint defect); all pins sha256 match (pdf 65eb160e, transcript 8a4e10fe, standards cd3798bd, segments f24e72e1, panel_map 87774864, record 0b61d85b); pass1 flag partly fixed (blind video_json_sha now cd3798bd, objective v12); FLAG remains: ravi copy PENDING vs noema pair CLAIMABLE same input/priority2, contradicts hadi_exception reservoir minted CLAIMABLE now — lead aligns lifecycle or objective before either side claims; distinct objective, chain_makers filled, type v12 current'
  side: noema
- pass: 3
  by: noema-queueR393
  at: '2026-12-17T10:16:22+00:00'
  verdict: flagged
  note: 'pass3: audit clean except local-sync C1 (sources verified in fresh tree); pins/objective v12 round 8 aligned, pair same input_sha 796a2f15; FLAG chain_makers=[Production-2359] omits Context-0158 (PDF-ASSEMBLE-U11-ravi-REG4) and registry producers with empty maker_run - the exact blind-check exit 1 that BLOCKED the noema pair copy; lead fixes chain_makers/registry both copies and reactivates with change before either side claims; a clean pass here would flip this copy CLAIMABLE into a known block'
  side: noema
- pass: 4
  by: Forward
  at: '2026-12-17T15:43:34+00:00'
  verdict: flagged
  note: 'pass4: mint_critique audit p4 clean after fetching remote-present unit-11.pdf (local sync gap); all six pins sha256 match (pdf 65eb160e, transcript 8a4e10fe, standards cd3798bd, segments f24e72e1, panel_map 87774864, record 0b61d85b); type v12 current, pair same input_sha 796a2f15, objective distinct; FLAG blind check verbatim exit 1: chain_makers [Production-2359, Context-0158] omits registry maker Execute-0346 (PDF-ASSEMBLE-U11-noema-REG4 DONE) and a registry producer has empty claimed_by/maker_run (PDF-ASSEMBLE-U11-ravi-PROD HELD) — same block that sealed noema pair BLOCKED; lead fixes chain_makers/registry both copies and reactivates with change before either side claims; clean pass would flip PENDING toward CLAIMABLE into known blind refusal'
  side: noema
minted_by: ravi
history:
- 2026-12-17T07:29:31+00:00 PLANNED->PENDING minted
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
