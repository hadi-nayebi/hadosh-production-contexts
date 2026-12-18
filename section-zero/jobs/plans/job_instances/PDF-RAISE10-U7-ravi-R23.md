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
review_method: 'PDF-FRESH-CHECK on the new sha by a different worker who sees neither the previous score, the target, nor RAISE10_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09.md; the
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
  path: plans/job_instances/PDF-LEGIBILITY-U7-ravi-R40.files/submit.md
  check: python3 -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U7-ravi-R40/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U7-ravi-R40.files/submit.md').read();
    panels=c.get('panels') or []; f=sum(1 for p in panels if p.get('verdict')=='fail'); pairs=re.findall(r'^(instance|fail_count|verdict):\s*(\S+)\s*$',n,re.M); m=dict(pairs); ok=(c.get('pdf_sha')=='7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09'
    and len(panels)>0 and f==0 and all(p.get('verdict')=='pass' for p in panels) and len(pairs)==3 and m.get('instance')=='PDF-LEGIBILITY-U7-ravi-R40' and m.get('fail_count')=='0' and m.get('verdict')=='pass');
    sys.exit(0 if ok else 1)"
- kind: gate
  path: plans/job_instances/PDF-RAISE10-U7-ravi-R23.md
  check: python3 plans/core/jobs/pdf_raise10_check.py maker plans/job_instances/PDF-RAISE10-U7-ravi-R23.md --instances-dir plans/job_instances --source-pdf plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
- kind: file
  path: plans/context/units/unit-07/unit-07-raise10-ravi-r23.pdf
  check: python3 plans/core/jobs/pdf_raise10_check.py score --unit-dir plans/context/units/unit-07 --source-pdf plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf --source-sha 7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09
    --source-consolidation plans/context/units/unit-07/consolidation_v7.json --source-consolidation-sha aa1524544ff9f027fb963e207d1f9e1b164c1a590ef551ef0f0378e360b81e53 --new-pdf plans/context/units/unit-07/unit-07-raise10-ravi-r23.pdf
    --new-consolidation plans/context/units/unit-07/consolidation-raise10-ravi-r23.json --build-log plans/context/units/unit-07/RAISE10_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09-ravi-r23.build.log
    --raise-file plans/context/units/unit-07/RAISE10_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09-ravi-r23.md --standards plans/context/STANDARDS.draft.json --build-entry plans/core/pdf/build_unit_pdf.py
- kind: file
  path: plans/context/units/unit-07/RAISE10_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09-ravi-r23.md
  check: python3 plans/core/jobs/pdf_raise10_check.py changes plans/context/units/unit-07/RAISE10_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09-ravi-r23.md --source-sha 7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09
    --unit-dir plans/context/units/unit-07 --standards plans/context/STANDARDS.draft.json --source-pdf plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf --neighbours "$(cat plans/job_instances/PDF-RAISE10-U7-ravi-R23.files/neighbours.txt)"
    --source-consolidation plans/context/units/unit-07/consolidation_v7.json
- kind: hq_note
  path: plans/job_instances/PDF-RAISE10-U7-ravi-R23.files/submit.md
  check: python3 plans/core/jobs/pdf_raise10_check.py note plans/job_instances/PDF-RAISE10-U7-ravi-R23.files/submit.md --instance PDF-RAISE10-U7-ravi-R23 --standards plans/context/STANDARDS.draft.json --source-consolidation
    plans/context/units/unit-07/consolidation_v7.json --new-consolidation plans/context/units/unit-07/consolidation-raise10-ravi-r23.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-RAISE10-U7-ravi-R23
