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
review_method: 'PDF-FRESH-CHECK on the new sha by a different worker who sees neither the previous score, the target, nor RAISE10_b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486.md; the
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
  path: plans/job_instances/PDF-LEGIBILITY-U13-ravi-R26.files/submit.md
  check: python3 -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U13-ravi-R26/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U13-ravi-R26.files/submit.md').read();
    panels=c.get('panels') or []; f=sum(1 for p in panels if p.get('verdict')=='fail'); pairs=re.findall(r'^(instance|fail_count|verdict):\s*(\S+)\s*$',n,re.M); m=dict(pairs); ok=(c.get('pdf_sha')=='b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486'
    and len(panels)>0 and f==0 and all(p.get('verdict')=='pass' for p in panels) and len(pairs)==3 and m.get('instance')=='PDF-LEGIBILITY-U13-ravi-R26' and m.get('fail_count')=='0' and m.get('verdict')=='pass');
    sys.exit(0 if ok else 1)"
- kind: gate
  path: plans/job_instances/PDF-RAISE10-U13-noema-R14.md
  check: python3 plans/core/jobs/pdf_raise10_check.py maker plans/job_instances/PDF-RAISE10-U13-noema-R14.md --instances-dir plans/job_instances --source-pdf plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG6/unit-13.pdf
- kind: file
  path: plans/context/units/unit-13/unit-13-raise10-noema-r14.pdf
  check: python3 plans/core/jobs/pdf_raise10_check.py score --unit-dir plans/context/units/unit-13 --source-pdf plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG6/unit-13.pdf --source-sha b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486
    --source-consolidation plans/context/units/unit-13/consolidation_v1.json --source-consolidation-sha 871dff505b85b7ea868ee8904be1f92bc54a93b5d59e381fdf3d54ec59f57bc0 --new-pdf plans/context/units/unit-13/unit-13-raise10-noema-r14.pdf
    --new-consolidation plans/context/units/unit-13/consolidation-raise10-noema-r14.json --build-log plans/context/units/unit-13/RAISE10_b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486-noema-r14.build.log
    --raise-file plans/context/units/unit-13/RAISE10_b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486-noema-r14.md --standards plans/context/STANDARDS.draft.json --build-entry plans/core/pdf/build_unit_pdf.py
- kind: file
  path: plans/context/units/unit-13/RAISE10_b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486-noema-r14.md
  check: python3 plans/core/jobs/pdf_raise10_check.py changes plans/context/units/unit-13/RAISE10_b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486-noema-r14.md --source-sha b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486
    --unit-dir plans/context/units/unit-13 --standards plans/context/STANDARDS.draft.json --source-pdf plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG6/unit-13.pdf --neighbours "$(cat plans/job_instances/PDF-RAISE10-U13-noema-R14.files/neighbours.txt)"
    --source-consolidation plans/context/units/unit-13/consolidation_v1.json
- kind: hq_note
  path: plans/job_instances/PDF-RAISE10-U13-noema-R14.files/submit.md
  check: python3 plans/core/jobs/pdf_raise10_check.py note plans/job_instances/PDF-RAISE10-U13-noema-R14.files/submit.md --instance PDF-RAISE10-U13-noema-R14 --standards plans/context/STANDARDS.draft.json
    --source-consolidation plans/context/units/unit-13/consolidation_v1.json --new-consolidation plans/context/units/unit-13/consolidation-raise10-noema-r14.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-RAISE10-U13-noema-R14
type_version: 10
lifecycle: INVALIDATED
held_on: ''
objective: 'Test round R14 PDF-RAISE10 v10 (accept_output false): raise unit-13 V44 assembled PDF plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG6/unit-13.pdf (sha256 b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486,
  PatrickHand-only) honestly by >= min(pdf_raise_min 5, 79 - work) using consolidation plans/context/units/unit-13/consolidation_v1.json (work 66.0); fresh raw 73.7 (PDF-FRESH-CHECK-U13-ravi-R25 done 0.737)
  below 80; pre-stamp raise -- unit-13 has no HADI_FEEDBACK (RAISE10 runs before PDF-STAMP80), so every change cites a standard [STD:] or a pinned neighbour page [NB:]. Legibility bound to PDF-LEGIBILITY-U13-ravi-R26
  (both sides, same input). Story order note: U6 stamp still owed, this is a test round not approval. aspect: zero-done items first: audio 0/10, built-in-film 0/10, noema cross-check 0/5, timed description
  0.6/10; raise must move real done values, not polish finished items.'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG6/unit-13.pdf
  sha: 598316d0bdc5b5b4aaeed6a304379d51af31dd06
- path: plans/context/units/unit-13/consolidation_v1.json
  sha: 633c55cfa0929a8a1293bb88717202409458357a
- path: plans/context/STANDARDS.draft.json
  sha: 639904e5b24e71e594499f938ae8cc6baafe6cb3
- path: plans/job_instances/PDF-ASSEMBLE-U12-ravi-REG6/unit-12.pdf
  sha: b153be8a5bb31e4293dc57a47c01ea831274f164
- path: plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/unit-14.pdf
  sha: 9693b35ee03cdcdfd6adae2042784ba10024c963
