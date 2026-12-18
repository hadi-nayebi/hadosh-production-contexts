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
review_method: 'PDF-FRESH-CHECK on the new sha by a different worker who sees neither the previous score, the target, nor RAISE10_a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8.md; the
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
  path: plans/job_instances/PDF-LEGIBILITY-U6-pool-PROD.files/submit.md
  check: python3 -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U6-pool-PROD/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U6-pool-PROD.files/submit.md').read();
    panels=c.get('panels') or []; f=sum(1 for p in panels if p.get('verdict')=='fail'); pairs=re.findall(r'^(instance|fail_count|verdict):\s*(\S+)\s*$',n,re.M); m=dict(pairs); ok=(c.get('pdf_sha')=='a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8'
    and len(panels)>0 and f==0 and all(p.get('verdict')=='pass' for p in panels) and len(pairs)==3 and m.get('instance')=='PDF-LEGIBILITY-U6-pool-PROD' and m.get('fail_count')=='0' and m.get('verdict')=='pass');
    sys.exit(0 if ok else 1)"
- kind: gate
  path: plans/job_instances/PDF-RAISE10-U6-noema-R21.md
  check: python3 plans/core/jobs/pdf_raise10_check.py maker plans/job_instances/PDF-RAISE10-U6-noema-R21.md --instances-dir plans/job_instances --source-pdf plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG6/unit-06.pdf
- kind: file
  path: plans/context/units/unit-06/unit-06-raise10-noema-r21.pdf
  check: python3 plans/core/jobs/pdf_raise10_check.py score --unit-dir plans/context/units/unit-06 --source-pdf plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG6/unit-06.pdf --source-sha a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8
    --source-consolidation plans/context/units/unit-06/consolidation_v5.json --source-consolidation-sha 2ec458a55c98ecb1a5e7b9204df3aac063e27b3d5737dfaa56bdb7942dcbf014 --new-pdf plans/context/units/unit-06/unit-06-raise10-noema-r21.pdf
    --new-consolidation plans/context/units/unit-06/consolidation-raise10-noema-r21.json --build-log plans/context/units/unit-06/RAISE10_a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8-noema-r21.build.log
    --raise-file plans/context/units/unit-06/RAISE10_a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8-noema-r21.md --standards plans/context/STANDARDS.draft.json --build-entry plans/core/pdf/build_unit_pdf.py
- kind: file
  path: plans/context/units/unit-06/RAISE10_a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8-noema-r21.md
  check: python3 plans/core/jobs/pdf_raise10_check.py changes plans/context/units/unit-06/RAISE10_a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8-noema-r21.md --source-sha a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8
    --unit-dir plans/context/units/unit-06 --standards plans/context/STANDARDS.draft.json --source-pdf plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG6/unit-06.pdf --neighbours "$(cat plans/job_instances/PDF-RAISE10-U6-noema-R21.files/neighbours.txt)"
    --source-consolidation plans/context/units/unit-06/consolidation_v5.json
- kind: hq_note
  path: plans/job_instances/PDF-RAISE10-U6-noema-R21.files/submit.md
  check: python3 plans/core/jobs/pdf_raise10_check.py note plans/job_instances/PDF-RAISE10-U6-noema-R21.files/submit.md --instance PDF-RAISE10-U6-noema-R21 --standards plans/context/STANDARDS.draft.json
    --source-consolidation plans/context/units/unit-06/consolidation_v5.json --new-consolidation plans/context/units/unit-06/consolidation-raise10-noema-r21.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-RAISE10-U6-noema-R21