type_version: 10
lifecycle: DONE
held_on: ''
objective: 'Test round R23 PDF-RAISE10 v10 (accept_output false): raise unit-07 V44 chain-assembled PDF plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf (sha256 7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09,
  PatrickHand-only, cover score pending/withheld) honestly by >= min(pdf_raise_min 5, 79 - work) = 5 using consolidation plans/context/units/unit-07/consolidation_v7.json (gate work 66.0 excl reserved fresh_check/approval,
  id+unit bearing, sha256 aa1524544ff9f027fb963e207d1f9e1b164c1a590ef551ef0f0378e360b81e53); aspect: first raise on the story-order unit after U6, headroom to cap 13.0 carried by frames 0.6/15 + clock 0.6/10
  + description 0.9/15 + comic 0.9/15 + collage 0.9/10 partials (noema 0/5 is not the worker''s to claim), not polish. Pre-stamp raise -- unit-07 has no HADI_FEEDBACK (RAISE10 runs before PDF-STAMP80),
  so every change cites a standard [STD:] or a pinned neighbour page [NB:]. Legibility bound to PDF-LEGIBILITY-U7-ravi-R40 (pick only after PDF-LEGIBILITY-U7-ravi-R40 DONE with verdict pass fail_count 0
  on this sha; a verdict fail routes by its checklist fix_type, never into a raise). New input: first chain assembly REG7 7ca23f3786ee never raised; test round, not approval. Same input both sides.'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
  sha: ff33f44e36ff03b0d7204a3fa43c3688b847c8d1
- path: plans/context/units/unit-07/consolidation_v7.json
  sha: 91210ec5ddcdf102a4615156c5aed9e2936284ba
- path: plans/context/STANDARDS.draft.json
  sha: 0223e06ee19c997e3a7c9e4ce6af7f8bb8b403d4
- path: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG6/unit-06.pdf
  sha: f730640bf9beecff6a465389bf131bec62f29b7c
- path: plans/job_instances/PDF-ASSEMBLE-U8-ravi-REG6/unit-08.pdf
  sha: 170853653be2601e551bec3057ba6ef95666a43e
- path: plans/core/pdf/build_unit_pdf.py
  sha: 61e0cb44af8d4b7d480ec2ef3ef8b3b5ac1fb452
scope:
  video: section-zero
  unit: unit-07
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-RAISE10-U7-ravi-R23.md
- plans/context/units/unit-07/unit-07-raise10-ravi-r23.pdf
- plans/context/units/unit-07/consolidation-raise10-ravi-r23.json
- plans/context/units/unit-07/RAISE10_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09-ravi-r23.md
- plans/context/units/unit-07/RAISE10_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09-ravi-r23.build.log
- plans/job_instances/PDF-RAISE10-U7-ravi-R23.files/submit.md
- plans/job_instances/PDF-RAISE10-U7-ravi-R23.files/neighbours.txt
target_paths: []
may_create_paths:
- plans/context/units/unit-07/unit-07-raise10-ravi-r23.pdf
- plans/context/units/unit-07/consolidation-raise10-ravi-r23.json
- plans/context/units/unit-07/RAISE10_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09-ravi-r23.md
- plans/context/units/unit-07/RAISE10_7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09-ravi-r23.build.log
depends_on_instances:
- PDF-ASSEMBLE-U7-ravi-REG7
- PDF-LEGIBILITY-U7-ravi-R40
parent_instance: ''
redo_of: ''
deadline: ''
maker_run: ''
held_minutes: 0
done_at: '2026-12-18T12:58:40+00:00'
own_minutes: 6.6
attempts: 1
run_kind: test
side: ravi
accept_output: false
lead_inbox: inbox_ravi
writer: Ravi
minted_by: ravi
priority: 8
input_space: 'unit unit-07; whole V44 chain-assembled PDF REG7 7ca23f3786ee; aspect: first raise work66.0 headroom13.0 frames/clock/description/comic/collage partials, legibility R40 owed'
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST: 100 shared PDF-chain test jobs, distinct real input per round, exact producer dependencies; Hadi 14:15 minting never stops'
chain_makers:
- Context-0635
same_input_reason: same source PDF both sides, identical objective/source/scope; new REG7 first-assembly input never raised, distinct from R21 U6 REG6
completes_star_pair: true
build_entry: plans/core/pdf/build_unit_pdf.py
legibility_checklist: plans/job_instances/PDF-LEGIBILITY-U7-ravi-R40/checklist.json
legibility_instance: PDF-LEGIBILITY-U7-ravi-R40
neighbours: '"$(cat plans/job_instances/PDF-RAISE10-U7-ravi-R23.files/neighbours.txt)"'
new_consolidation: consolidation-raise10-ravi-r23.json
new_pdf: unit-07-raise10-ravi-r23.pdf
source_consolidation: plans/context/units/unit-07/consolidation_v7.json
source_consolidation_sha: aa1524544ff9f027fb963e207d1f9e1b164c1a590ef551ef0f0378e360b81e53
source_pdf: plans/job_instances/PDF-ASSEMBLE-U7-ravi-REG7/unit-07.pdf
source_sha: 7ca23f3786eef65fe6406de3116828d2e471c936ab1debd731bdbedbbf3fdb09
unit_dir: plans/context/units/unit-07
video_json: plans/context/STANDARDS.draft.json
video_json_sha: 0223e06ee19c997e3a7c9e4ce6af7f8bb8b403d4
unit: unit-07
legibility_note: plans/job_instances/PDF-LEGIBILITY-U7-ravi-R40.files/submit.md
input_sha: c975735f1391bf049b7de9b0816ba7f4eff47fb2
critique:
- pass: 1
  by: sprint0652-mint
  at: '2026-12-18T12:08:15+00:00'
  verdict: clean
  note: 'pass1 sprint0652-mint, 2 critique iterations: iteration1 dry-fill pair check identical objective/source/scope, targets absent side-disjoint pri8, deps ASSEMBLE-U7-ravi-REG7 DONE + LEGIBILITY-U7-ravi-R40,
    stale input_space R39 caught and fixed, clone re-derive refused (legibility_note resolve + side-suffixed RAISE10 deliverables) so R22 deliverables carried with R22->R23/R39->R40 subs into engine mint
    fill; iteration2 minted instance audit p0 clean, HELD exact on LEGIBILITY-U7-ravi-R40 DONE verdict pass fail_count 0, gate deliverable R40.files/submit.md, no stale R22/R39 refs; pass2 owed other side'
  side: ravi
