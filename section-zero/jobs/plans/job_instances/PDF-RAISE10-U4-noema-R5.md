---
type_id: PDF-RAISE10
title: Review-edit a unit PDF to raise its honest score by about 10
group: pdf
subgroup: pdf-80-path
version: 9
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
- Hadi's feedback files for the unit @sha (HADI_FEEDBACK_<time>.md, written by PDF-STAMP80)
- video standards{} @sha
- PDF-LEGIBILITY checklist + bound submit note for the source sha (verdict pass, fail_count 0; PDF-LEGIBILITY)
output: a new PDF version and a new consolidation version (source files untouched) whose work score rose by at least pdf_raise_min, with RAISE10_<source_sha>.md listing at most pdf_raise_max_changes change
  lines, each naming the consolidation item it changes and a citation that resolves to a real standard id, Hadi feedback file or neighbour page
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: 'PDF-FRESH-CHECK on the new sha by a different worker who sees neither the previous score, the target, nor RAISE10_d48f5defee64a2debcb4e1f0bfaaaeff51c85f59-noema-r5.md; the lead compares fresh scores
  afterwards (the honest rise). Rendered-diff magnitude/coverage and the unstamped cap are proved by pdf_raise10_check score; panels without a visual are judged by that fresh check (reviewer-only). Change-line
  text meaning and build-log command arguments are reviewer-only residuals: the log is self-reported (exact command/new_pdf_sha shape and sha binding proved, arguments not proved), and gibberish change
  text is judged by the fresh check/reviewer. Reader pinning: the reviewer runs pdf_raise10_check.py readers on the reader scripts this chain feeds (pdf_fresh_check.py, pdf_checks.py, stamp_check.py, composite_check.py);
  known globbing readers pdfscore.py and pdf_fresh_check.py are bound to plan job H-PDF-READER-PIN and are not this instance''s defect.'
film_or_system: film
skills_to_load: []
standards_groups:
- transcript
- visual
- structure
instance_fill:
- scope.unit
- source=[<source_pdf> @<source_sha>, <source_consolidation> @<source_consolidation_sha>, <unit_dir>/HADI_FEEDBACK_*.md @sha (non-empty), prev/next neighbour PDFs @sha pinned as neighbours=<prev_dir>=<prev_pdf>@<prev_sha>,<next_dir>=<next_pdf>@<next_sha>,
  <video_json> @sha, <legibility_checklist> @sha, <legibility_note> @sha (PDF-LEGIBILITY of the source sha)]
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
  path: plans/hq/inbox_noema/PDF-LEGIBILITY-U4-noema-CAL2-submit.md
  check: python3 -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/checklist.json')); n=open('plans/hq/inbox_noema/PDF-LEGIBILITY-U4-noema-CAL2-submit.md').read();
    panels=c.get('panels') or []; f=sum(1 for p in panels if p.get('verdict')=='fail'); pairs=re.findall(r'^(instance|fail_count|verdict):\s*(\S+)\s*$',n,re.M); m=dict(pairs); ok=(c.get('pdf_sha')=='d48f5defee64a2debcb4e1f0bfaaaeff51c85f59'
    and len(panels)>0 and f==0 and all(p.get('verdict')=='pass' for p in panels) and len(pairs)==3 and m.get('instance')=='PDF-LEGIBILITY-U4-noema-CAL2' and m.get('fail_count')=='0' and m.get('verdict')=='pass');
    sys.exit(0 if ok else 1)"
- kind: gate
  path: plans/job_instances/PDF-RAISE10-U4-noema-R5.md
  check: python3 plans/core/jobs/pdf_raise10_check.py maker plans/job_instances/PDF-RAISE10-U4-noema-R5.md --instances-dir plans/job_instances --source-pdf plans/shared/approved_units/unit-04.pdf
- kind: file
  path: plans/context/units/unit-04/unit-04-raise10-noema-r5.pdf
  check: python3 plans/core/jobs/pdf_raise10_check.py score --unit-dir plans/context/units/unit-04 --source-pdf plans/shared/approved_units/unit-04.pdf --source-sha d48f5defee64a2debcb4e1f0bfaaaeff51c85f59
    --source-consolidation plans/context/units/unit-04/consolidation_v7.json --source-consolidation-sha 6111fa1203b47559805b9b08a858ba67eb439d46 --new-pdf plans/context/units/unit-04/unit-04-raise10-noema-r5.pdf
    --new-consolidation plans/context/units/unit-04/consolidation-raise10-noema-r5.json --build-log plans/context/units/unit-04/RAISE10_d48f5defee64a2debcb4e1f0bfaaaeff51c85f59-noema-r5.build.log --raise-file plans/context/units/unit-04/RAISE10_d48f5defee64a2debcb4e1f0bfaaaeff51c85f59-noema-r5.md
    --standards plans/context/STANDARDS.draft.json --build-entry MISSING-pdf_build_entries-placeholder-in-STANDARDS.draft.json
