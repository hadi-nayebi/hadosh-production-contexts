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
review_method: 'PDF-FRESH-CHECK on the new sha by a different worker who sees neither the previous score, the target, nor RAISE10_03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1-ravi-r8.md;
  the lead compares fresh scores afterwards (the honest rise). Rendered-diff magnitude/coverage and the unstamped cap are proved by pdf_raise10_check score; panels without a visual are judged by that fresh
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
  path: plans/job_instances/PDF-LEGIBILITY-U10-ravi-R15.files/submit.md
  check: python3 -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U10-ravi-R15/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U10-ravi-R15.files/submit.md').read();
    panels=c.get('panels') or []; f=sum(1 for p in panels if p.get('verdict')=='fail'); pairs=re.findall(r'^(instance|fail_count|verdict):\s*(\S+)\s*$',n,re.M); m=dict(pairs); ok=(c.get('pdf_sha')=='03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1'
    and len(panels)>0 and f==0 and all(p.get('verdict')=='pass' for p in panels) and len(pairs)==3 and m.get('instance')=='PDF-LEGIBILITY-U10-ravi-R15' and m.get('fail_count')=='0' and m.get('verdict')=='pass');
    sys.exit(0 if ok else 1)"
- kind: gate
  path: plans/job_instances/PDF-RAISE10-U10-ravi-R8.md
  check: python3 plans/core/jobs/pdf_raise10_check.py maker plans/job_instances/PDF-RAISE10-U10-ravi-R8.md --instances-dir plans/job_instances --source-pdf plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG5/unit-10.pdf
- kind: file
  path: plans/context/units/unit-10/unit-10-raise10-ravi-r8.pdf
  check: python3 plans/core/jobs/pdf_raise10_check.py score --unit-dir plans/context/units/unit-10 --source-pdf plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG5/unit-10.pdf --source-sha 03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1
    --source-consolidation plans/context/units/unit-10/consolidation_v2.json --source-consolidation-sha 2a96756f7cd33428dcc4f1084d0e0160664e89fe0b5b4581ad7b052d0b71760d --new-pdf plans/context/units/unit-10/unit-10-raise10-ravi-r8.pdf
    --new-consolidation plans/context/units/unit-10/consolidation-raise10-ravi-r8.json --build-log plans/context/units/unit-10/RAISE10_03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1-ravi-r8.build.log
    --raise-file plans/context/units/unit-10/RAISE10_03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1-ravi-r8.md --standards plans/context/STANDARDS.draft.json --build-entry plans/core/pdf/build_unit_pdf.py
- kind: file
  path: plans/context/units/unit-10/RAISE10_03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1-ravi-r8.md
  check: python3 plans/core/jobs/pdf_raise10_check.py changes plans/context/units/unit-10/RAISE10_03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1-ravi-r8.md --source-sha 03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1
    --unit-dir plans/context/units/unit-10 --standards plans/context/STANDARDS.draft.json --source-pdf plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG5/unit-10.pdf --neighbours "$(cat plans/job_instances/PDF-RAISE10-U10-ravi-R8.files/neighbours.txt)"
    --source-consolidation plans/context/units/unit-10/consolidation_v2.json
- kind: hq_note
  path: plans/job_instances/PDF-RAISE10-U10-ravi-R8.files/submit.md
  check: python3 plans/core/jobs/pdf_raise10_check.py note plans/job_instances/PDF-RAISE10-U10-ravi-R8.files/submit.md --instance PDF-RAISE10-U10-ravi-R8 --standards plans/context/STANDARDS.draft.json --source-consolidation
    plans/context/units/unit-10/consolidation_v2.json --new-consolidation plans/context/units/unit-10/consolidation-raise10-ravi-r8.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-RAISE10-U10-ravi-R8
