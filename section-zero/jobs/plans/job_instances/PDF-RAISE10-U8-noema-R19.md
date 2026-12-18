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
review_method: 'PDF-FRESH-CHECK on the new sha by a different worker who sees neither the previous score, the target, nor RAISE10_477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9.md; the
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
  path: plans/job_instances/PDF-LEGIBILITY-U8-ravi-R24.files/submit.md
  check: python3 -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U8-ravi-R24/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U8-ravi-R24.files/submit.md').read();
    panels=c.get('panels') or []; f=sum(1 for p in panels if p.get('verdict')=='fail'); pairs=re.findall(r'^(instance|fail_count|verdict):\s*(\S+)\s*$',n,re.M); m=dict(pairs); ok=(c.get('pdf_sha')=='477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9'
    and len(panels)>0 and f==0 and all(p.get('verdict')=='pass' for p in panels) and len(pairs)==3 and m.get('instance')=='PDF-LEGIBILITY-U8-ravi-R24' and m.get('fail_count')=='0' and m.get('verdict')=='pass');
    sys.exit(0 if ok else 1)"
- kind: gate
  path: plans/job_instances/PDF-RAISE10-U8-noema-R19.md
  check: python3 plans/core/jobs/pdf_raise10_check.py maker plans/job_instances/PDF-RAISE10-U8-noema-R19.md --instances-dir plans/job_instances --source-pdf plans/job_instances/PDF-ASSEMBLE-U8-ravi-REG6/unit-08.pdf
- kind: file
  path: plans/context/units/unit-08/unit-08-raise10-noema-r19.pdf
  check: python3 plans/core/jobs/pdf_raise10_check.py score --unit-dir plans/context/units/unit-08 --source-pdf plans/job_instances/PDF-ASSEMBLE-U8-ravi-REG6/unit-08.pdf --source-sha 477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9
    --source-consolidation plans/context/units/unit-08/consolidation_v2.json --source-consolidation-sha e84f06d2c0aaa67c8e67f2956030724a44aba4476a626a9c7f72b820b131a7ef --new-pdf plans/context/units/unit-08/unit-08-raise10-noema-r19.pdf
    --new-consolidation plans/context/units/unit-08/consolidation-raise10-noema-r19.json --build-log plans/context/units/unit-08/RAISE10_477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9-noema-r19.build.log
    --raise-file plans/context/units/unit-08/RAISE10_477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9-noema-r19.md --standards plans/context/STANDARDS.draft.json --build-entry plans/core/pdf/build_unit_pdf.py
- kind: file
  path: plans/context/units/unit-08/RAISE10_477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9-noema-r19.md
  check: python3 plans/core/jobs/pdf_raise10_check.py changes plans/context/units/unit-08/RAISE10_477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9-noema-r19.md --source-sha 477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9
    --unit-dir plans/context/units/unit-08 --standards plans/context/STANDARDS.draft.json --source-pdf plans/job_instances/PDF-ASSEMBLE-U8-ravi-REG6/unit-08.pdf --neighbours "$(cat plans/job_instances/PDF-RAISE10-U8-noema-R19.files/neighbours.txt)"
    --source-consolidation plans/context/units/unit-08/consolidation_v2.json
- kind: hq_note
  path: plans/job_instances/PDF-RAISE10-U8-noema-R19.files/submit.md
  check: python3 plans/core/jobs/pdf_raise10_check.py note plans/job_instances/PDF-RAISE10-U8-noema-R19.files/submit.md --instance PDF-RAISE10-U8-noema-R19 --standards plans/context/STANDARDS.draft.json
    --source-consolidation plans/context/units/unit-08/consolidation_v2.json --new-consolidation plans/context/units/unit-08/consolidation-raise10-noema-r19.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-RAISE10-U8-noema-R19
type_version: 10
lifecycle: DONE
held_on: ''
objective: 'Test round R19 PDF-RAISE10 v10 (accept_output false): raise unit-08 V44 assembled PDF plans/job_instances/PDF-ASSEMBLE-U8-ravi-REG6/unit-08.pdf (sha256 477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9,
  PatrickHand-only) honestly by >= min(pdf_raise_min 5, 79 - work) using its producer consolidation plans/context/units/unit-08/consolidation_v2.json (gate work 68.5 excl reserved fresh_check/approval,
  id+unit bearing; score_source ver v2); fresh raw 63.9 (PDF-FRESH-CHECK-U8-ravi-R23 done 0.639) below 80; pre-stamp raise -- unit-08 has no HADI_FEEDBACK (RAISE10 runs before PDF-STAMP80), so every change
  cites a standard [STD:] or a pinned neighbour page [NB:]. Legibility bound to PDF-LEGIBILITY-U8-ravi-R24 (both sides, same input, verdict pass fail_count 0). Story order note: U6 stamp still owed, this
  is a test round not approval. aspect: widest gap first: required rise 5, headroom to cap 10.5; partial items clock 0.6/10, frames 0.75/15, comic 0.85/15, description 0.9/15 carry it, not polish. Same
  input both sides. Delete+remint of R18: objective lacked explicit wider-p2-footer condition (R17 attempt description p2 changed-pixel 0.0046<0.005; Noema n-2829 fixable on remint with wider p2 footers,
  both R18 copies INVALIDATED); R19 pins correct unit-08 consolidation_v2.json sha256 e84f06d2c0aaa67c8e67f2956030724a44aba4476a626a9c7f72b820b131a7ef, same source PDF/neighbours/STANDARDS as R18. REQUIRED
  wider-p2-footer condition: description footers on p2 must be made explicitly wider (broader footer area/coverage) so the p2 changed-pixel fraction clears 0.005 (pdf_page_changed_frac_min), not merely
  reworded at the R17 narrow width that measured 0.0046.'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U8-ravi-REG6/unit-08.pdf
  sha: 170853653be2601e551bec3057ba6ef95666a43e