- pass: 2
  by: noema-pipeline-next0555
  at: '2026-12-18T12:26:13+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN stays HELD: PDF-RAISE10-U7-ravi-R23 pri8 v10 ravi-minted; identical input_sha c975735f1391 both copies same objective/source/scope, source pins 6/6 oid exact fresh (STANDARDS.draft
    0223e06e current, neighbours ASSEMBLE U6/U8 REG6), deps ASSEMBLE-U7-ravi-REG7 DONE + LEGIBILITY-U7-ravi-R40 SUBMITTED verdict pass fail_count 0 checklist 12/12 pass pdf_sha 7ca23f37 bound (gate content
    satisfied, DONE lifecycle is the only missing held_on element; noema-R40 legibility already DONE same sha), consolidation_v7 id+unit bearing sha256 aa152454 verified equal deliverable score --source-consolidation-sha
    pin both copies, chain_makers filled Context-0635, target_files incl submit.md + neighbours.txt both copies, targets side-disjoint absent fresh 12/12, pass1 clean, no MISSING, no stale R22/R39 refs,
    skill_sha a3dd52eed574 injected-body verified recomputed equal both copies; lifecycle stays HELD exact on LEGIBILITY-U7-ravi-R40 DONE, flip to CLAIMABLE needs no re-critique once Ravi side-reviews and
    Noema cross-reviews ravi-R40 DONE'
  side: noema
held_count: 1
history:
- 2026-12-18T12:07:43+00:00 PLANNED->HELD minted
- 2026-12-18T12:26:13+00:00 HELD->HELD pass2 clean by noema-pipeline-next0555: identical input pins 6/6 deliverable consolidation sha verified skill injected-body verified, held_on LEGIBILITY-U7-ravi-R40
    DONE only missing element
- 2026-12-18T12:36:18+00:00 HELD->CLAIMABLE inputs ready held_on LEGIBILITY-U7-ravi-R40 DONE pass fail_count 0 cross-reviewed noema-pipeline-next0560 pass2 clean n-2864 no re-critique
- 2026-12-18T12:38:49+00:00 CLAIMABLE->CLAIMED by TestB-0737
- '2026-12-18T12:39:37+00:00 CLAIMED->BLOCKED worker step4: claim instructions file failed safety check, contents not acted on; agent to route/reactivate after review'
- '2026-12-18T12:49:44+00:00 BLOCKED->CLAIMABLE attempt 1: sprint0742-held: worker-side false block (TestB-0737 step4 claim-instructions safety check, no deliverables touched); identical-input noema copy
  R23 ran and SUBMITTED 12:44Z proving instance inputs/instructions sound; route to a different worker, not TestB-0737; inputs unchanged'
