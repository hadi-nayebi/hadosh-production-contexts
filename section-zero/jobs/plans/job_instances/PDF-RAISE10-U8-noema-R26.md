---
type_id: PDF-RAISE10
title: Review-edit a unit PDF to raise its honest score by about 10
group: pdf
subgroup: pdf-80-path
version: 10
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats:
- builder
filter_tags:
- pdf
- review-edit
- unit
- atomic
ready_when: 'PDF-LEGIBILITY DONE at the source PDF sha AND pdfscore on that sha has label held≤79 with score below the unstamped cap and at least the structure standard pdf_raise_floor AND the instance''s
  chain_makers is filled AND no PDF-STAMP80 DONE on this sha AND that PDF-LEGIBILITY instance''s bound submit note reads verdict: pass with fail_count: 0 (legibility gate deliverable exits 0 on the minted
  legibility_checklist/legibility_note; verdict fail refuses the mint/claim)'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: worker equals the last entry of chain_makers (maker of the last edit); pdfscore score already at the unstamped cap (next is PDF-FRESH-CHECK then PDF-STAMP80, never another raise); score
  below pdf_raise_floor (lead sends the unit back to PDF-SEG-DRAFT, a raise cannot fix it); the minted legibility_note verdict is fail or fail_count above 0 (a legibility fail routes by the checklist fix_type,
  never into a raise)
inputs:
- unit PDF @sha (made by PDF-ASSEMBLE, or the previous PDF-RAISE10 / PDF-APPLY in the chain)
- its consolidation file @sha (same producer)
- pdfscore.py output for that sha
- neighbouring units' newest PDFs @sha (PDF-FINAL100 when approved, else their newest PDF-ASSEMBLE / PDF-RAISE10)
- Hadi's feedback files for the unit @sha when the unit has any (HADI_FEEDBACK_<time>.md, written by PDF-STAMP80; a pre-stamp raise has none, since RAISE10 runs before STAMP80 in the chain, and cites standards
  or neighbour pages instead)
- video standards{} @sha
- PDF-LEGIBILITY checklist + bound submit note for the source sha (verdict pass, fail_count 0; PDF-LEGIBILITY)
output: a new PDF version and a new consolidation version (source files untouched) whose work score rose by at least pdf_raise_min, with RAISE10_<source_sha>.md listing at most pdf_raise_max_changes change
  lines, each naming the consolidation item it changes and a citation that resolves to a real standard id, Hadi feedback file or neighbour page
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: 'PDF-FRESH-CHECK on the new sha by a different worker who sees neither the previous score, the target, nor RAISE10_2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af.md; the
  lead compares fresh scores afterwards (the honest rise). Rendered-diff magnitude/coverage and the unstamped cap are proved by pdf_raise10_check score; panels without a visual are judged by that fresh
  check (reviewer-only). Change-line text meaning and build-log command arguments are reviewer-only residuals: the log is self-reported (exact command/new_pdf_sha shape and sha binding proved, arguments
  not proved), and gibberish change text is judged by the fresh check/reviewer. Reader pinning: the reviewer runs pdf_raise10_check.py readers on the reader scripts this chain feeds (pdf_fresh_check.py,
  pdf_checks.py, stamp_check.py, composite_check.py); known globbing readers pdfscore.py and pdf_fresh_check.py are bound to plan job H-PDF-READER-PIN and are not this instance''s defect.'
film_or_system: film
skills_to_load: []
standards_groups:
- transcript
- visual
- structure
instance_fill:
- scope.unit
- source=[<source_pdf> @<source_sha>, <source_consolidation> @<source_consolidation_sha>, <unit_dir>/HADI_FEEDBACK_*.md @sha (every non-empty file when the unit has any; none before its first PDF-STAMP80),
  prev/next neighbour PDFs @sha pinned as neighbours=<prev_dir>=<prev_pdf>@<prev_sha>,<next_dir>=<next_pdf>@<next_sha>, <video_json> @sha, <legibility_checklist> @sha, <legibility_note> @sha (PDF-LEGIBILITY
  of the source sha)]
