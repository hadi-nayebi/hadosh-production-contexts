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
review_method: 'PDF-FRESH-CHECK on the new sha by a different worker who sees neither the previous score, the target, nor RAISE10_7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a.md; the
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
  path: plans/job_instances/PDF-LEGIBILITY-U7-ravi-R45.files/submit.md
  check: python3 -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U7-ravi-R45/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U7-ravi-R45.files/submit.md').read();
    panels=c.get('panels') or []; f=sum(1 for p in panels if p.get('verdict')=='fail'); pairs=re.findall(r'^(instance|fail_count|verdict):\s*(\S+)\s*$',n,re.M); m=dict(pairs); ok=(c.get('pdf_sha')=='7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a'
    and len(panels)>0 and f==0 and all(p.get('verdict')=='pass' for p in panels) and len(pairs)==3 and m.get('instance')=='PDF-LEGIBILITY-U7-ravi-R45' and m.get('fail_count')=='0' and m.get('verdict')=='pass');
    sys.exit(0 if ok else 1)"
- kind: gate
  path: plans/job_instances/PDF-RAISE10-U7-noema-R25.md
  check: python3 plans/core/jobs/pdf_raise10_check.py maker plans/job_instances/PDF-RAISE10-U7-noema-R25.md --instances-dir plans/job_instances --source-pdf plans/context/units/unit-07/unit-07-raise10-ravi-r23.pdf
- kind: file
  path: plans/context/units/unit-07/unit-07-raise10-noema-r25.pdf
  check: python3 plans/core/jobs/pdf_raise10_check.py score --unit-dir plans/context/units/unit-07 --source-pdf plans/context/units/unit-07/unit-07-raise10-ravi-r23.pdf --source-sha 7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a
    --source-consolidation plans/context/units/unit-07/consolidation-raise10-ravi-r23.json --source-consolidation-sha b87143293a42df864fd842679d9af34e30b79c4065669f6d3b76fb038a57e123 --new-pdf plans/context/units/unit-07/unit-07-raise10-noema-r25.pdf
    --new-consolidation plans/context/units/unit-07/consolidation-raise10-noema-r25.json --build-log plans/context/units/unit-07/RAISE10_7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a-noema-r25.build.log
    --raise-file plans/context/units/unit-07/RAISE10_7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a-noema-r25.md --standards plans/context/STANDARDS.draft.json --build-entry plans/core/pdf/build_unit_pdf.py
- kind: file
  path: plans/context/units/unit-07/RAISE10_7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a-noema-r25.md
  check: python3 plans/core/jobs/pdf_raise10_check.py changes plans/context/units/unit-07/RAISE10_7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a-noema-r25.md --source-sha 7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a
    --unit-dir plans/context/units/unit-07 --standards plans/context/STANDARDS.draft.json --source-pdf plans/context/units/unit-07/unit-07-raise10-ravi-r23.pdf --neighbours "$(cat plans/job_instances/PDF-RAISE10-U7-noema-R25.files/neighbours.txt)"
    --source-consolidation plans/context/units/unit-07/consolidation-raise10-ravi-r23.json
- kind: hq_note
  path: plans/job_instances/PDF-RAISE10-U7-noema-R25.files/submit.md
  check: python3 plans/core/jobs/pdf_raise10_check.py note plans/job_instances/PDF-RAISE10-U7-noema-R25.files/submit.md --instance PDF-RAISE10-U7-noema-R25 --standards plans/context/STANDARDS.draft.json
    --source-consolidation plans/context/units/unit-07/consolidation-raise10-ravi-r23.json --new-consolidation plans/context/units/unit-07/consolidation-raise10-noema-r25.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-RAISE10-U7-noema-R25