- 2026-12-18T12:52:03+00:00 CLAIMABLE->CLAIMED by Production-0750
- 2026-12-18T12:58:40+00:00 CLAIMED->RUNNING
- 2026-12-18T12:58:40+00:00 RUNNING->SUBMITTED output plans/context/units/unit-07/unit-07-raise10-ravi-r23.pdf
- 2026-12-18T13:27:51+00:00 SUBMITTED->IN_REVIEW side-review yes by ravi-sprint0821-agent
- '2026-12-18T13:29:27+00:00 IN_REVIEW->IN_REVIEW review reassigned noema-cross-review -> fallback-lane: review deadline 30m exceeded: submitted 2026-12-18T12:58:40+00:00, age 31m, no cross-review stamp
  (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
- 2026-12-18T13:31:36+00:00 IN_REVIEW->DONE
attempt_history:
- id: PDF-RAISE10-U7-ravi-R23
  by: TestB-0737
  at: '2026-12-18T12:49:44+00:00'
  verdict: killed/reactivated
  cause: 'sprint0742-held: worker-side false block (TestB-0737 step4 claim-instructions safety check, no deliverables touched); identical-input noema copy R23 ran and SUBMITTED 12:44Z proving instance inputs/instructions
    sound; route to a different worker, not TestB-0737; inputs unchanged'
changes:
- 'sprint0742-held: worker-side false block (TestB-0737 step4 claim-instructions safety check, no deliverables touched); identical-input noema copy R23 ran and SUBMITTED 12:44Z proving instance inputs/instructions
  sound; route to a different worker, not TestB-0737; inputs unchanged'
claimed_by: Production-0750
claimed_at: '2026-12-18T12:52:03+00:00'
kill_at: '2026-12-18T13:12:03+00:00'
chain_strikes: 0
skill_path: plans/job_types/_skills/PDF-RAISE10.skill.md
skill_sha: a3dd52eed574208ab8651d6d7681d9ba6b41aa48ba73e68e63dc58ea6a8cd6d9
step_stamps_missing: true
seal_output: plans/context/units/unit-07/unit-07-raise10-ravi-r23.pdf
side_review:
  by: ravi-sprint0821-agent
  verdict: 'yes'
  evidence: 'sprint0821 side-review: run-checks 5/5 exit 0 CHECKS GREEN; score_rise 5.0 recomputed work 66.0->71.0 description 0.9->1.0x15 clock 0.6->0.85x10 collage 0.9->1.0x10 reserved unchanged; 3 change
    lines p2 description STD:T2 p3 clock STD:S2 p4 collage STD:V5 sampled true on cold renders: all 12 captions carry sequential beat windows 433.4-505.9s (0.5s gaps, clock held 0.85 not 1.0) plus movement
    text, PatrickHand sole embedded font, new pdf sha256 7753d78e bound in build log, 4 pages; pair noema-R23 DONE identical input_sha c975735f'
  at: '2026-12-18T13:27:51+00:00'
side_reviews:
- by: ravi-sprint0821-agent
  verdict: 'yes'
  at: '2026-12-18T13:27:51+00:00'
reassigned_from: noema-cross-review
reassigned_to: fallback-lane
reassign_reason: 'review deadline 30m exceeded: submitted 2026-12-18T12:58:40+00:00, age 31m, no cross-review stamp (Hadi 22:08; deadline source review p90 28m, bottleneck audit)'
reassigned_at: '2026-12-18T13:29:27+00:00'
reviewed_at: '2026-12-18T13:31:36+00:00'
reviewed_by_fallback: testb after ?m deadline
review_wait_minutes: 32.9
review:
  by: ravi-TestB-agent
  verdict: 'yes'
  evidence: TestB 0828 checks 5/5
  at: '2026-12-18T13:31:36+00:00'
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