- chain_makers=[maker_run of every producing instance (PDF-ASSEMBLE/PDF-RAISE10/PDF-APPLY) in plans/job_instances for this unit's raise chain, in produced-version order; last = the one live producer whose
  target_files name the exact source_pdf path (suffix paths never match, done_at never orders producers); every earlier entry produced an earlier-version PDF in the same unit dir; unreadable registry instances
  refuse, never skipped]
- target_files=[plans/job_instances/<instance_id>.md, <unit_dir>/<new_pdf>, <unit_dir>/<new_consolidation>, <unit_dir>/RAISE10_<source_sha>.md, <unit_dir>/RAISE10_<source_sha>.build.log, plans/hq/<lead_inbox>/<instance_id>-submit.md]
- may_create_paths=[<unit_dir>/<new_pdf>, <unit_dir>/<new_consolidation>, <unit_dir>/RAISE10_<source_sha>.md, <unit_dir>/RAISE10_<source_sha>.build.log]
- depends_on_instances=[PDF-LEGIBILITY of the source sha]
- resolve={unit, unit_dir, source_pdf, source_sha, source_consolidation, source_consolidation_sha, new_pdf, new_consolidation, neighbours, video_json, lead_inbox, instance_id, chain_makers, build_entry
  = the build entry the source PDF's producing instance recorded in its seal, checked against the structure pdf_build_entries allowlist and recorded as the command actually run in the build log, legibility_instance
  = the DONE PDF-LEGIBILITY instance for this exact PDF sha, legibility_checklist = that instance's checklist_file, legibility_note = plans/hq/<that instance's lead_inbox>/<legibility_instance>-submit.md
  (its submit note, fail_count/verdict machine-bound to the checklist, PDF-LEGIBILITY v7 r7-2)}
info_flow: transcript->PDF
compartment: unit
ab_role: none
ab_existing: replace
deliverables:
- kind: gate
  input: true
  path: plans/job_instances/PDF-LEGIBILITY-U8-ravi-R44.files/submit.md
  check: python3 -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U8-ravi-R44/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U8-ravi-R44.files/submit.md').read();
    panels=c.get('panels') or []; f=sum(1 for p in panels if p.get('verdict')=='fail'); pairs=re.findall(r'^(instance|fail_count|verdict):\s*(\S+)\s*$',n,re.M); m=dict(pairs); ok=(c.get('pdf_sha')=='2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af'
    and len(panels)>0 and f==0 and all(p.get('verdict')=='pass' for p in panels) and len(pairs)==3 and m.get('instance')=='PDF-LEGIBILITY-U8-ravi-R44' and m.get('fail_count')=='0' and m.get('verdict')=='pass');
    sys.exit(0 if ok else 1)"
- kind: gate
  path: plans/job_instances/PDF-RAISE10-U8-noema-R26.md
  check: python3 plans/core/jobs/pdf_raise10_check.py maker plans/job_instances/PDF-RAISE10-U8-noema-R26.md --instances-dir plans/job_instances --source-pdf plans/context/units/unit-08/unit-08-raise10-ravi-r19.pdf
- kind: file
  path: plans/context/units/unit-08/unit-08-raise10-noema-r26.pdf
  check: python3 plans/core/jobs/pdf_raise10_check.py score --unit-dir plans/context/units/unit-08 --source-pdf plans/context/units/unit-08/unit-08-raise10-ravi-r19.pdf --source-sha 2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af
    --source-consolidation plans/context/units/unit-08/consolidation-raise10-ravi-r19.json --source-consolidation-sha b0817bf40c9c79060b79e0cc80a6d171c4240669adaa92e71771cfedb90b3544 --new-pdf plans/context/units/unit-08/unit-08-raise10-noema-r26.pdf
    --new-consolidation plans/context/units/unit-08/consolidation-raise10-noema-r26.json --build-log plans/context/units/unit-08/RAISE10_2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af-noema-r26.build.log
    --raise-file plans/context/units/unit-08/RAISE10_2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af-noema-r26.md --standards plans/context/STANDARDS.draft.json --build-entry plans/core/pdf/build_unit_pdf.py