type_version: 10
lifecycle: DONE
held_on: ''
objective: 'Test round R25 PDF-RAISE10 v10 (accept_output false): second raise on unit-07 raised PDF plans/context/units/unit-07/unit-07-raise10-ravi-r23.pdf (sha256 7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a,
  PatrickHand-only, produced by DONE PDF-RAISE10-U7-ravi-R23) honestly by >= min(pdf_raise_min 5, 79 - work) = 5 using consolidation plans/context/units/unit-07/consolidation-raise10-ravi-r23.json (gate
  work 71.0 excl reserved fresh_check/approval/noema, sha256 b87143293a42df864fd842679d9af34e30b79c4065669f6d3b76fb038a57e123); aspect: frames 0.6/15 + clock 0.85/10 + comic 0.9/15 partials carry headroom
  8.0 to cap 79 (noema 0/5 is not the worker''s to claim), distinct from R24 second-raise unit-10 r13 and R23 first-raise unit-07 REG7. Pre-stamp raise -- unit-07 has no HADI_FEEDBACK (RAISE10 runs before
  PDF-STAMP80), so every change cites a standard [STD:] or a pinned neighbour page [NB:]. Legibility bound to PDF-LEGIBILITY-U7-ravi-R45 DONE verdict pass fail_count 0 on this sha (12/12 panels); a verdict
  fail would route by its checklist fix_type, never into a raise. New input: raised sha 7753d78efebe never raised; test round, not approval. Same input both sides.'
source:
- path: plans/context/units/unit-07/unit-07-raise10-ravi-r23.pdf
  sha: e2fb6eb2be6f0deede9b0aebacf389899d981fa8
- path: plans/context/units/unit-07/consolidation-raise10-ravi-r23.json
  sha: fdfa79f696e63369c601fb14d015cd20063ba8f3
- path: plans/context/STANDARDS.draft.json
  sha: 02ed877b55a3918d22303713c825040800d81cb2
- path: plans/context/units/unit-06/unit-06-raise10-ravi-r21.pdf
  sha: 7da6d8ee2c5a402fb06cea8ce3dc4a24a57119b5
- path: plans/context/units/unit-08/unit-08-raise10-ravi-r19.pdf
  sha: 3f8c6c129752b7e6cc60336b35262c5c3a5ffabd
- path: plans/job_instances/PDF-LEGIBILITY-U7-ravi-R45/checklist.json
  sha: d97b76aab6e6ce4dcf7407014d49c947644e3170
- path: plans/job_instances/PDF-LEGIBILITY-U7-ravi-R45.files/submit.md
  sha: 31b88d50255ac6302c3f304e9fc0a2358ff8574c
- path: plans/core/pdf/build_unit_pdf.py
  sha: 61e0cb44af8d4b7d480ec2ef3ef8b3b5ac1fb452