- kind: file
  path: plans/context/units/unit-04/RAISE10_d48f5defee64a2debcb4e1f0bfaaaeff51c85f59-noema-r5.md
  check: python3 plans/core/jobs/pdf_raise10_check.py changes plans/context/units/unit-04/RAISE10_d48f5defee64a2debcb4e1f0bfaaaeff51c85f59-noema-r5.md --source-sha d48f5defee64a2debcb4e1f0bfaaaeff51c85f59 --unit-dir
    plans/context/units/unit-04 --standards plans/context/STANDARDS.draft.json --source-pdf plans/shared/approved_units/unit-04.pdf --neighbours unit-03=plans/shared/approved_units/unit-03.pdf@60212239919494076fbb80938edaed2067b3a2f6,unit-05=plans/shared/approved_units/unit-05.pdf@312ff4020729fc0b5d85800bd52da3d61f2af7c2
    --source-consolidation plans/context/units/unit-04/consolidation_v7.json
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-RAISE10-U4-noema-R5-submit.md
  check: python3 plans/core/jobs/pdf_raise10_check.py note plans/hq/inbox_noema/PDF-RAISE10-U4-noema-R5-submit.md --instance PDF-RAISE10-U4-noema-R5 --standards plans/context/STANDARDS.draft.json --source-consolidation
    plans/context/units/unit-04/consolidation_v7.json --new-consolidation plans/context/units/unit-04/consolidation-raise10-noema-r5.json
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-RAISE10-U4-noema-R5
type_version: 9
lifecycle: HELD
held_on: 'reservoir round R5 held until ready_when met on one sha: PDF-LEGIBILITY DONE pass (fail_count 0) for the source sha (pinned legibility PDF-LEGIBILITY-U4-noema-CAL2; replace MISSING/stale pins
  at consumption), pdfscore label held<=79 with score >= pdf_raise_floor and below the unstamped cap, chain_makers filled from the producing instances'' maker_run (empty at authoring, as in R1/R2), build_entry
  resolved from STANDARDS pdf_build_entries (placeholder at authoring, as in R1/R2), and no PDF-STAMP80 DONE on this sha. Approved-unit dry-run: unit-04 is already approved 100, so this round is judged
  only as a template dry-run (accept_output false, output never accepted); at consumption the lead re-pins source_pdf/source_sha/consolidation/feedback to the newest held<=79 sha for a unit with HADI_FEEDBACK
  (U1-U6 only) if the approved sha cannot satisfy ready_when, keeping this unit slot or swapping to another U1-U6 unit not used by the previous round. source_sha is pinned in git-blob form copying R1/R2;
  if the legibility checklist pdf_sha is sha256 form at consumption, re-pin source_sha/RAISE10_<source_sha> targets to that form in the same refill.'
objective: 'Test round R5 PDF-RAISE10 v9 (accept_output false): raise unit-04 PDF plans/shared/approved_units/unit-04.pdf (blob d48f5defee64a2debcb4e1f0bfaaaeff51c85f59) toward stamp-ready by >=10, applying
  Hadi feedback plans/context/units/unit-04/HADI_FEEDBACK_PDF-FINAL100-U04-ravi-ADOPT.md as an approved-unit dry-run (output never accepted into production). Reservoir fill authored ahead under Hadi 2026-12-17
  01:46 mint-all reservoir; HELD until ready_when met; owed work named in held_on, never faked CLAIMABLE.'
source:
- path: plans/shared/approved_units/unit-04.pdf
  sha: d48f5defee64a2debcb4e1f0bfaaaeff51c85f59
- path: plans/context/units/unit-04/consolidation_v7.json
  sha: 6111fa1203b47559805b9b08a858ba67eb439d46