- kind: file
  path: plans/context/units/unit-08/RAISE10_2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af-noema-r26.md
  check: python3 plans/core/jobs/pdf_raise10_check.py changes plans/context/units/unit-08/RAISE10_2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af-noema-r26.md --source-sha 2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af
    --unit-dir plans/context/units/unit-08 --standards plans/context/STANDARDS.draft.json --source-pdf plans/context/units/unit-08/unit-08-raise10-ravi-r19.pdf --neighbours "$(cat plans/job_instances/PDF-RAISE10-U8-noema-R26.files/neighbours.txt)"
    --source-consolidation plans/context/units/unit-08/consolidation-raise10-ravi-r19.json
- kind: hq_note
  path: plans/job_instances/PDF-RAISE10-U8-noema-R26.files/submit.md
  check: python3 plans/core/jobs/pdf_raise10_check.py note plans/job_instances/PDF-RAISE10-U8-noema-R26.files/submit.md --instance PDF-RAISE10-U8-noema-R26 --standards plans/context/STANDARDS.draft.json
    --source-consolidation plans/context/units/unit-08/consolidation-raise10-ravi-r19.json --new-consolidation plans/context/units/unit-08/consolidation-raise10-noema-r26.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-RAISE10-U8-noema-R26
type_version: 10
lifecycle: DONE
held_on: ''
objective: 'Test round R26 PDF-RAISE10 v10 (accept_output false): second raise on unit-08 raised PDF plans/context/units/unit-08/unit-08-raise10-ravi-r19.pdf (sha256 2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af,
  PatrickHand-only, produced by DONE PDF-RAISE10-U8-ravi-R19) honestly by >= min(pdf_raise_min 5, 79 - work) = 5 using consolidation plans/context/units/unit-08/consolidation-raise10-ravi-r19.json (gate
  work 73.6 excl reserved fresh_check/approval/noema, sha256 b0817bf40c9c79060b79e0cc80a6d171c4240669adaa92e71771cfedb90b3544); aspect: frames 0.85/15 + clock 0.75/10 + comic 0.93/15 + description 0.96/15
  partials carry headroom 5.4 to cap 79 (noema 0/5 is not the worker''s to claim), distinct from R25 second-raise unit-07 r23 and R24 second-raise unit-10 r13. Pre-stamp raise -- unit-08 has no HADI_FEEDBACK
  (RAISE10 runs before PDF-STAMP80), so every change cites a standard [STD:] or a pinned neighbour page [NB:]. Legibility bound to PDF-LEGIBILITY-U8-ravi-R44 DONE verdict pass fail_count 0 on this sha (13/13
  panels); a verdict fail would route by its checklist fix_type, never into a raise. New input: raised sha 2c3994ccbec1 never raised; test round, not approval. Same input both sides.'
source:
- path: plans/context/units/unit-08/unit-08-raise10-ravi-r19.pdf
  sha: 3f8c6c129752b7e6cc60336b35262c5c3a5ffabd
- path: plans/context/units/unit-08/consolidation-raise10-ravi-r19.json
  sha: 26d354f386ec7d2b9f988af20abd4ea4d17430c3
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
- path: plans/context/units/unit-07/unit-07-raise10-ravi-r25.pdf
  sha: 5ea493c162c0c290cd2fe6238921f5ff71c28014
- path: plans/context/units/unit-09/unit-09-raise10-ravi-r20.pdf
  sha: 1947d6ceb4325e26ecc168efa2d8db00bc771d50
- path: plans/job_instances/PDF-LEGIBILITY-U8-ravi-R44/checklist.json
  sha: f0e9b352c8bae5eeb440f417fbda1160cf329b70
- path: plans/job_instances/PDF-LEGIBILITY-U8-ravi-R44.files/submit.md
  sha: 749080f6c204e38410640a683478fa968a3b31e1
- path: plans/core/pdf/build_unit_pdf.py
  sha: 61e0cb44af8d4b7d480ec2ef3ef8b3b5ac1fb452
