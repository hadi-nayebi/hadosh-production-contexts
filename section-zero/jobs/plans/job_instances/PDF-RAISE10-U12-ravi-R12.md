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
review_method: 'PDF-FRESH-CHECK on the new sha by a different worker who sees neither the previous score, the target, nor RAISE10_7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310.md; the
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
  path: plans/job_instances/PDF-LEGIBILITY-U12-ravi-R33.files/submit.md
  check: python3 -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U12-ravi-R33/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U12-ravi-R33.files/submit.md').read();
    panels=c.get('panels') or []; f=sum(1 for p in panels if p.get('verdict')=='fail'); pairs=re.findall(r'^(instance|fail_count|verdict):\s*(\S+)\s*$',n,re.M); m=dict(pairs); ok=(c.get('pdf_sha')=='7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310'
    and len(panels)>0 and f==0 and all(p.get('verdict')=='pass' for p in panels) and len(pairs)==3 and m.get('instance')=='PDF-LEGIBILITY-U12-ravi-R33' and m.get('fail_count')=='0' and m.get('verdict')=='pass');
    sys.exit(0 if ok else 1)"
- kind: gate
  path: plans/job_instances/PDF-RAISE10-U12-ravi-R12.md
  check: python3 plans/core/jobs/pdf_raise10_check.py maker plans/job_instances/PDF-RAISE10-U12-ravi-R12.md --instances-dir plans/job_instances --source-pdf plans/job_instances/PDF-ASSEMBLE-U12-ravi-REG6/unit-12.pdf
- kind: file
  path: plans/context/units/unit-12/unit-12-raise10-ravi-r12.pdf
  check: python3 plans/core/jobs/pdf_raise10_check.py score --unit-dir plans/context/units/unit-12 --source-pdf plans/job_instances/PDF-ASSEMBLE-U12-ravi-REG6/unit-12.pdf --source-sha 7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310
    --source-consolidation plans/context/units/unit-12/consolidation_v2.json --source-consolidation-sha d77df96ef701c635bbe1de26f63cdf94a9ceb4a40bfc4a35b33c260898024c50 --new-pdf plans/context/units/unit-12/unit-12-raise10-ravi-r12.pdf
    --new-consolidation plans/context/units/unit-12/consolidation-raise10-ravi-r12.json --build-log plans/context/units/unit-12/RAISE10_7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310-ravi-r12.build.log
    --raise-file plans/context/units/unit-12/RAISE10_7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310-ravi-r12.md --standards plans/context/STANDARDS.draft.json --build-entry plans/core/pdf/build_unit_pdf.py
- kind: file
  path: plans/context/units/unit-12/RAISE10_7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310-ravi-r12.md
  check: python3 plans/core/jobs/pdf_raise10_check.py changes plans/context/units/unit-12/RAISE10_7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310-ravi-r12.md --source-sha 7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310
    --unit-dir plans/context/units/unit-12 --standards plans/context/STANDARDS.draft.json --source-pdf plans/job_instances/PDF-ASSEMBLE-U12-ravi-REG6/unit-12.pdf --neighbours "unit-11=plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/unit-11.pdf@8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277,unit-13=plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG6/unit-13.pdf@b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486"
    --source-consolidation plans/context/units/unit-12/consolidation_v2.json
- kind: hq_note
  path: plans/job_instances/PDF-RAISE10-U12-ravi-R12.files/submit.md
  check: python3 plans/core/jobs/pdf_raise10_check.py note plans/job_instances/PDF-RAISE10-U12-ravi-R12.files/submit.md --instance PDF-RAISE10-U12-ravi-R12 --standards plans/context/STANDARDS.draft.json
    --source-consolidation plans/context/units/unit-12/consolidation_v2.json --new-consolidation plans/context/units/unit-12/consolidation-raise10-ravi-r12.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-RAISE10-U12-ravi-R12
type_version: 10
lifecycle: INVALIDATED
held_on: 'step2/3 mint/input fault: pinned source consolidation plans/context/units/unit-12/consolidation_v2.json (sha256 d77df96e) items carry no id and doc has no unit field; pdf_raise10_check score item_map
  refuses every source item without id and changes known_items is {None}, so no change line can name a known item and score check cannot exit 0; fix is remint on an id+unit-bearing consolidation (both R12
  copies), never hand-edit pinned source'