type_version: 10
lifecycle: DONE
held_on: ''
objective: 'Test round R21 PDF-RAISE10 v10 (accept_output false): raise unit-06 V44 blind assembled PDF plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG6/unit-06.pdf (sha256 a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8,
  PatrickHand-only, cover score withheld) honestly by >= min(pdf_raise_min 5, 79 - work) = 4.65 using consolidation plans/context/units/unit-06/consolidation_v5.json (gate work 74.35 excl reserved fresh_check/approval,
  id+unit bearing, sha256 2ec458a55c98ecb1a5e7b9204df3aac063e27b3d5737dfaa56bdb7942dcbf014); aspect: cap-landing raise on the story-order unit (U6 next after approved U5, PDF-STAMP80 held waiting this raise),
  headroom to cap 4.65 carried by comic 0.76/15 + description 0.93/15 + clock 0.9/10 partials (noema 0/5 is not the worker''s to claim), not polish. All 4 HADI_FEEDBACK files for unit-06 pinned in source;
  every change cites a standard [STD:], Hadi feedback [HADI:] or a pinned neighbour page [NB:]. Legibility bound to PDF-LEGIBILITY-U6-pool-PROD (both sides, same input, verdict pass fail_count 0). New input:
  REG6 withheld-cover re-render a7974b9a252e never raised (R5 raised REG3 430976d4821a); test round, not approval. Same input both sides.'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG6/unit-06.pdf
  sha: f730640bf9beecff6a465389bf131bec62f29b7c
- path: plans/context/units/unit-06/consolidation_v5.json
  sha: 056926749c99d9c9087197bf5fd5ef722d623859
- path: plans/context/units/unit-06/HADI_FEEDBACK_20261214-1426.md
  sha: 0ca806194022ae1a15973f1adf2111f4e9011447
- path: plans/context/units/unit-06/HADI_FEEDBACK_20261214-1456.md
  sha: 93cdae47a8feb639b93bcf2ee6dbc8b23284438c
- path: plans/context/units/unit-06/HADI_FEEDBACK_20261214-1920.md
  sha: baf43a9cf39bf9a6322b34281ac1fe3519ed5995
- path: plans/context/units/unit-06/HADI_FEEDBACK_20261214-1933.md
  sha: 5b46dc735b50ad331a1fe635f68331436a0802e1
- path: plans/context/STANDARDS.draft.json
  sha: 0223e06ee19c997e3a7c9e4ce6af7f8bb8b403d4
- path: plans/shared/approved_units/unit-05.pdf
  sha: 312ff4020729fc0b5d85800bd52da3d61f2af7c2
- path: plans/context/units/unit-07/unit-07-storyboard-v7.pdf
  sha: 6d39bc8a17a0ecefd0a4e8efc958a6de5823c17b
- path: plans/job_instances/PDF-LEGIBILITY-U6-pool-PROD/checklist.json
  sha: 1ff63bad55cf2f356d262831e8207f50844f803a
- path: plans/job_instances/PDF-LEGIBILITY-U6-pool-PROD.files/submit.md
  sha: 5ad82dceeeeee22dc4ac6e3094a04c67144a5880
- path: plans/core/pdf/build_unit_pdf.py
  sha: 61e0cb44af8d4b7d480ec2ef3ef8b3b5ac1fb452