scope:
  video: section-zero
  unit: unit-08
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-RAISE10-U8-noema-R26.md
- plans/context/units/unit-08/unit-08-raise10-noema-r26.pdf
- plans/context/units/unit-08/consolidation-raise10-noema-r26.json
- plans/context/units/unit-08/RAISE10_2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af-noema-r26.md
- plans/context/units/unit-08/RAISE10_2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af-noema-r26.build.log
- plans/job_instances/PDF-RAISE10-U8-noema-R26.files/submit.md
- plans/job_instances/PDF-RAISE10-U8-noema-R26.files/neighbours.txt
target_paths: []
may_create_paths:
- plans/context/units/unit-08/unit-08-raise10-noema-r26.pdf
- plans/context/units/unit-08/consolidation-raise10-noema-r26.json
- plans/context/units/unit-08/RAISE10_2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af-noema-r26.md
- plans/context/units/unit-08/RAISE10_2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af-noema-r26.build.log
depends_on_instances:
- PDF-RAISE10-U8-ravi-R19
- PDF-LEGIBILITY-U8-ravi-R44
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: noema-pipeline-next0835
claimed_at: '2026-12-18T17:10:56+00:00'
maker_run: noema-pipeline-next0835
held_minutes: 0
done_at: '2026-12-18T17:10:56+00:00'
own_minutes: ''
attempts: 1
side: noema
run_kind: test
accept_output: false
priority: 7
lead_inbox: inbox_noema
writer: Ravi
minted_by: ravi
chain_makers:
- Production-1659
- Context-0524
build_entry: plans/core/pdf/build_unit_pdf.py
legibility_instance: PDF-LEGIBILITY-U8-ravi-R44
legibility_checklist: plans/job_instances/PDF-LEGIBILITY-U8-ravi-R44/checklist.json
legibility_note: plans/job_instances/PDF-LEGIBILITY-U8-ravi-R44.files/submit.md
neighbours: '"$(cat plans/job_instances/PDF-RAISE10-U8-noema-R26.files/neighbours.txt)"'
new_pdf: unit-08-raise10-noema-r26.pdf
new_consolidation: consolidation-raise10-noema-r26.json
source_pdf: plans/context/units/unit-08/unit-08-raise10-ravi-r19.pdf
source_sha: 2c3994ccbec1891c4c42d0f026c461784cbc06c1899721bd2fb15f12713da4af
source_consolidation: plans/context/units/unit-08/consolidation-raise10-ravi-r19.json
source_consolidation_sha: b0817bf40c9c79060b79e0cc80a6d171c4240669adaa92e71771cfedb90b3544
unit_dir: plans/context/units/unit-08
unit: unit-08
video_json: plans/context/STANDARDS.draft.json
video_json_sha: 02ed877b55a3918d22303713c825040800d81cb2
input_space: 'unit unit-08; whole raised PDF r19 2c3994ccbec1; aspect: second raise work73.6 headroom5.4 frames/clock/comic/description partials, legibility R44 pass'
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST: 100 shared PDF-chain test jobs, distinct real input per round, exact producer dependencies; Hadi 14:15 minting never stops'
same_input_reason: same source PDF both sides, identical objective/source/scope; new raised-r19 input never raised, distinct from R25 U7 r23
completes_star_pair: true
skill_path: plans/job_types/_skills/PDF-RAISE10.skill.md
step_stamps_missing: true
input_sha: d740609e24a58bbe8fe9c3c5890543dd79c27674
skill_sha: a3dd52eed574208ab8651d6d7681d9ba6b41aa48ba73e68e63dc58ea6a8cd6d9
critique:
- pass: 1
  by: ravi-mint1128
  at: '2026-12-18T16:35:55+00:00'
  verdict: clean
  note: 'pass1 mint1128, 2 critique iterations: iteration1 clone-fill from R25 second-raise template, U6/U9 at cap79 and U7 R25 open so next story-order raise is U8 second raise work73.6 headroom5.4 frames/clock/comic/description
    partials, source pins 8/8 rehashed exact, targets absent pri7, legibility gate deliverable exit0 on PDF-LEGIBILITY-U8-ravi-R44 DONE pass fail_count0 checklist13/13 pdf_sha 2c3994cc, deps RAISE10-U8-ravi-R19
    DONE + LEGIBILITY R44 DONE, chain_makers Production-1659+Context-0524, neighbours unit-07 r25 + unit-09 r20 pinned sha256 in neighbours.txt identical both copies; iteration2 mint refused type-rederived
    RAISE10_<sha> names vs side-suffixed targets, restored template deliverables with subs and reminted PENDING both copies, audit p0 clean both, C66 pair contract objective/scope/type_version/priority/input_sha/skill_sha/source
    identical, skill_sha a3dd52ee injected-body, output targets side-disjoint absent, no stale U7/R25 refs outside distinct-from objective text and pinned neighbour; pass2 owed noema (non-minting side)'
  side: ravi