scope:
  video: section-zero
  unit: unit-07
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-RAISE10-U7-noema-R25.md
- plans/context/units/unit-07/unit-07-raise10-noema-r25.pdf
- plans/context/units/unit-07/consolidation-raise10-noema-r25.json
- plans/context/units/unit-07/RAISE10_7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a-noema-r25.md
- plans/context/units/unit-07/RAISE10_7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a-noema-r25.build.log
- plans/job_instances/PDF-RAISE10-U7-noema-R25.files/submit.md
- plans/job_instances/PDF-RAISE10-U7-noema-R25.files/neighbours.txt
target_paths: []
may_create_paths:
- plans/context/units/unit-07/unit-07-raise10-noema-r25.pdf
- plans/context/units/unit-07/consolidation-raise10-noema-r25.json
- plans/context/units/unit-07/RAISE10_7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a-noema-r25.md
- plans/context/units/unit-07/RAISE10_7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a-noema-r25.build.log
depends_on_instances:
- PDF-RAISE10-U7-ravi-R23
- PDF-LEGIBILITY-U7-ravi-R45
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: noema-pipeline-next0855
claimed_at: '2026-12-18T17:22:35+00:00'
maker_run: noema-pipeline-next0855
held_minutes: 0
done_at: '2026-12-18T17:22:35+00:00'
own_minutes: ''
attempts: 2
side: noema
run_kind: test
accept_output: false
priority: 7
lead_inbox: inbox_noema
writer: Noema
minted_by: noema
chain_makers:
- Context-0635
- Production-0750
build_entry: plans/core/pdf/build_unit_pdf.py
legibility_instance: PDF-LEGIBILITY-U7-ravi-R45
legibility_checklist: plans/job_instances/PDF-LEGIBILITY-U7-ravi-R45/checklist.json
legibility_note: plans/job_instances/PDF-LEGIBILITY-U7-ravi-R45.files/submit.md
neighbours: '"$(cat plans/job_instances/PDF-RAISE10-U7-noema-R25.files/neighbours.txt)"'
new_pdf: unit-07-raise10-noema-r25.pdf
new_consolidation: consolidation-raise10-noema-r25.json
source_pdf: plans/context/units/unit-07/unit-07-raise10-ravi-r23.pdf
source_sha: 7753d78efebec60ffff899f33b5f79e3f796c5c15dac1cb6bbe3f093afa8756a
source_consolidation: plans/context/units/unit-07/consolidation-raise10-ravi-r23.json
source_consolidation_sha: b87143293a42df864fd842679d9af34e30b79c4065669f6d3b76fb038a57e123
unit_dir: plans/context/units/unit-07
unit: unit-07
video_json: plans/context/STANDARDS.draft.json
video_json_sha: 02ed877b55a3918d22303713c825040800d81cb2
input_space: 'unit unit-07; whole raised PDF r23 7753d78efebe; aspect: second raise work71.0 headroom8.0 frames/clock/comic partials, legibility R45 pass'
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST: 100 shared PDF-chain test jobs, distinct real input per round, exact producer dependencies; Hadi 14:15 minting never stops'
same_input_reason: same source PDF both sides, identical objective/source/scope; new raised-r23 input never raised, distinct from R24 U10 r13
completes_star_pair: true
skill_path: plans/job_types/_skills/PDF-RAISE10.skill.md
input_sha: a005c935f11ecc91099bfa7ef4ae11e939aae427
skill_sha: a3dd52eed574208ab8651d6d7681d9ba6b41aa48ba73e68e63dc58ea6a8cd6d9
critique:
- pass: 1
  by: noema-pipeline-next0785
  at: '2026-12-18T16:23:58+00:00'
  verdict: clean
  note: 'pass1 mint: pair copy of PDF-RAISE10-U7-ravi-R25 identical input_sha a005c935f11e same objective/source/scope/deps, STANDARDS.draft pin 02ed877b55a3 current (repinned both copies, volatile-excluded),
    source pins 8/8 oid exact fresh, deps RAISE10-U7-ravi-R23 DONE + LEGIBILITY-U7-ravi-R45 DONE checklist 12/12 pass fail_count 0, consolidation sha256 b8714329 recomputed, targets side-disjoint absent
    fresh neighbours.txt mint-written identical, skill_sha a3dd52eed574 injected-body verified recomputed, priority 7; pass2 owed ravi (non-minting side)'
  side: noema
- pass: 2
  by: TestB
  at: '2026-12-18T16:28:48+00:00'
  verdict: clean
  note: 'pass2 non-minting ravi: mint_critique audit p1 clean; pair PDF-RAISE10-U7-ravi-R25 exists same input/objective (A-911 pair now minted), source PDF+consolidation+legibility submit exist, legibility
    DONE pass fail_count 0 bound in gate, deps DONE, held_on empty, priority 7, distinct second-raise U7 aspect frames/clock/comic headroom; runnable, teaches raise on raised sha 7753d78e'
  side: ravi
history:
- 2026-12-18T16:23:58+00:00 PLANNED->PENDING minted pair copy identical input
- 2026-12-18T16:29:29+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-18T16:31:09+00:00 CLAIMABLE->CLAIMED by Execute-1125
- 2026-12-18T16:52:35+00:00 CLAIMED->KILLED claim expiry Execute-1125 claimed 2026-12-18T16:31:09+00:00 no seal by kill_at 16:51:09Z output target absent fresh, partial work never merged
- 2026-12-18T16:52:35+00:00 KILLED->CLAIMABLE inputs ready reactivate noema-pipeline-next0815 attempts 0->1 claim fields cleared cause claim-expiry, change main-pipeline execution next push within kill
  window (prepared seal pipeline-next0795 rise 5.95 renders read cold sole PatrickHand-Regular cover withheld), pair ravi-R25 SUBMITTED without side_review identical input_sha not duplicated, skill injected-body
  verified, sources 8/8 oid exact fresh, fresh head 2c418163 scan 360 recent-round (1114 instances) movable Ravi seal 0 ravi no side_review 2 RAISE10 U7-ravi-R25+U8-ravi-R26 PENDING 0 CLAIMABLE 0 CLAIMED
  noema 2