- path: plans/context/units/unit-04/HADI_FEEDBACK_PDF-FINAL100-U04-ravi-ADOPT.md
  sha: ab4c363e78a56f6d1c900d8c4b5acd44016e49e2
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-04
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/PDF-RAISE10-U4-noema-R5.md
- plans/job_instances/PDF-LEGIBILITY-U4-noema-CAL2/checklist.json
- plans/hq/inbox_noema/PDF-LEGIBILITY-U4-noema-CAL2-submit.md
- plans/context/units/unit-04/unit-04-raise10-noema-r5.pdf
- plans/context/units/unit-04/consolidation-raise10-noema-r5.json
- plans/context/units/unit-04/RAISE10_d48f5defee64a2debcb4e1f0bfaaaeff51c85f59-noema-r5.md
- plans/context/units/unit-04/RAISE10_d48f5defee64a2debcb4e1f0bfaaaeff51c85f59-noema-r5.build.log
- plans/hq/inbox_noema/PDF-RAISE10-U4-noema-R5-submit.md
target_paths: []
may_create_paths:
- plans/context/units/unit-04/unit-04-raise10-noema-r5.pdf
- plans/context/units/unit-04/consolidation-raise10-noema-r5.json
- plans/context/units/unit-04/RAISE10_d48f5defee64a2debcb4e1f0bfaaaeff51c85f59-noema-r5.md
- plans/context/units/unit-04/RAISE10_d48f5defee64a2debcb4e1f0bfaaaeff51c85f59-noema-r5.build.log
depends_on_instances:
- PDF-FINAL100-U04-ravi-ADOPT
- PDF-LEGIBILITY-U4-noema-CAL2
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
maker_run: ''
held_since: '2026-12-17T07:59:21+00:00'
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
side: noema
run_kind: test
accept_output: false
priority: 18
hadi_exception: Hadi 2026-12-17 01:46 mint-all reservoir (D67) + 02:15 'Create a reservoir of the minted jobs so that they get picked up'
writer: Ravi
lead_inbox: inbox_noema
input_space: unit unit-04; whole approved PDF; objective raise toward stamp-ready by >=10 from Hadi feedback; upstream producer PDF + LEGIBILITY consumed
chain_makers: []
input_sha: 8e32d4863813dfdf0a3951b60588f45f322f9553
critique:
- pass: 1
  by: TestB
  at: '2026-12-17T10:36:07+00:00'
  verdict: flagged
  note: 'TestB 0534 pass1: audit HELD p0 C13 paired copy PDF-RAISE10-U4-ravi-R5 shares target/may_create RAISE10_d48f5defee64a2debcb4e1f0bfaaaeff51c85f59-noema-r5.md+.build.log (per-side pdf/consolidation named, report/log not; second run overwrites first, checks bind same raise file). Pins 4/4 git-blob match both copies, same input_sha 8e32d486, type_version 9=type v9, objective R5 exact, HELD exact; noema legibility CAL2 CANCELLED named in held_on re-pin, ravi CAL2 DONE. Fix mint-side side-name report+log both copies then re-critique; covered A-294 (RAISE10 U2/U3/U4/U5).'
  side: ravi
- pass: 2
  by: approve1
  at: '2026-12-17T18:13:54+00:00'
  verdict: flagged
  note: 'pass2 Noema approve1 flagged: audit C2 depends_on LEGIBILITY CAL copy CANCELLED (input can never arrive, remint on live producer) + C17 target_files names foreign LEGIBILITY CAL instance; source pins blob-match fresh tree, C1/C7 sparse artifacts verified false; owner Ravi mint side fix both copies then pass3'
  side: noema
minted_by: ravi
held_count: 1
history:
- 2026-12-17T07:59:21+00:00 PLANNED->HELD minted
---

# PDF-RAISE10 — Review-edit a unit PDF to raise its honest score by about 10

## 1. Start
Take one unit PDF up one honest step. Check the whole context first (standards, Hadi's notes, both neighbours), choose the few changes worth the most points, make them in a new PDF version and a new consolidation version, never edit the source files and never rebuild an unchanged sha. A raise supersedes: the new version is the current one, never a parallel copy or an A/B variant (the PDF does not fork). Every reader of this chain takes the current PDF and consolidation by the path@sha its instance source pins (minted from UNIT_PDF_STATUS / this instance's target_files), never by listing the unit dir for the newest file (AB_MODEL F6).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. pdfscore.py <unit> for the source sha (what costs points)
2. Hadi's feedback files for this unit at the source sha, newest first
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
Trailers: `Job-Type: PDF-RAISE10@v9` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Score did not rise on fresh check: REJECTED; the redo starts from the fresh-check findings, not from this edit list.
- A standard pdf_raise_min / pdf_raise_max_changes / pdf_raise_floor missing: STOP, HELD with held_on naming the standard key.
- A standard pdf_build_entries missing or the pinned build_entry outside it: STOP, HELD with held_on naming the standard key / entry.
- A reader found globbing PDF versions: not this raise's failure; it is H-PDF-READER-PIN (HARDENING.md) until that reader takes the pinned path@sha.
- Legibility verdict fail on the source sha: do not claim (HELD, held_on naming the legibility_note); the fail routes by the checklist fix_type to its fix job, and a raise is minted only on the fixed PDF's new sha with its own PDF-LEGIBILITY pass.