type_version: 10
lifecycle: DONE
held_on: ''
objective: 'Test round R8 PDF-RAISE10 v10 (accept_output false): raise unit-10 V44 assembled PDF plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG5/unit-10.pdf (sha256 03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1,
  PatrickHand-only) honestly by >= min(pdf_raise_min 5, 79 - work) using consolidation plans/context/units/unit-10/consolidation_v2.json (work 61.75); pre-stamp raise -- unit-10 has no HADI_FEEDBACK (RAISE10
  runs before PDF-STAMP80, RAISEFB v10), so every change cites a standard [STD:] or a pinned neighbour page [NB:]. Legibility bound to PDF-LEGIBILITY-U10-ravi-R15 (both sides, same input). aspect: the widest
  gap first -- item clock (weight 10, done 0.3) and the comic/frames items; floor-edge unit (work 61.75 vs pdf_raise_floor 60), so a real rise must come from the biggest-headroom items, not polish.'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG5/unit-10.pdf
  sha: 62f31bf42d5dd50264cf358bec4a527e186043ce
- path: plans/context/units/unit-10/consolidation_v2.json
  sha: c2d2f2008e07d13dcfb9275713a0077ae348523d
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
- path: plans/job_instances/PDF-ASSEMBLE-U9-ravi-REG5/unit-09.pdf
  sha: 532b15c817223a8fe9574a85af746f0e0f8e8d89
- path: plans/job_instances/PDF-ASSEMBLE-U11-ravi-REG4/unit-11.pdf
  sha: 531fa70c28fe9de89ac293600ec2c4e5e0e050fe
- path: plans/job_instances/PDF-LEGIBILITY-U10-ravi-R15/checklist.json
  sha: 78eedf160bbd289351ef1f21f8867af471fcfcde
- path: plans/job_instances/PDF-LEGIBILITY-U10-ravi-R15.files/submit.md
  sha: 5eaed9f892debee9c8c2f1887430ee4eb02c6736
- path: plans/core/pdf/build_unit_pdf.py
  sha: 95321ae8eda7b82d2bbe1c548450dcebc22c7257
scope:
  video: section-zero
  unit: unit-10
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-RAISE10-U10-ravi-R8.md
- plans/context/units/unit-10/unit-10-raise10-ravi-r8.pdf
- plans/context/units/unit-10/consolidation-raise10-ravi-r8.json
- plans/context/units/unit-10/RAISE10_03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1-ravi-r8.md
- plans/context/units/unit-10/RAISE10_03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1-ravi-r8.build.log
- plans/job_instances/PDF-RAISE10-U10-ravi-R8.files/submit.md
target_paths: []
may_create_paths:
- plans/context/units/unit-10/unit-10-raise10-ravi-r8.pdf
- plans/context/units/unit-10/consolidation-raise10-ravi-r8.json
- plans/context/units/unit-10/RAISE10_03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1-ravi-r8.md
- plans/context/units/unit-10/RAISE10_03c271a4fb3ee1121e2f55d927fe1430ce69d5c2bdecf5ba39326830d95cbef1-ravi-r8.build.log
depends_on_instances:
- PDF-ASSEMBLE-U10-ravi-REG5
- PDF-LEGIBILITY-U10-ravi-R15
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Teamwork-W101640
claimed_at: '2026-12-17T21:39:04+00:00'
maker_run: ''
held_since: '2026-12-17T18:52:21+00:00'
held_minutes: 0
done_at: '2026-12-17T21:57:44+00:00'
own_minutes: 18.7
attempts: 0
run_kind: test
side: ravi
accept_output: false
lead_inbox: inbox_ravi
writer: Ravi
minted_by: ravi
priority: 28
input_space: 'unit unit-10; whole V44 assembled PDF; aspect: the widest gap first'
hadi_exception: Hadi 2026-12-17 13:24 'every thing has an input toward RAISE10 ... you can use the finished jobs finished PDFs as input'
chain_makers:
- Production-0436
input_sha: 405e0a9e2042dd16ff70afe58afac43e8e329d73
critique:
- pass: 1
  by: ravi
  at: '2026-12-17T18:51:08+00:00'
  verdict: fixed
  note: 'pass1: mint_input_gate OK (gate d work/headroom ok, RAISEFB no-feedback pre-stamp), source=V44 ASSEMBLE ravi PDF + newest consolidation, neighbours pinned sha256, legibility bound, chain_makers=ASSEMBLE
    maker; re-audit clean'
  side: ravi
  fixes:
  - C13 shared RAISE10_<sha>.md/.build.log outputs across paired copies -> side-suffixed -ravi-r8 (R5 precedent, A-294)