objective: 'Test round R12 PDF-RAISE10 v10 (accept_output false): raise unit-12 V44 assembled PDF plans/job_instances/PDF-ASSEMBLE-U12-ravi-REG6/unit-12.pdf (sha256 7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310,
  PatrickHand-only) honestly by >= min(pdf_raise_min 5, 79 - work) using consolidation plans/context/units/unit-12/consolidation_v2.json (work 66.0); pre-stamp raise -- unit-12 has no HADI_FEEDBACK (RAISE10
  runs before PDF-STAMP80), so every change cites a standard [STD:] or a pinned neighbour page [NB:]. Legibility bound to PDF-LEGIBILITY-U12-ravi-R33 (both sides, same input; Noema pair copy owed on identical
  input). Story order note: U6 stamp still owed, this is a test round not approval. aspect: widest-gap raise near floor: item at weight 10 done 0.0 plus three zero-done items (5+10+5); floor-edge unit (work
  66 vs pdf_raise_floor 60) so rise must come from biggest-headroom items.'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U12-ravi-REG6/unit-12.pdf
  sha: b153be8a5bb31e4293dc57a47c01ea831274f164
- path: plans/context/units/unit-12/consolidation_v2.json
  sha: faab5e9352537f79bf575bb33b6e5a32f6b2375f
- path: plans/context/STANDARDS.draft.json
  sha: 639904e5b24e71e594499f938ae8cc6baafe6cb3
- path: plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/unit-11.pdf
  sha: 8b9cd91c94a294cd214e2c839272cf77aa1cb791
- path: plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG6/unit-13.pdf
  sha: 598316d0bdc5b5b4aaeed6a304379d51af31dd06
- path: plans/job_instances/PDF-LEGIBILITY-U12-ravi-R33/checklist.json
  sha: 764a8643739c4c4e229ab179310d5a30c0f75f09
- path: plans/job_instances/PDF-LEGIBILITY-U12-ravi-R33.files/submit.md
  sha: 5bba4c903e695dc7bb385d041c77dac7e532c883
- path: plans/core/pdf/build_unit_pdf.py
  sha: 95321ae8eda7b82d2bbe1c548450dcebc22c7257
scope:
  video: section-zero
  unit: unit-12
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-RAISE10-U12-ravi-R12.md
- plans/context/units/unit-12/unit-12-raise10-ravi-r12.pdf
- plans/context/units/unit-12/consolidation-raise10-ravi-r12.json
- plans/context/units/unit-12/RAISE10_7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310-ravi-r12.md
- plans/context/units/unit-12/RAISE10_7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310-ravi-r12.build.log
- plans/job_instances/PDF-RAISE10-U12-ravi-R12.files/submit.md
target_paths: []
may_create_paths:
- plans/context/units/unit-12/unit-12-raise10-ravi-r12.pdf
- plans/context/units/unit-12/consolidation-raise10-ravi-r12.json
- plans/context/units/unit-12/RAISE10_7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310-ravi-r12.md
- plans/context/units/unit-12/RAISE10_7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310-ravi-r12.build.log
depends_on_instances:
- PDF-ASSEMBLE-U12-ravi-REG6
- PDF-LEGIBILITY-U12-ravi-R33
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Context-0237
claimed_at: '2026-12-18T07:37:53+00:00'
maker_run: ''
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
side: ravi
run_kind: test
accept_output: false
priority: 12
lead_inbox: inbox_ravi
minted_by: ravi
writer: Ravi
chain_makers:
- Production-1650
input_space: 'unit unit-12; whole V44 assembled PDF REG6 7e2d151a287a; aspect: widest-gap raise near floor'
hadi_exception: Hadi 2026-12-17 12:48 100 shared PDF-chain test jobs, distinct real input per round; 14:15 minting never stops; RAISE10 1/5 stars ravi depth 0/2 wake 0144
unit: unit-12
unit_dir: plans/context/units/unit-12
source_pdf: plans/job_instances/PDF-ASSEMBLE-U12-ravi-REG6/unit-12.pdf
source_sha: 7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310
source_consolidation: plans/context/units/unit-12/consolidation_v2.json
source_consolidation_sha: d77df96ef701c635bbe1de26f63cdf94a9ceb4a40bfc4a35b33c260898024c50
new_pdf: unit-12-raise10-ravi-r12.pdf
new_consolidation: consolidation-raise10-ravi-r12.json
neighbours: unit-11=plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG6/unit-11.pdf@8a423921c83366501a97931afab66380923988ecc8918a638e034e778e633277,unit-13=plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG6/unit-13.pdf@b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486
video_json: plans/context/STANDARDS.draft.json
video_json_sha: 639904e5b24e71e594499f938ae8cc6baafe6cb3
build_entry: plans/core/pdf/build_unit_pdf.py
legibility_instance: PDF-LEGIBILITY-U12-ravi-R33
legibility_checklist: plans/job_instances/PDF-LEGIBILITY-U12-ravi-R33/checklist.json
legibility_note: plans/job_instances/PDF-LEGIBILITY-U12-ravi-R33.files/submit.md
input_sha: 035a4b44b3ffb0b4feafbcd574195e234be07907
skill_path: plans/job_types/_skills/PDF-RAISE10.skill.md
skill_sha: a3dd52eed574208ab8651d6d7681d9ba6b41aa48ba73e68e63dc58ea6a8cd6d9
critique:
- pass: 1
  by: ravi-mint0144
  at: '2026-12-18T07:00:57+00:00'
  verdict: fixed
  note: 'pass1 mint0144: inputs exist/pass (REG6 ASSEMBLE DONE, LEGIBILITY pass fail_count 0 bound sha, work below cap above floor 60, neighbours pinned, side-suffixed targets disjoint, priority set, PDF
    focus); audit flags only C3 paired copy owed Noema (RAISE10) / clean (LEGIBILITY pool); fixed video_json_sha git pin C54'
  side: ravi
  fixes:
  - video_json_sha git-blob pin added (C54)