- path: plans/job_instances/PDF-LEGIBILITY-U13-ravi-R26/checklist.json
  sha: a190c17cae2c2ab2178de0e0a412482c1f34043e
- path: plans/job_instances/PDF-LEGIBILITY-U13-ravi-R26.files/submit.md
  sha: af9f03e25968148deec7d724816f9cf4298f8a91
- path: plans/core/pdf/build_unit_pdf.py
  sha: 95321ae8eda7b82d2bbe1c548450dcebc22c7257
scope:
  video: section-zero
  unit: unit-13
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-RAISE10-U13-noema-R14.md
- plans/context/units/unit-13/unit-13-raise10-noema-r14.pdf
- plans/context/units/unit-13/consolidation-raise10-noema-r14.json
- plans/context/units/unit-13/RAISE10_b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486-noema-r14.md
- plans/context/units/unit-13/RAISE10_b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486-noema-r14.build.log
- plans/job_instances/PDF-RAISE10-U13-noema-R14.files/submit.md
target_paths: []
may_create_paths:
- plans/context/units/unit-13/unit-13-raise10-noema-r14.pdf
- plans/context/units/unit-13/consolidation-raise10-noema-r14.json
- plans/context/units/unit-13/RAISE10_b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486-noema-r14.md
- plans/context/units/unit-13/RAISE10_b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486-noema-r14.build.log
depends_on_instances:
- PDF-ASSEMBLE-U13-ravi-REG6
- PDF-LEGIBILITY-U13-ravi-R26
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
maker_run: ''
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
side: noema
run_kind: test
accept_output: false
priority: 13
lead_inbox: inbox_noema
minted_by: ravi
writer: Ravi
chain_makers:
- Context-1654
unit: unit-13
unit_dir: plans/context/units/unit-13
source_pdf: plans/job_instances/PDF-ASSEMBLE-U13-ravi-REG6/unit-13.pdf
source_sha: b217123b3ba105aae1543635113a3a37ccd4458bc2bf13f125662176a6415486
source_consolidation: plans/context/units/unit-13/consolidation_v1.json
source_consolidation_sha: 871dff505b85b7ea868ee8904be1f92bc54a93b5d59e381fdf3d54ec59f57bc0
new_pdf: unit-13-raise10-noema-r14.pdf
new_consolidation: consolidation-raise10-noema-r14.json
neighbours: unit-12=plans/job_instances/PDF-ASSEMBLE-U12-ravi-REG6/unit-12.pdf@7e2d151a287ab7cb3ab8abff5b23f65e21d27ac55ba6d529d0480e6048fa2310,unit-14=plans/job_instances/PDF-ASSEMBLE-U14-ravi-REG6/unit-14.pdf@33298f2da0710442671c44d558465532db4ad650206354c98e885d04529b2cf9
video_json: plans/context/STANDARDS.draft.json
video_json_sha: 639904e5b24e71e594499f938ae8cc6baafe6cb3
build_entry: plans/core/pdf/build_unit_pdf.py
legibility_instance: PDF-LEGIBILITY-U13-ravi-R26
legibility_checklist: plans/job_instances/PDF-LEGIBILITY-U13-ravi-R26/checklist.json
legibility_note: plans/job_instances/PDF-LEGIBILITY-U13-ravi-R26.files/submit.md
input_space: 'unit unit-13; whole V44 assembled PDF REG6 b217123b3ba1; aspect: zero-done items first'
hadi_exception: Hadi 2026-12-17 12:48 100 shared PDF-chain test jobs, distinct real input per round; 14:15 minting never stops; A-700 sprint 02:27 mint RAISE10 pairs (U6/U8 work at/past cap 79 infeasible,
  substituted clean U13/U14)
input_sha: 9e6ad0685563d8a9bcf352656e71eff56488cc72
skill_path: plans/job_types/_skills/PDF-RAISE10.skill.md
skill_sha: a3dd52eed574208ab8651d6d7681d9ba6b41aa48ba73e68e63dc58ea6a8cd6d9
critique:
- pass: 1
  by: ravi-mint0227
  at: '2026-12-18T07:39:49+00:00'
  verdict: fixed
  note: 'pass1 mint0227 two iterations: (a) fills checked inputs exist/sha pins match, pair source identical, targets disjoint/absent, priority set, legibility DONE pass fail_count 0 bound sha, work in
    [floor60,cap79), neighbours pinned, PDF focus; (b) first mint refused unsuffixed RAISE10 deliverable paths, fixed side-suffixed deliverables in all 6 fills before minting; mint_critique audit p0 clean
    all 6; A-700 U6/U8 substituted: consolidation work 81.35/82.5 at/past cap 79, RAISE10 infeasible (MINTGATE d), minted clean U13/U14 pairs instead, U10 as asked'
  side: ravi
  fixes:
  - deliverables RAISE10 file/build-log side-suffixed (pair collision C13, mirrors U11/U12 fills)
history:
- 2026-12-18T07:38:02+00:00 PLANNED->PENDING minted
- '2026-12-18T08:04:20+00:00 PENDING->INVALIDATED batch flaw C61/A-708: source consolidation id-less/unit-less, pdf_raise10_check cannot name items, round can only BLOCK; invalidated both copies, remint
  only on producer-made id+unit consolidation_v3 (r-2153)'
held_since: ''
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