- pass: 2
  by: noema-pipeline-next1614
  at: '2026-12-17T21:17:22+00:00'
  verdict: clean
  note: 'pass2 noema approve: pair identical input_sha 405e0a9e, deps ASSEMBLE-U10-ravi-REG5 + LEGIBILITY-U10 R15 DONE verified targeted, targets side-suffixed disjoint, pass1 fixed ravi; readiness PENDING->CLAIMABLE
    inputs ready'
  side: noema
history:
- 2026-12-17T18:49:52+00:00 PLANNED->PENDING minted
- 2026-12-17T18:52:21+00:00 PENDING->HELD waiting PDF-LEGIBILITY-U10-ravi-R15
- '2026-12-17T21:02:50+00:00 HELD->PENDING released W3: deps PDF-ASSEMBLE-U10-ravi-REG5 + PDF-LEGIBILITY-U10-ravi-R15 DONE in fresh git 8f8dfedb; critique pass1 preserved, pass2 owed'
- 2026-12-17T21:39:04+00:00 CLAIMABLE->CLAIMED by Teamwork-W101640
- 2026-12-17T21:57:44+00:00 CLAIMED->RUNNING
- 2026-12-17T21:57:44+00:00 RUNNING->SUBMITTED output plans/context/units/unit-10/unit-10-raise10-ravi-r8.pdf
- 2026-12-17T22:11:12+00:00 SUBMITTED->DONE cross-review yes noema-pipeline-next1712 sample5 0 wrong
held_count: 1
skill_path: plans/job_types/_skills/PDF-RAISE10.skill.md
skill_sha: a3dd52eed574208ab8651d6d7681d9ba6b41aa48ba73e68e63dc58ea6a8cd6d9
kill_at: '2026-12-17T21:59:04+00:00'
step_stamps_missing: true
seal_output: plans/context/units/unit-10/unit-10-raise10-ravi-r8.pdf
review:
  by: noema-pipeline-next1712
  verdict: 'yes'
  evidence: 'cross-review noema sample5 0 wrong: new PDF in git oid 2f1daf08 2397546B sha256 922c5088 matches build log, 8 pages sole embedded subset PatrickHand-Regular; source PDF sha256 03c271a4 and all 8 source pins exact at head, deps ASSEMBLE-U10-ravi-REG5 + LEGIBILITY-U10-ravi-R15 DONE, legibility checklist 22/22 pass fail_count 0 bound to source sha; consolidation rises only description 0.8->0.95 clock 0.3->0.7 frames 0.75->0.85 = score_rise 7.75 submit-bound, fresh_check/approval unchanged; raise file 4 change lines citations T2/S2/V5/S10 and page1 blind cover + page2 beat/movement + page3 est clock + page4 NEW VISUAL source footers verified in PDF text; maker Teamwork-W101640 distinct from chain maker Production-0436; verdict yes'
  at: '2026-12-17T22:11:12+00:00'
reviewed_at: '2026-12-17T22:11:12+00:00'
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

## BACKLOG W10 claim note (2026-12-17 16:40 EST)
Claimed through the picker only (`lane_wake.py --lane Teamwork --worker Teamwork-W101640 --side ravi --claim`) for the Teamwork lane wakeup: this instance is yours, claimed_by Teamwork-W101640, kill_at in front matter. Run THIS instance next wake — do not re-claim it and do not pick a second job until it seals or kill_at reclaims it; the type body above + front matter are the full instruction (picker injection was printed at claim). Seal/submit through the normal engine path for this type.
