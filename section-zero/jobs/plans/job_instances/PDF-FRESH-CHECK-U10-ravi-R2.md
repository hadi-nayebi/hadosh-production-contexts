---
type_id: PDF-FRESH-CHECK
title: Independently score one exact PDF sha against the standards
group: pdf
subgroup: pdf-80-path
version: 9
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats:
- reviewer
filter_tags:
- pdf
- review
- fresh
- atomic
ready_when: a unit PDF sha made by a DONE PDF-ASSEMBLE, PDF-RAISE10 or PDF-APPLY instance AND no fresh_status*.json in the unit dir carries that sha256 (the unit dir is the registry) AND the instance's
  chain_makers is filled AND the transcript and standards are pinned at sha AND panel_list is <unit_dir>/segments.json from PDF-SEGMENT pinned by segments_sha (sha256 at mint)
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: a fresh_status*.json for this exact sha256 already exists; the worker is in chain_makers (made or edited this sha or any earlier sha of the unit's current raise chain)
inputs:
- unit PDF @sha (made by PDF-ASSEMBLE, PDF-RAISE10 or PDF-APPLY)
- unit TRANSCRIPT_LOCKED.md @sha (Hadi's lock or the newest TX-AMEND DONE)
- video standards{} @sha (transcript, visual, structure groups)
- panel_list = <unit_dir>/segments.json @<segments_sha> (produced by PDF-SEGMENT; panel ids+pages read from its segments/panels, page = segment index)
output: fresh_check_<sha>.md (full sha256, one PASS/FAIL line with page evidence per standard id of the three groups, one PASS/FAIL line per panel with what is seen, panels without a visual) and fresh_status_<sha>.json
  (sha256_checked, done = weighted PASS share (standard verdicts weigh structure fresh_standard_weight, panel verdicts weigh 1), off = FAIL ids), the file pdfscore reads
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
- target_files=[<unit_dir>/fresh_check_<sha>.md, <unit_dir>/fresh_status_<sha>.json, plans/hq/<lead_inbox>/<instance_id>-submit.md]
- may_create_paths=[<unit_dir>/fresh_check_<sha>.md, <unit_dir>/fresh_status_<sha>.json]
- resolve={unit, unit_dir, pdf, sha, transcript, video_json, panel_list=<unit_dir>/segments.json (PDF-SEGMENT), segments_sha=sha256 of segments.json pinned at mint, transcript_sha, video_json_sha, lead_inbox,
  instance_id, chain_makers}
info_flow: review
compartment: unit
deliverables:
- kind: gate
  path: plans/job_instances/PDF-FRESH-CHECK-U10-ravi-R2.md
  check: python3 plans/core/jobs/pdf_fresh_check.py blind plans/job_instances/PDF-FRESH-CHECK-U10-ravi-R2.md --instances-dir plans/job_instances --pdf plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/unit-10.pdf
    --sha 6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d --transcript plans/context/units/unit-10/TRANSCRIPT_LOCKED.md --transcript-sha a22f723d4a9db7be87fd7c90cdf587869c92ae002e237ddbbbc73346f830793a
    --video-json plans/context/STANDARDS.draft.json --video-json-sha 2e94a43691abd42278a06a103fcf1276e626aacb0a5531a04cc98d22bf1617ba
- kind: file
  path: plans/context/units/unit-10/fresh_check_6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d.md
  check: python3 plans/core/jobs/pdf_fresh_check.py report plans/context/units/unit-10/fresh_check_6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d.md --pdf plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/unit-10.pdf
    --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json --panels-sha 080bab1ed5bcf63adc5a45cc045814e484c2365c5bf7d96ee0bf48be912ba972
- kind: file
  path: plans/context/units/unit-10/fresh_status_6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d.json
  check: python3 plans/core/jobs/pdf_fresh_check.py status plans/context/units/unit-10/fresh_status_6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d.json --pdf plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/unit-10.pdf
    --report plans/context/units/unit-10/fresh_check_6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d.md --standards plans/context/STANDARDS.draft.json --panels plans/job_instances/PDF-SEGMENT-U10-ravi-PROD/segments.json
    --panels-sha 080bab1ed5bcf63adc5a45cc045814e484c2365c5bf7d96ee0bf48be912ba972
- kind: hq_note
  path: plans/hq/inbox_ravi/PDF-FRESH-CHECK-U10-ravi-R2-submit.md
  check: python3 plans/core/jobs/pdf_fresh_check.py note plans/hq/inbox_ravi/PDF-FRESH-CHECK-U10-ravi-R2-submit.md --instance PDF-FRESH-CHECK-U10-ravi-R2 --status plans/context/units/unit-10/fresh_status_6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-FRESH-CHECK-U10-ravi-R2
type_version: 9
lifecycle: INVALIDATED
held_on: superseded by PDF-FRESH-CHECK-U10-ravi-R2-R v10 CLAIMABLE reviewer lane; v9 page-contract BLOCKED closed by replacement, never rerun; engine has no BLOCKED->INVALIDATED path [L:engine] proposed
  to Noema
objective: 'PDF-FRESH-CHECK round 2 unit-10 at v9: independently score the DONE PDF-ASSEMBLE output plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/unit-10.pdf (sha256 6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d)
  cold against transcript/visual/structure standards and the locked transcript; blind, non-maker; both sides run this same input; slot-3 rolling refill (Hadi 12:45)'
source:
- plans/job_instances/PDF-ASSEMBLE-U10-ravi-R4/unit-10.pdf @6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d
- plans/context/units/unit-10/TRANSCRIPT_LOCKED.md @a22f723d4a9db7be87fd7c90cdf587869c92ae002e237ddbbbc73346f830793a
- plans/context/STANDARDS.draft.json @2e94a43691abd42278a06a103fcf1276e626aacb0a5531a04cc98d22bf1617ba
scope:
  video: section-zero
  unit: unit-10
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/context/units/unit-10/fresh_check_6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d.md
- plans/context/units/unit-10/fresh_status_6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d.json
- plans/hq/inbox_ravi/PDF-FRESH-CHECK-U10-ravi-R2-submit.md
target_paths: []
may_create_paths:
- plans/context/units/unit-10/fresh_check_6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d.md
- plans/context/units/unit-10/fresh_status_6382ba2493468d23574296d847e7af3077d59c57efeb86e236e322dfe4ee2b4d.json
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Context-1346
claimed_at: '2026-12-16T18:47:06+00:00'
maker_run: ''
held_since: '2026-12-16T19:49:11+00:00'
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
chain_makers:
- Context-1132
- Forward-1148
priority: 6
side: ravi
run_kind: test
video_json: plans/context/STANDARDS.draft.json
history:
- 2026-12-16T18:40:17+00:00 PLANNED->PENDING minted
- 2026-12-16T18:40:28+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-16T18:47:06+00:00 CLAIMABLE->CLAIMED by Context-1346
- '2026-12-16T18:49:13+00:00 CLAIMED->BLOCKED report check page contract: checker expects panel page=segment index (P1-P5 p1..P23-P25 p6) but ASSEMBLE PDF is 8 pages cover+2x2 (P1-P4 p2..P25 p8, cover p1
  panel-less); honest actual pages refuse 26 findings, same edge as PDF-FRESH-CHECK-U8-ravi-R1; owner mint/check + ASSEMBLE page contract'
- 2026-12-16T19:49:11+00:00 BLOCKED->HELD superseded by PDF-FRESH-CHECK-U10-ravi-R2-R v10 CLAIMABLE reviewer lane; v9 page-contract BLOCKED closed by replacement, never rerun; engine has no BLOCKED->INVALIDATED
  path [L:engine] proposed to Noema
- 2026-12-16T20:09:03+00:00 HELD->INVALIDATED superseded by PDF-FRESH-CHECK-U10-ravi-R2-R; BLOCKED/HELD close path built n-2216
kill_at: '2026-12-16T19:26:58+00:00'
paused_minutes: 19.9
held_count: 1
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
2. Render every page; for each panel write `- <panel id> p<page> PASS|FAIL: <what you see, at least 3 distinct words; the truth of the description is reviewer judgment, format-checked only>` under `## Panels` (4 min; sized for pages × panels_per_page panels; a PDF that does not fit means the unit is mis-sized: seal BLOCKED with the page count).
3. Under `## Standards` write `- <id> PASS|FAIL p<n>: <evidence, at least 3 distinct words; reviewer judgment, format-checked only>` for every standard id of the three groups; under `## Panels without a visual` list those panels (each FAIL above) or `none` alone, never both; the report is exactly sha256 first line then ## Standards, ## Panels, ## Panels without a visual — no extra section, no prose outside (3 min).
4. Put `sha256: <full sha>` on the first line of fresh_check_<sha>.md; write fresh_status_<sha>.json with sha256_checked, done = weighted PASS share (standard verdicts weigh structure fresh_standard_weight, panel verdicts weigh 1, 3 decimals — many easy panel PASSes cannot dilute a standard FAIL), off = FAIL ids as `std:<id>` / `panel:<id>`; run the blind, report and status checks until all exit 0 (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- blind check exit 0: chain_makers filled (no duplicate entries) and verified complete against the job instance registry (every PDF-ASSEMBLE/PDF-RAISE10/PDF-APPLY maker for this unit is listed, sealed or unsealed (only dead lifecycles excluded), producer type_id read case-insensitively including a quoted "type_id" key; omitting an unsealed, lowercase-typed or quoted-type_id producer refuses), checker not in it (identity normalised by the shared canonicalisation (NFKC/NFKD, zero-width/format and combining marks stripped, homoglyphs folded to Latin including Cyrillic ghe, dash variants and underscore folded to hyphen, casefolded): RUN-1 and zero-width, fullwidth, combining-mark, en-dash, underscore and Cyrillic-ghe run-1 cannot check their own chain; a second front-matter block in the instance file refuses, so a bound identity cannot hide outside the parsed front matter; claimed_by/maker_run must be strings, list/dict identities refuse), duplicate YAML keys and capitalised, quoted, flow-mapping, hyphenated or indented repeats of bound front-matter keys refuse ("Claimed_by":, chain-makers:, scope {unit, Unit}), registry producer instances that are unreadable, maker-empty or scope.unit-mismatched (including naming variants u7/unit_07 for unit-07) refuse instead of being skipped, source exactly the minted pdf/transcript/video_json paths+shas and each minted sha is the actual sha256 of that file (banana shas refuse)
- report check exit 0: exact shape only (sha256 exactly one line and first naming the full sha, then ## Standards, ## Panels, ## Panels without a visual in that order and case; extra sections and prose outside refuse), every standard id of the groups has one verdict with pages inside the PDF, duplicate standard ids across groups refuse, duplicate fresh_standard_weight entries refuse, each of transcript/visual/structure a group shape (object or entry list of objects; a banana string or integer group refuses in report and status, never silently unjudged; dict-form group values are entry objects, a banana scalar definition such as visual {V7: banana} refuses), panel ids and pages exactly equal PDF-SEGMENT segments.json at the pinned segments_sha parsed with strict duplicate-key refusal, exact segments.json key sets (top transcript_sha/unit/segments, segment id/beats/panels[/consolidations], panel id/beats, consolidation panel/beats/why; extra winner/evil/page/verdict keys and missing unit/transcript_sha refuse) and string panel ids (numeric ids refuse, invented panel_list refuses), every page has a described panel with a verdict, panels without a visual listed (each FAIL) or none alone (none-plus-list refuses), each description/evidence at least 3 distinct words (substance truth is reviewer-only, sampled by the lead)
- status check exit 0: sha256_checked is the full PDF sha, strict JSON (duplicate keys and unknown keys refuse, shape sha256_checked/done/off), done a non-bool number 0..1 equal to the weighted PASS share (fresh_standard_weight per standard verdict, 1 per panel; missing or duplicate weight = STOP), off equal to the FAIL ids, and pdfscore takes this file for this sha when it is the newest PDF
- submit note bound by pdf_fresh_check note: exact shape only — instance, result and done lines once each, exact case, no indent, no extra lines, result an exact sealed token (DONE but nothing was checked, Result: FAILED and indented repeats refuse), done equal to fresh_status done read strictly with non-bool done (done: banana, done: nan/NaN/inf non-finite, duplicate status done keys and status done true refuse)

## 5. Report + git stamp
Subject: `<instance_id> fresh check pdf sha`
Trailers: `Job-Type: PDF-FRESH-CHECK@v9` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Sha mismatch with the newest PDF: the check still stands for its sha; never relabel it to another sha.