- pass: 2
  by: noema-pipeline-next0805
  at: '2026-12-18T16:40:41+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN: RAISE10 U8 R26 pair pri7 v10 second raise unit-08 identical input_sha d740609e24a5 same objective/source/scope/type_version/priority (C66), source pins 8/8 oid exact
    fresh STANDARDS.draft current, deps RAISE10-U8-ravi-R19 DONE + LEGIBILITY-U8-ravi-R44 DONE checklist pdf_sha 2c3994cc 13/13 pass fail_count 0 note bound, source consolidation sha256 b0817bf4 recomputed
    exact vs deliverable-check pin, chain_makers Production-1659+Context-0524, target_files incl instance + submit.md + neighbours.txt + every output deliverable, output targets side-disjoint absent fresh
    neighbours.txt mint-written identical both copies unit-07 r25 + unit-09 r20 pinned, held_on empty, pass1 clean, no MISSING, skill_sha a3dd52eed574 injected-body verified recomputed equal both copies;
    PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-18T16:35:05+00:00 PLANNED->PENDING minted
- 2026-12-18T16:40:41+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next0805
- 2026-12-18T16:41:36+00:00 CLAIMABLE->CLAIMED by Learning-1127
- 2026-12-18T17:07:08+00:00 CLAIMED->KILLED claim expiry Learning-1127 claimed 2026-12-18T16:41:36+00:00 no seal by kill_at 17:01:36Z output target absent fresh, partial work never merged
- 2026-12-18T17:07:08+00:00 KILLED->CLAIMABLE inputs ready reactivate noema-pipeline-next0830 attempts 0->1 claim fields cleared cause claim-expiry, change main-pipeline execution next push within kill
  window (prepared seal pipeline-next0810 rise 5.15 renders read cold sole PatrickHand-Regular cover withheld), pair ravi-R26 DONE identical input_sha not duplicated, skill injected-body verified, sources
  8/8 oid exact fresh, fresh head 1a75320b scan 362 recent-round (1116 instances) movable Ravi seal 0 ravi no side_review 1 RAISE10 U7-ravi-R25 PENDING 2 WAKEUP R13 pair CLAIMABLE 0 CLAIMED noema 2
- 2026-12-18T17:10:56+00:00 CLAIMABLE->CLAIMED by noema-pipeline-next0835 fresh head 9a43051e scan 362 recent-round (1116 instances) movable Ravi seal 0, ravi seal RAISE10 U7-ravi-R25 SUBMITTED without
  side_review cross-review refused, PENDING 2 WAKEUP R13 pair pass2-flagged n-2919 not passed, R25-noema CLAIMED Learning-1147 kill 17:18Z not duplicated, CLAIMABLE this pri7 reactivated n-2919, pair ravi-R26
  DONE identical input not duplicated, skill injected-body verified, sources 8/8 oid exact fresh
- 2026-12-18T17:10:56+00:00 CLAIMED->RUNNING second raise unit-08 description page-2 movement-order footers, clock page-3 one-clock footers, frames page-4 source footers, comic page-5 style footers, cover
  withheld p1; rise 5.15
- 2026-12-18T17:10:56+00:00 RUNNING->SUBMITTED output plans/context/units/unit-08/unit-08-raise10-noema-r26.pdf pdf_sha b9c80d5d63ef291d71162510145469e546259074c88c8ccda9e723631c34b0ce score_rise 5.15 checks
  gate/maker/score/changes/note PASS locally renders read cold sole PatrickHand-Regular
- '2026-12-18T17:17:15+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-pipeline-next0845 non-maker, seal sampled 5 claims 0 wrong renders cold: pair ravi-R26 DONE identical input_sha d740609e24a5 not
  self-reviewed; submit score_rise 5.15 recomputed work 73.6->78.75 description 0.96->0.99 p2 movement-order footers clock 0.75->0.95 p3 one-clock footers frames 0.85->0.98 p4 source footers comic 0.93->0.98
  p5 style footers reserved unchanged; raise file 4 change lines; pdf sha256 b9c80d5d bound build log new_pdf_sha and git blob byteSize sole PatrickHand-Regular; renders viewed cold 5 pages cover score
  withheld footers legible below plates; skill_sha a3dd52eed574 injected-body verified recomputed equal both copies'