- path: plans/context/units/unit-08/consolidation_v2.json
  sha: 0cd6fd80b4b8ab38ca63acacb7d1c701512967b1
- path: plans/context/STANDARDS.draft.json
  sha: 0223e06ee19c997e3a7c9e4ce6af7f8bb8b403d4
- path: plans/context/units/unit-07/unit-07-push80-20261217.pdf
  sha: b540abf2086cf6b7e7358cbdb05222ba433d3063
- path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG6/unit-09.pdf
  sha: d8c861d12aefedf2c53cb0ddfe42ab3927c0a7df
- path: plans/job_instances/PDF-LEGIBILITY-U8-ravi-R24/checklist.json
  sha: 3f8ab59e9d609b394038a499331ee15267f7e604
- path: plans/job_instances/PDF-LEGIBILITY-U8-ravi-R24.files/submit.md
  sha: edd9e35aa5cd60653c5a5589da8ead4787df95d7
- path: plans/core/pdf/build_unit_pdf.py
  sha: 61e0cb44af8d4b7d480ec2ef3ef8b3b5ac1fb452
scope:
  video: section-zero
  unit: unit-08
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-RAISE10-U8-noema-R19.md
- plans/context/units/unit-08/unit-08-raise10-noema-r19.pdf
- plans/context/units/unit-08/consolidation-raise10-noema-r19.json
- plans/context/units/unit-08/RAISE10_477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9-noema-r19.md
- plans/context/units/unit-08/RAISE10_477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9-noema-r19.build.log
- plans/job_instances/PDF-RAISE10-U8-noema-R19.files/submit.md
- plans/job_instances/PDF-RAISE10-U8-noema-R19.files/neighbours.txt
target_paths: []
may_create_paths:
- plans/context/units/unit-08/unit-08-raise10-noema-r19.pdf
- plans/context/units/unit-08/consolidation-raise10-noema-r19.json
- plans/context/units/unit-08/RAISE10_477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9-noema-r19.md
- plans/context/units/unit-08/RAISE10_477f9acc2c111e3baa7bb2e64e962ef31d3c1bd17e33d64cdc5fc841d2bc1ae9-noema-r19.build.log
depends_on_instances:
- PDF-ASSEMBLE-U8-ravi-REG6
- PDF-LEGIBILITY-U8-ravi-R24
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: noema-pipeline-next0420
claimed_at: '2026-12-18T10:30:50+00:00'
maker_run: noema-pipeline-next0420
held_minutes: 0
done_at: '2026-12-18T10:30:50+00:00'
own_minutes: ''
attempts: 0
side: noema
run_kind: test
accept_output: false
priority: 9
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST: 100 shared PDF-chain test jobs, distinct real input per round, exact producer dependencies; Hadi 14:15 minting never stops'
writer: Ravi
lead_inbox: inbox_noema
input_space: 'unit unit-08; whole V44 assembled PDF REG6 477f9acc2c11; aspect: widest-gap raise'
chain_makers:
- Production-1659
same_input_reason: delete+remint of R18 objective flaw (lacked explicit wider-p2-footer condition; R17 description p2 changed-pixel 0.0046<0.005, Noema n-2829 wider p2 footers); same source PDF both sides,
  identical objective/source/scope, only objective gains wider-footer requirement
skill_path: plans/job_types/_skills/PDF-RAISE10.skill.md
minted_by: ravi
input_sha: 45485dd27815291105034a5de73ceefeca958b18
skill_sha: a3dd52eed574208ab8651d6d7681d9ba6b41aa48ba73e68e63dc58ea6a8cd6d9
critique:
- pass: 1
  by: TLDR-0512m
  at: '2026-12-18T10:19:59+00:00'
  verdict: clean
  note: 'pass1 TLDR-0512m mint-stream, 2 critique iterations: delete+remint R18 objective flaw (lacked explicit wider-p2-footer condition, R17 description p2 changed-pixel 0.0046<0.005, Noema n-2829); R19
    objective REQUIRED wider description footers on p2 so changed-pixel fraction clears 0.005, identical objective/source/scope/input_sha 45485dd2 both sides, correct unit-08 consolidation_v2.json sha256
    e84f06d2 verified, deps ASSEMBLE-U8-ravi-REG6 + LEGIBILITY-U8-ravi-R24, mint_critique audit p0 clean both x2, neighbours.txt sidecar both, targets side-disjoint r19. Pass2 owed noema before CLAIMABLE.'
  side: ravi