- pass: 2
  by: noema-pipeline-next0230
  at: '2026-12-18T07:22:40+00:00'
  verdict: flagged
  note: 'pass2 noema targeted: deps PDF-ASSEMBLE-U12-ravi-REG6 DONE + PDF-LEGIBILITY-U12-ravi-R33 DONE, targets absent side-disjoint, no MISSING, skill_sha a3dd52eed574 injected-body verified recomputed;
    BUT one-sided mint: pair PDF-RAISE10-U12-noema-R12 absent at fresh head (objective states Noema pair copy owed on identical input), so identical input_sha 035a4b44b3ff pair check impossible and star
    pair cannot form; source pins stale at fresh head: plans/context/STANDARDS.draft.json pin 51d0bd7672ca head 639904e5b24e; owner mint noema-R12 identical input_sha side-disjoint targets (repinning stale
    pins first if any) or delete+remint pair clean, then pass3'
  side: noema
- pass: 3
  by: noema-pipeline-next0250
  at: '2026-12-18T07:35:53+00:00'
  verdict: clean
  note: 'pass3 noema: pair PDF-RAISE10-U12-noema-R12 minted this commit identical input_sha 035a4b44b3ff side-disjoint targets, stale STANDARDS.draft pin repinned 51d0bd7672ca to 639904e5b24e both copies
    (volatile-excluded from input_sha, identity unchanged), source pins 8/8 oid exact fresh after repin, deps ASSEMBLE REG6 DONE + LEGIBILITY R33 DONE, skill_sha a3dd52eed574 injected-body verified recomputed;
    PENDING->CLAIMABLE'
  side: noema
history:
- 2026-12-18T07:22:40+00:00 PENDING pass2 flagged noema-pipeline-next0230 one-sided pair absent, owner mint identical noema copy or delete+remint
- 2026-12-18T06:57:46+00:00 PLANNED->PENDING minted
- 2026-12-18T07:35:53+00:00 PENDING->CLAIMABLE inputs ready pass3 clean noema-pipeline-next0250 pair minted identical input, STANDARDS pin repinned
- 2026-12-18T07:37:53+00:00 CLAIMABLE->CLAIMED by Context-0237
- '2026-12-18T07:42:42+00:00 CLAIMED->BLOCKED step2/3 mint/input fault: pinned source consolidation plans/context/units/unit-12/consolidation_v2.json (sha256 d77df96e) items carry no id and doc has no unit
  field; pdf_raise10_check score item_map refuses every source item without id and changes known_items is {None}, so no change line can name a known item and score check cannot exit 0; fix is remint on
  an id+unit-bearing consolidation (both R12 copies), never hand-edit pinned source'
- '2026-12-18T07:56:05+00:00 BLOCKED->INVALIDATED batch flaw A-708/A-709: pinned consolidation_v2.json items lack id, doc lacks unit; pair copies invalidated TLDR-0251a; remint on fixed consolidation'
held_since: '2026-12-18T07:42:42+00:00'
kill_at: '2026-12-18T08:11:16+00:00'
paused_minutes: 13.4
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