- 2026-12-18T17:22:49+00:00 IN_REVIEW->DONE
held_since: ''
claimed_head: ''
kill_at: ''
seal_output: plans/context/units/unit-08/unit-08-raise10-noema-r26.pdf
side_review:
  by: noema-pipeline-next0845
  verdict: 'yes'
  evidence: pair ravi-R26 DONE identical input_sha d740609e24a5 not self-reviewed; submit score_rise 5.15 recomputed work 73.6->78.75 description 0.96->0.99 p2 movement-order footers clock 0.75->0.95 p3
    one-clock footers frames 0.85->0.98 p4 source footers comic 0.93->0.98 p5 style footers reserved unchanged; raise file 4 change lines; pdf sha256 b9c80d5d bound build log new_pdf_sha and git blob byteSize
    sole PatrickHand-Regular; renders viewed cold 5 pages cover score withheld footers legible below plates; skill_sha a3dd52eed574 injected-body verified recomputed equal both copies
  at: '2026-12-18T17:17:15+00:00'
side_reviews:
- by: noema-pipeline-next0845
  verdict: 'yes'
  at: '2026-12-18T17:17:15+00:00'
reviewed_at: '2026-12-18T17:22:49+00:00'
review_wait_minutes: 11.9
review:
  by: ravi-TestB-agent
  verdict: 'yes'
  evidence: checks 5/5
  at: '2026-12-18T17:22:49+00:00'
---

# PDF-RAISE10 — Review-edit a unit PDF to raise its honest score by about 10