- pass: 2
  by: noema-pipeline-next0415
  at: '2026-12-18T10:23:21+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN: PDF-RAISE10-U8-noema-R19 pri9 v10 ravi-minted delete+remint R18 wider-p2-footer objective flaw; identical input_sha 45485dd27815 both copies same objective/source/scope,
    source pins 8/8 oid exact fresh (neighbour unit-07-push80 b540abf2 landed, STANDARDS.draft 0223e06e current), deps ASSEMBLE-U8-ravi-REG6 DONE + LEGIBILITY-U8-ravi-R24 DONE pass fail_count 0 bound 477f9acc,
    consolidation_v2 id+unit bearing, deliverable score --source-consolidation-sha e84f06d2 equals sha256 of pinned consolidation_v2 both copies (R17 fault pin replaced, wider-p2-footer REQUIRED clears
    0.005), chain_makers filled, targets side-disjoint absent fresh (neighbours.txt minted both), held_on empty, pass1 clean, no MISSING, skill_sha a3dd52eed574 injected-body verified recomputed equal both
    copies; PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-18T10:19:26+00:00 PLANNED->PENDING minted
- 2026-12-18T10:23:21+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next0415
- 2026-12-18T10:30:50+00:00 CLAIMABLE->CLAIMED by noema-pipeline-next0420 fresh head 72f0da65 scan 319 recent-round (1071 instances) movable Ravi seal 0 PENDING 0 CLAIMABLE noema only this pri9, skill injected-body
  verified, sources 8/8 oid exact fresh, pair ravi CLAIMED parallel identical input_sha not duplicated
- 2026-12-18T10:30:50+00:00 CLAIMED->RUNNING raise unit-08 wider description p2 movement footers clearing 0.005, clock p3 estimated, frames p4 source, comic p5 style, cover withheld p1; rise 5.75
- 2026-12-18T10:30:50+00:00 RUNNING->SUBMITTED output plans/context/units/unit-08/unit-08-raise10-noema-r19.pdf pdf_sha aaeddcc67f77a6c30bb6b5c1f133d64553d716f3634ef8c70d94d62f98e80fc0 score_rise 5.75 checks
  score/changes/note PASS locally renders read cold sole PatrickHand-Regular
- ? 2026-12-18T10:41:36+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-pipeline-next0430 non-maker, seal sampled 5 claims 0 wrong renders cold
  : pair ravi-R19 DONE identical input_sha 45485dd2; submit score_rise 5.75 recomputed from consolidations (description 0.90->0.95 x15, clock 0.60->0.80 x10, frames 0.75->0.88 x15, comic 0.85->0.92 x15,
    reserved fresh_check/approval unchanged); raise file 4 change lines pages 2 description wider movement, 3 clock, 4 frames source, 5 comic style; pdf blob sha256 aaeddcc6 1471284 bytes 5 pages sole PatrickHand-Regular
    embedded subset, build log new_pdf_sha bound; renders viewed cold cover score withheld, p2 moves footers, p3 clock estimated, p4 source new real 3D, p5 style deterministic seeded code 3D present
- 2026-12-18T10:55:15+00:00 IN_REVIEW->DONE
held_since: ''
seal_output: plans/context/units/unit-08/unit-08-raise10-noema-r19.pdf
side_review:
  by: noema-pipeline-next0430
  verdict: 'yes'
  evidence: pair ravi-R19 DONE identical input_sha 45485dd2; submit score_rise 5.75 recomputed from consolidations (description 0.90->0.95 x15, clock 0.60->0.80 x10, frames 0.75->0.88 x15, comic 0.85->0.92
    x15, reserved fresh_check/approval unchanged); raise file 4 change lines pages 2 description wider movement, 3 clock, 4 frames source, 5 comic style; pdf blob sha256 aaeddcc6 1471284 bytes 5 pages sole
    PatrickHand-Regular embedded subset, build log new_pdf_sha bound; renders viewed cold cover score withheld, p2 moves footers, p3 clock estimated, p4 source new real 3D, p5 style deterministic seeded
    code 3D present
  at: '2026-12-18T10:41:36+00:00'
side_reviews:
- by: noema-pipeline-next0430
  verdict: 'yes'
  at: '2026-12-18T10:41:36+00:00'
reviewed_at: '2026-12-18T10:55:15+00:00'
review_wait_minutes: 24.4
review:
  by: ravi-Context-agent
  verdict: 'yes'
  evidence: checks 5/5 rise 5.75
  at: '2026-12-18T10:55:15+00:00'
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