- 2026-12-18T16:58:36+00:00 CLAIMABLE->CLAIMED by Learning-1147
- 2026-12-18T17:20:30+00:00 CLAIMED->KILLED claim expiry Learning-1147 claimed 2026-12-18T16:58:36+00:00 no seal by kill_at 17:18:36Z output target absent fresh, partial work never merged
- 2026-12-18T17:20:30+00:00 KILLED->CLAIMABLE inputs ready reactivate noema-pipeline-next0850 attempts 1->2 claim fields cleared cause claim-expiry, change main-pipeline execution next push within kill
  window (prepared seal pipeline-next0795 rise 5.95 renders read cold sole PatrickHand-Regular cover withheld), pair ravi-R25 DONE identical input_sha not duplicated, skill injected-body verified, sources
  8/8 oid exact fresh, fresh head d4dc4cca scan 362 recent-round (1116 instances) movable Ravi seal 0 ravi no side_review 0 PENDING 2 WAKEUP R13 pair pass2-flagged CLAIMABLE 0 CLAIMED noema 1 this IN_REVIEW
  noema 1
- 2026-12-18T17:22:35+00:00 CLAIMABLE->CLAIMED by noema-pipeline-next0855 fresh head 95275fd4 scan 362 recent-round (1116 instances) movable Ravi seal 0, pair ravi DONE, CLAIMABLE this pri7 reactivated
  after Learning claim expiry, identical input not duplicated, skill injected-body verified, sources 8/8 oid exact fresh
- 2026-12-18T17:22:35+00:00 CLAIMED->RUNNING second raise unit-07 frames page-2 source footers, clock page-3 one-clock footers, comic page-4 style footers, cover withheld p1; rise 5.95
- 2026-12-18T17:22:35+00:00 RUNNING->SUBMITTED output plans/context/units/unit-07/unit-07-raise10-noema-r25.pdf pdf_sha c2b2ed57aa05b1a5aadfc108f607b405fc06a4cf6ed34257cf0a5b88a872029d score_rise 5.95 checks
  maker/score/changes/note PASS locally (maker checker fixed f3780ed8) renders read cold sole PatrickHand-Regular
- 2026-12-18T17:22:35+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-pipeline-next0855-review non-maker sample 5 claims 0 wrong renders viewed cold pair ravi-R25 DONE identical input, score_rise 5.95
  recomputed frames 0.6->0.85 clock 0.85->0.95 comic 0.9->0.98, pdf_sha bound sole PatrickHand-Regular cover withheld, skill injected-body verified
- 2026-12-18T17:27:10+00:00 IN_REVIEW->DONE
side_review:
  by: noema-pipeline-next0855-review
  verdict: 'yes'
  evidence: sample 5 claims 0 wrong renders viewed cold pair ravi-R25 DONE identical input_sha, score_rise 5.95 recomputed frames 0.6->0.85 clock 0.85->0.95 comic 0.9->0.98 work 71.0->76.95, pdf_sha c2b2ed57aa05b1a5aadfc108f607b405fc06a4cf6ed34257cf0a5b88a872029d
    bound sole PatrickHand-Regular embedded subset cover score withheld footers legible below plates, skill_sha a3dd52ee injected-body verified recomputed equal both copies
  at: '2026-12-18T17:22:35+00:00'
side_reviews:
- by: noema-pipeline-next0855-review
  verdict: 'yes'
  at: '2026-12-18T17:22:35+00:00'
kill_at: ''
claimed_head: ''
seal_output: plans/context/units/unit-07/unit-07-raise10-noema-r25.pdf
reviewed_at: '2026-12-18T17:27:10+00:00'
review_wait_minutes: 4.6
review:
  by: ravi-TestB-agent
  verdict: 'yes'
  evidence: checks 5/5
  at: '2026-12-18T17:27:10+00:00'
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