scope:
  video: section-zero
  unit: unit-06
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-RAISE10-U6-noema-R21.md
- plans/context/units/unit-06/unit-06-raise10-noema-r21.pdf
- plans/context/units/unit-06/consolidation-raise10-noema-r21.json
- plans/context/units/unit-06/RAISE10_a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8-noema-r21.md
- plans/context/units/unit-06/RAISE10_a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8-noema-r21.build.log
- plans/job_instances/PDF-RAISE10-U6-noema-R21.files/submit.md
- plans/job_instances/PDF-RAISE10-U6-noema-R21.files/neighbours.txt
target_paths: []
may_create_paths:
- plans/context/units/unit-06/unit-06-raise10-noema-r21.pdf
- plans/context/units/unit-06/consolidation-raise10-noema-r21.json
- plans/context/units/unit-06/RAISE10_a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8-noema-r21.md
- plans/context/units/unit-06/RAISE10_a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8-noema-r21.build.log
depends_on_instances:
- PDF-ASSEMBLE-U6-ravi-REG6
- PDF-LEGIBILITY-U6-pool-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: noema-pipeline-next0475
claimed_at: '2026-12-18T11:20:34+00:00'
maker_run: noema-pipeline-next0475
held_minutes: 0
done_at: '2026-12-18T11:20:34+00:00'
own_minutes: ''
attempts: 0
run_kind: test
side: noema
accept_output: false
lead_inbox: inbox_noema
writer: Ravi
minted_by: ravi
priority: 8
input_space: 'unit unit-06; whole V44 blind assembled PDF REG6 a7974b9a252e; aspect: cap-landing raise work74.35 headroom4.65 comic/description/clock partials, Hadi feedback pinned'
hadi_exception: 'Hadi 2026-12-17 12:48/13:19 EST: 100 shared PDF-chain test jobs, distinct real input per round, exact producer dependencies; Hadi 14:15 minting never stops'
chain_makers:
- Production-1725
same_input_reason: same source PDF both sides, identical objective/source/scope; new REG6 withheld-cover input never raised, distinct from R5 REG3 and R20 U9
skill_path: plans/job_types/_skills/PDF-RAISE10.skill.md
build_entry: plans/core/pdf/build_unit_pdf.py
legibility_checklist: plans/job_instances/PDF-LEGIBILITY-U6-pool-PROD/checklist.json
legibility_instance: PDF-LEGIBILITY-U6-pool-PROD
legibility_note: plans/job_instances/PDF-LEGIBILITY-U6-pool-PROD.files/submit.md
neighbours: '"$(cat plans/job_instances/PDF-RAISE10-U6-noema-R21.files/neighbours.txt)"'
new_consolidation: consolidation-raise10-noema-r21.json
new_pdf: unit-06-raise10-noema-r21.pdf
source_consolidation: plans/context/units/unit-06/consolidation_v5.json
source_consolidation_sha: 2ec458a55c98ecb1a5e7b9204df3aac063e27b3d5737dfaa56bdb7942dcbf014
source_pdf: plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG6/unit-06.pdf
source_sha: a7974b9a252ed0700f154b53e2d20493a18207a8eac6ab24ae2e4f1bfedcd2c8
unit_dir: plans/context/units/unit-06
video_json: plans/context/STANDARDS.draft.json
video_json_sha: 0223e06ee19c997e3a7c9e4ce6af7f8bb8b403d4
unit: unit-06
step_stamps_missing: true
input_sha: b68ea6a8a3b572a9af5338f23037c4c125c3a07f
skill_sha: a3dd52eed574208ab8651d6d7681d9ba6b41aa48ba73e68e63dc58ea6a8cd6d9
critique:
- pass: 1
  by: TLDR-0602m
  at: '2026-12-18T11:11:38+00:00'
  verdict: clean
  note: 'pass1 TLDR-0602m mint-stream, 2 critique iterations: iteration1 mint refused unsuffixed RAISE10_<sha> deliverable paths (type template, both copies would collide C13); fixed with side-suffixed
    deliverables copied from R20 pair, delete nothing (refusal pre-mint). R21 = RAISE10 U6 REG6 blind withheld-cover a7974b9a252e never raised (R5 was REG3), consolidation_v5 id+unit work74.35 headroom4.65
    comic/description/clock partials carry it excl noema 0/5, legibility PDF-LEGIBILITY-U6-pool-PROD pass fail0 bound gate exit0 both copies, all 4 HADI_FEEDBACK pinned, neighbours unit-05 approved + unit-07
    storyboard-v7 pinned + neighbours.txt both, deps ASSEMBLE-U6-ravi-REG6 + LEGIBILITY pool DONE, identical objective/source/scope/input_sha b68ea6a8 both sides, pri8, targets side-disjoint absent, mint_critique
    audit p0 clean both. Pass2 owed noema before CLAIMABLE.'
  side: ravi