## 1. Start
Take one unit PDF up one honest step. Check the whole context first (standards, Hadi's notes, both neighbours), choose the few changes worth the most points, make them in a new PDF version and a new consolidation version, never edit the source files and never rebuild an unchanged sha. A raise supersedes: the new version is the current one, never a parallel copy or an A/B variant (the PDF does not fork). Every reader of this chain takes the current PDF and consolidation by the path@sha its instance source pins (minted from UNIT_PDF_STATUS / this instance's target_files), never by listing the unit dir for the newest file (AB_MODEL F6).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. pdfscore.py <unit> for the source sha (what costs points)
2. Hadi's feedback files for this unit at the source sha, newest first (none before the unit's first PDF-STAMP80: then the standards, pdfscore and neighbours are the whole context)
3. previous and next unit PDFs at their pinned shas (carry-in/carry-out, motifs, recall wording)
4. video standards{} transcript + visual + structure (pdf_raise_min, pdf_raise_max_changes, pdf_raise_floor, pdf_build_entries allowlist; missing = STOP)
5. the minted legibility_checklist + legibility_note for the source sha (verdict must read pass, fail_count 0, before any change is picked)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. List the lowest-scoring consolidation items and panels with the reasons pdfscore and Hadi's notes give; pick at most pdf_raise_max_changes changes that raise the most and write RAISE10_<source_sha>.md: first line `source_sha: <source_sha>`, then one dash line per change (every claim line counts, prose/blockquote/table included; headings carry no claim tokens; exactly one exact source_sha line, indented duplicates refuse) naming exactly one `item:<id>`, exactly one `page:<n>` inside the source PDF, exactly one `group:<transcript|visual|structure>` (capitalised Item:/Page:/Group: repeats refuse) the change touches, 3+ real words and its citation [STD:<id> of that group] / [HADI:<time> non-empty feedback, time token with no path separators] / [NB:<pinned neighbour dir>:p<n>] (3 min).
3. Apply the changes in new version files (named in target_files; this sha becomes the current pointer for readers through the instance record, never through a newest-file glob), raise only the done values of the items you changed (never fresh_check, approval or hadi_score), rebuild the PDF once with the pinned build_entry (in the pdf_build_entries allowlist) and record RAISE10_<source_sha>.build.log with exactly one unindented `command: <build_entry> ...` line (indented duplicate command lines refuse) for the command actually run and `new_pdf_sha: <sha256 of new PDF>`, then run the maker, score and changes checks until all exit 0 (5 min).
4. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths` plus `may_create_paths`.
- legibility gate exit 0: the minted legibility_checklist pdf_sha equals source_sha, every panel verdict is pass (fail_count recomputed 0), and the minted legibility_note carries exactly one instance/fail_count/verdict line each naming legibility_instance with fail_count: 0 and verdict: pass; a verdict fail / fail_count above 0 note, a lying pass note over a failing checklist, duplicate bound lines, or a checklist bound to another sha all refuse (consumer half of PDF-LEGIBILITY r7-2)
- maker check exit 0: chain_makers binds to live-lifecycle (DONE/SUBMITTED/SEALED/IN REVIEW) producing instances (PDF-ASSEMBLE/PDF-RAISE10/PDF-APPLY) by exact path and produced-version order, never done_at sorting: last = the one producer targeting the exact source_pdf path (suffix-path, multiple-producer ambiguity, done_at zzz/tie, KILLED, fabricated/case-variant/duplicate-entry chains refuse), every earlier entry produced an earlier-version PDF in the same unit dir (non-producer/OPS-only prior entries and out-of-order chains refuse), unreadable registry instances refuse instead of being skipped, capitalised repeats of bound front-matter keys refuse, and the worker is not the last chain maker
- score check exit 0: source PDF and source consolidation untouched at their pinned shas, new PDF/consolidation are the target_files versions (not newest glob), duplicate item ids/JSON keys and bool/string done/weight refuse, item pages are positive integers (1.9 refuses), duplicate standard keys refuse, no item removed or re-weighted, reserved/hadi_score unchanged, every risen item named and changed, each risen page changed-pixel fraction at least pdf_page_changed_frac_min, no rendered change at/above that fraction on any page no change line names, every page (named or not) above the ink floor, page count exactly the source count (extra appended pages refuse), no unnamed item's done fell, each risen item has its own unshared page proof (or its consolidation page), consolidation unit unchanged and item set fixed (invented items refuse), raise keys read from the structure group only, work score rise at least pdf_raise_min and not past the unstamped cap 79, build log records exactly one unindented allowlisted command actually run bound to new_pdf_sha (indented duplicate command lines refuse)
- changes check exit 0: exactly one exact source_sha line (indented duplicates refuse), every claim line counted (prose/blockquote/table too; heading-carried claims refuse) at most pdf_raise_max_changes, each line exactly one item (known in the source consolidation), exactly one page token and exactly one group (capitalised Item:/Page:/Group: repeats refuse), page-in-source, with a citation from that group, non-empty HADI feedback (time token, no path separators/traversal), or a neighbour pinned once by sha in source (duplicate neighbour pins refuse)
- submit note passes pdf_raise10_check note: exactly one instance/result/score_rise line each, result submitted, score_rise finite, at least pdf_raise_min and bound within 0.5 to the rise computed from source/new consolidations, no lines outside instance/result/score_rise with no heading exemption (FAILED/banana/duplicate keys including indented and heading-carried result lines refuse); target_files includes the instance file
- readers pinned: pdf_raise10_check readers <reader script> refuses any reader line that globs, listdirs or ls -t sorts storyboard/APPROVED PDF or consolidation version files unless marked `# pdf-reader-ok: <reason>` (selftest plants glob, os.listdir, ls -t, Path.glob, empty-reason ok-mark; pinned reader passes)

## 5. Report + git stamp
Subject: `<instance_id> raise unit PDF`
Trailers: `Job-Type: PDF-RAISE10@v10` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Score did not rise on fresh check: REJECTED; the redo starts from the fresh-check findings, not from this edit list.
- A standard pdf_raise_min / pdf_raise_max_changes / pdf_raise_floor missing: STOP, HELD with held_on naming the standard key.
- A standard pdf_build_entries missing or the pinned build_entry outside it: STOP, HELD with held_on naming the standard key / entry.
- A reader found globbing PDF versions: not this raise's failure; it is H-PDF-READER-PIN (HARDENING.md) until that reader takes the pinned path@sha.
- Legibility verdict fail on the source sha: do not claim (HELD, held_on naming the legibility_note); the fail routes by the checklist fix_type to its fix job, and a raise is minted only on the fixed PDF's new sha with its own PDF-LEGIBILITY pass.