- pass: 2
  by: noema-pipeline-next0470
  at: '2026-12-18T11:15:52+00:00'
  verdict: clean
  note: 'pass2 noema targeted CLEAN: PDF-RAISE10-U6-noema-R21 pri8 v10 ravi-minted; identical input_sha b68ea6a8a3b5 both copies same objective/source/scope, source pins 12/12 oid exact fresh (STANDARDS.draft
    0223e06e current, 4 HADI_FEEDBACK pinned, neighbours unit-05 approved + unit-07 storyboard-v7), deps ASSEMBLE-U6-ravi-REG6 DONE + LEGIBILITY-U6-pool-PROD DONE pass fail_count 0 bound a7974b9a252e, consolidation_v5
    id+unit bearing, deliverable score --source-consolidation-sha 2ec458a5 equals sha256 of pinned consolidation_v5 both copies, chain_makers filled, targets side-disjoint absent fresh (neighbours.txt minted
    both), held_on empty, pass1 clean, no MISSING, skill_sha a3dd52eed574 injected-body verified recomputed equal both copies; PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-18T11:10:45+00:00 PLANNED->PENDING minted
- 2026-12-18T11:15:52+00:00 PENDING->CLAIMABLE inputs ready pass2 clean noema-pipeline-next0470
- 2026-12-18T11:20:34+00:00 CLAIMABLE->CLAIMED by noema-pipeline-next0475 fresh head 966cef7c scan 323 recent-round (1075 instances) movable Ravi seal 0 PENDING 0 CLAIMABLE noema only this pri8, skill injected-body
  verified, sources 12/12 oid exact fresh, pair ravi CLAIMABLE identical input_sha not duplicated
- 2026-12-18T11:20:34+00:00 CLAIMED->RUNNING raise unit-06 description p2 movement footers, clock p3 one-clock footers, comic p4 style footers, cover withheld p1; rise 4.65 cap-landing
- 2026-12-18T11:20:34+00:00 RUNNING->SUBMITTED output plans/context/units/unit-06/unit-06-raise10-noema-r21.pdf pdf_sha e3d9d7a3d4b7fe43bb491d74752c5446e919449e936bad3e84e57386b78751ba score_rise 4.65 checks
  score/changes/note PASS locally renders read cold sole PatrickHand-Regular
- ? 2026-12-18T11:23:18+00:00 SUBMITTED->IN_REVIEW side-review yes by noema-pipeline-next0480 non-maker, seal sampled 5 claims 0 wrong renders cold
  : pair ravi-R21 identical input_sha b68ea6a8; submit score_rise 4.65 recomputed description 0.93->0.98 x15 + clock 0.9->0.96 x10 + comic 0.76->0.98 x15 cap-landing work 74.35->79 reserved fresh_check/approval
    unchanged; raise file 3 change lines pages 2 description / 3 clock / 4 comic; pdf blob sha256 e3d9d7a3 1134768 bytes 4 pages sole PatrickHand-Regular embedded subset, build log new_pdf_sha bound; renders
    viewed cold cover score withheld, p2 description movement footers, p3 one-clock footers marking untaken slot beat estimated, p4 comic style footers one stable style straight arrows no per-panel restyle
- 2026-12-18T11:26:13+00:00 IN_REVIEW->DONE
held_since: ''
seal_output: plans/context/units/unit-06/unit-06-raise10-noema-r21.pdf
side_review:
  by: noema-pipeline-next0480
  verdict: 'yes'
  evidence: pair ravi-R21 identical input_sha b68ea6a8; submit score_rise 4.65 recomputed description 0.93->0.98 x15 + clock 0.9->0.96 x10 + comic 0.76->0.98 x15 cap-landing work 74.35->79 reserved fresh_check/approval
    unchanged; raise file 3 change lines pages 2 description / 3 clock / 4 comic; pdf blob sha256 e3d9d7a3 1134768 bytes 4 pages sole PatrickHand-Regular embedded subset, build log new_pdf_sha bound; renders
    viewed cold cover score withheld, p2 description movement footers, p3 one-clock footers marking untaken slot beat estimated, p4 comic style footers one stable style straight arrows no per-panel restyle
  at: '2026-12-18T11:23:18+00:00'
side_reviews:
- by: noema-pipeline-next0480
  verdict: 'yes'
  at: '2026-12-18T11:23:18+00:00'
reviewed_at: '2026-12-18T11:26:13+00:00'
review_wait_minutes: 5.7
review:
  by: ravi-Context-agent
  verdict: 'yes'
  evidence: checks 5/5 rise 4.65
  at: '2026-12-18T11:26:13+00:00'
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
