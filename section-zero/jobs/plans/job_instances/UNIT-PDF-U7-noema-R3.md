---
type_id: UNIT-PDF
title: Grow one unit's storyboard PDF from locked transcript to Hadi's 100
group: pdf
subgroup: composite
version: 10
status: draft-for-review
kind: composite
children:
- PDF-SEGMENT
- PDF-SEG-CONTEXT
- PDF-SEG-DRAFT
- PDF-PANEL-IMAGE
- PDF-SEG-IMAGE
- PDF-ASSEMBLE
- PDF-LEGIBILITY
- PDF-RAISE10
- PDF-FRESH-CHECK
- PDF-STAMP80
- PDF-APPLY
- PDF-FINAL100
owner: lane
default_lane: lead
side_chats:
- lead
filter_tags:
- pdf
- composite
- unit
- transcript-ready
ready_when: 'depends_on TX-AMEND instance DONE at source sha recording the transcript lock (or the lock predates the catalog: TRANSCRIPT_LOCKED.md pinned in source at sha); drafting never waits on another
  unit; neighbour PDFs pinned in source at sha'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: transcript unlocked; another UNIT-PDF for this unit already open or DONE (composite_check.py one-open at claim and re-proved at close; CANCELLED/INVALIDATED predecessor allowed as redo)
inputs:
- unit TRANSCRIPT_LOCKED.md @sha (transcript_sha)
- video standards{} (transcript, visual, structure)
- neighbour units' newest PDFs @sha (carry-in/out context, pinned)
- <unit_dir>/segments.json (PDF-SEGMENT child; its segment count is the expected scene count — one scene per segment — read at close, never guessed at mint)
output: 'the unit''s PDF at Hadi''s 100 bound by final_pdf_sha256 in UNIT_PDF_STATUS.md, its consolidation file and fresh checks, the final PDF text layer carrying one `scene: <scene_id>` line per segment
  (scene count = segments.json segment count, bytes hashing to final_pdf_sha256) for UNIT-JSON, all twelve child instances DONE'
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: 'non-maker re-runs composite_check.py children/status/pdf-final/one-open: named parent instance proved (exists once, type UNIT-PDF, this unit, non-terminal, no variant keys), exactly the
  twelve types DONE with unique child instance_ids in this unit, each source pinning TRANSCRIPT_LOCKED.md at the exact @transcript_sha, status strict-format matching instances (rows equal child set, single
  exact headers, no decorated/FAILED lines), pdfscore strict-JSON (duplicate keys refused) bound to this unit at integral score 100 label approved (or stamped + fresh PASS on the same PDF) with pdf_sha256
  equal to the status final_pdf_sha256, no second open-or-DONE parent under any type/unit spelling (zero-width, fullwidth, dash/dot folded), note strict exact key set, and pdf_checks.py scene-lines --expect-count-from
  plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json --expect-ids-from plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json --status plans/job_instances/UNIT-PDF-U7-noema-R3/UNIT_PDF_STATUS.md
  passes on the final pack PDF (decorated/list/negated scene lines and decorated status sha refused, segments unit bound to status unit)'
film_or_system: film
skills_to_load: []
standards_groups:
- transcript
- visual
- structure
instance_fill:
- scope.unit
- source=[TRANSCRIPT_LOCKED.md @<transcript_sha>, neighbour PDFs @<sha>] (each entry ends in its @sha pin, optional (TYPE) producer tag; prose @tokens and hyphen/dot-suffixed refs are refused)
- target_files=[<unit_dir>/UNIT_PDF_STATUS.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]
- resolve={unit, unit_dir, lead_inbox, transcript_sha, pack_file_name = unit-<NN>.pdf with NN the zero-padded two-digit unit number (unit-07.pdf), final_pdf = plans/shared/approved_units/<pack_file_name>
  (the PDF-FINAL100 pack_pdf, same derivation), segments = <unit_dir>/segments.json}
info_flow: transcript->PDF
compartment: unit
deliverables:
- kind: file
  path: plans/job_instances/UNIT-PDF-U7-noema-R3/UNIT_PDF_STATUS.md
  check: python3 plans/core/jobs/composite_check.py children --instance UNIT-PDF-U7-noema-R3 --unit unit-07 --source-sha b7665d70ee2bad3d31558c253ffbe3f121569a40 --expect-types PDF-SEGMENT,PDF-SEG-CONTEXT,PDF-SEG-DRAFT,PDF-PANEL-IMAGE,PDF-SEG-IMAGE,PDF-ASSEMBLE,PDF-LEGIBILITY,PDF-RAISE10,PDF-FRESH-CHECK,PDF-STAMP80,PDF-APPLY,PDF-FINAL100
- kind: file
  path: plans/job_instances/UNIT-PDF-U7-noema-R3/UNIT_PDF_STATUS.md
  check: bash -c "python3 plans/context/pdfscore.py unit-07 | python3 plans/core/jobs/composite_check.py pdf-final --unit unit-07 --status plans/job_instances/UNIT-PDF-U7-noema-R3/UNIT_PDF_STATUS.md"
- kind: file
  path: plans/job_instances/UNIT-PDF-U7-noema-R3/UNIT_PDF_STATUS.md
  check: python3 plans/core/jobs/composite_check.py status --instance UNIT-PDF-U7-noema-R3 --unit unit-07 --status plans/job_instances/UNIT-PDF-U7-noema-R3/UNIT_PDF_STATUS.md
- kind: hq_note
  path: plans/hq/inbox_noema/UNIT-PDF-U7-noema-R3-submit.md
  check: python3 plans/core/jobs/composite_check.py note --note plans/hq/inbox_noema/UNIT-PDF-U7-noema-R3-submit.md --unit unit-07 --children 12/12 --status plans/job_instances/UNIT-PDF-U7-noema-R3/UNIT_PDF_STATUS.md
- kind: file
  path: plans/job_instances/UNIT-PDF-U7-noema-R3.md
  check: python3 plans/core/jobs/composite_check.py one-open --type UNIT-PDF --unit unit-07 --instance UNIT-PDF-U7-noema-R3
- kind: file
  path: plans/shared/approved_units/unit-07.pdf
  check: python3 plans/core/jobs/pdf_checks.py scene-lines plans/shared/approved_units/unit-07.pdf --expect-count-from plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json --expect-ids-from plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
    --status plans/job_instances/UNIT-PDF-U7-noema-R3/UNIT_PDF_STATUS.md
  input: true
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: UNIT-PDF-U7-noema-R3
type_version: 10
lifecycle: ESCALATED
held_on: PDF-ASSEMBLE-U7-pool-PROD
objective: 'UNIT-PDF v10 composite graduation round 3 (0/5), noema side, same input both sides: grow unit-07 storyboard PDF from locked transcript to Hadi 100; transcript lock predates catalog (TRANSCRIPT_LOCKED.md
  pinned at blob sha), neighbours: unit-06 assembled REG3, unit-08 assembled R5. depends_on names live/DONE representative child-chain instances for the graduated PDF chain; composite close still requires
  exactly the twelve child types DONE in unit-07 (parent mints missing children with OPS-INSTANCE-CREATE per type steps, never draws/scores itself). Held/missing downstream children: no PDF-ASSEMBLE/PDF-LEGIBILITY/PDF-RAISE10/PDF-FRESH-CHECK/PDF-APPLY
  U7 instance in tree (ASSEMBLE depends on the reservoir PDF-ASSEMBLE-U7-pool-PROD fill in this file); PDF-STAMP80-U7 HELD, PDF-FINAL100-U7 ESCALATED, not depended on. accept_output false (test round, no
  star until both sides DONE and cross-reviewed). KNOWN COLLISION by type design: both sides target plans/job_instances/UNIT-PDF-U7-noema-R3/UNIT_PDF_STATUS.md and composite_check one-open refuses a second
  open-or-DONE UNIT-PDF for unit-07, so only one side can claim/close per unit; the mirror fill is reservoir/evidence, lead must cancel or repoint the loser, never force both. unit_dir resolves to the DONE
  segment instance dir plans/job_instances/PDF-SEGMENT-U7-ravi-R4 because deliverable checks read <unit_dir>/segments.json verbatim and no plans/context/units/unit-07/segments.json exists in tree; status
  target therefore lives in that segment instance dir.'
source:
- plans/context/units/unit-07/TRANSCRIPT_LOCKED.md @b7665d70ee2bad3d31558c253ffbe3f121569a40
- plans/job_instances/PDF-ASSEMBLE-U6-ravi-REG3/unit-06.pdf @5bad382d0cfdd6bb2883159290b22fd75bb83527
- plans/job_instances/PDF-ASSEMBLE-U8-ravi-R5/unit-08.pdf @a87d15c10ea9841b6bec4288cc42ce578bb1c500
scope:
  video: section-zero
  unit: unit-07
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/UNIT-PDF-U7-noema-R3/UNIT_PDF_STATUS.md
- plans/hq/inbox_noema/UNIT-PDF-U7-noema-R3-submit.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-SEGMENT-U7-ravi-R4
- PDF-SEG-CONTEXT-U7S2-ravi-PROD
- PDF-SEG-DRAFT-U7S2-ravi-PROD
- PDF-PANEL-IMAGE-U7S1P1-ravi-R2
- PDF-SEG-IMAGE-U7S1-ravi-R1-R
- PDF-ASSEMBLE-U7-pool-PROD
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
maker_run: ''
held_since: '2026-12-17T21:08:05+00:00'
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
side: noema
run_kind: test
priority: 18
lead_inbox: inbox_noema
accept_output: false
unit: unit-07
unit_dir: plans/job_instances/PDF-SEGMENT-U7-ravi-R4
transcript: plans/context/units/unit-07/TRANSCRIPT_LOCKED.md
transcript_sha: b7665d70ee2bad3d31558c253ffbe3f121569a40
video_json: plans/context/STANDARDS.draft.json
pack_file_name: unit-07.pdf
final_pdf: plans/shared/approved_units/unit-07.pdf
segments: plans/job_instances/PDF-SEGMENT-U7-ravi-R4/segments.json
hadi_exception: Hadi 2026-12-17 01:46 mint-all reservoir
input_sha: 1875710435b66c935a7532b7a2aa94cfe3cfd0bd
critique:
- pass: 1
  by: noema-pipeline-next1602
  side: noema
  verdict: clean
  note: 'remint from scratch after delete of flawed R2 pair A-433: side-named UNIT_PDF_STATUS target disjoint per copy, identical input_sha both sides, depends unchanged; pass2 owed ravi'
- pass: 2
  by: ravi-sprint-1610
  at: '2026-12-17T21:14:01+00:00'
  verdict: clean
  note: 'pass2: identical input_sha both copies, side-named status targets disjoint, depends exact; held on PDF-ASSEMBLE-U7-pool-PROD is the stop, not approval'
  side: ravi
minted_by: noema
history:
- 2026-12-17T21:06:30.706800+00:00 PLANNED->PENDING reminted R3 after R2 delete A-433
- 2026-12-17T21:08:05+00:00 PENDING->HELD waiting PDF-ASSEMBLE-U7-pool-PROD
- '2026-12-17T21:10:40+00:00 HELD->ESCALATED producer held twice: PDF-ASSEMBLE-U7-pool-PROD'
held_count: 1
chain_strikes: 2
---

# UNIT-PDF — Grow one unit's storyboard PDF from locked transcript to Hadi's 100

## 1. Start
The parent of one unit's PDF line. Its own work is only minting the children in dependency order (all at once when the transcript locks), one batched close visit, and closing when the final is stamped. It never draws, writes panels or scores. Drafting runs in parallel across units; only Hadi's stamps follow story order. Own minutes: claim 1 + mint 5 + status 2 + one batched close visit 1 + seal 1 = 10.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. plans/job_types/LIFECYCLE_PROPOSAL.md (children, composite close rule)
2. the unit's TRANSCRIPT_LOCKED.md at transcript_sha (standard T1: locked, changes only as alternates)
3. the video's standards{} groups transcript/visual/structure (V2 real 3D, V8 image size; S1 decisions in JSON/assets, S2 audio-only stored time)
4. neighbour units' newest PDFs pinned @sha in source (carry-in/out); story order applies only at PDF-STAMP80
5. claim-time: composite_check.py one-open --type UNIT-PDF --unit <unit> --instance <instance_id> must exit 0 (refuses a second open OR DONE parent for this unit)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Mint the twelve children with OPS-INSTANCE-CREATE in dependency order, each scope.unit this unit and source pinning transcript_sha; then verify the minted set with composite_check.py children --stage mint (same args as deliverable 1) (5 min).
3. Write UNIT_PDF_STATUS.md: header unit + final_pdf_sha256 placeholder, one '- <child_id> <TYPE> <LIFECYCLE>' line per child (2 min).
4. Wait HELD (excluded from the kill clock) with NO per-child visits; one batched close visit when PDF-FINAL100 is DONE: refresh every status lifecycle line, write the real final_pdf_sha256, run all six deliverable checks (including pdf_checks.py scene-lines <final_pdf> --expect-count-from <unit_dir>/segments.json --expect-ids-from <unit_dir>/segments.json --status <unit_dir>/UNIT_PDF_STATUS.md, which binds scene count to the segment plan and the PDF bytes to final_pdf_sha256), close (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- named parent proved live UNIT-PDF for this unit; exactly the twelve expected types DONE with unique child instance_ids, no case-variant/decorated duplicate front-matter keys, each scoped to this unit with a source entry pinning TRANSCRIPT_LOCKED.md ENDING in the exact `@<transcript_sha>` pin (optional (TYPE) tag; banana @sha, longer sha, hyphen/dot-suffixed ref like tx@<sha>-evil, or prose @token refused); extras/duplicates refused, CANCELLED only as a named redo with a DONE replacement (composite_check.py children)
- pdfscore strict-JSON (duplicate keys refused) bound to this unit, integral score 100 (pdfscore honestly emits 100.0 approved), label approved, or stamped with fresh PASS on the same PDF; verdict/result contradictions refused; pdf_sha256 equals status final_pdf_sha256 in both branches. Approved SUPERSEDES fresh by decision: approved exists only as the unit's APPROVED PDF written by PDF-FINAL100 under Hadi's verdict, and its sha is the bound final sha, so Hadi's verdict on those exact bytes outranks the internal fresh checker; the fresh gate binds only the stamped branch (composite_check.py pdf-final)
- UNIT_PDF_STATUS.md strict format (every line an exact header or child row; decorated duplicates, result: FAILED, score/approved_by extra lines refused) matches the child instances exactly, rows equal the child set, exactly one unit: line and one final_pdf_sha256: line, no omission, duplicate row or stale lifecycle (composite_check.py status)
- submit note strict format, exact key set unit/children/final_pdf_sha256 each once with whole-line values unit: <unit>, children: 12/12 and final_pdf_sha256: <same sha> (decorated **unit:**, ## children:, unit=70, result: FAILED, contradictory duplicates refused); whitespace-only refused (composite_check.py note)
- one-open re-proved at close: named parent proved live, and no other UNIT-PDF for this unit is open, half-minted or DONE under any spelling (zero-width/fullwidth/dash/dot type and unit variants folded; two parents that both claimed, or both closed, fail here; CANCELLED/INVALIDATED predecessor allowed)
- final PDF carries this unit's scene list on the approved bytes: pdf_checks.py scene-lines <final_pdf> --expect-count-from <unit_dir>/segments.json --expect-ids-from <unit_dir>/segments.json --status <unit_dir>/UNIT_PDF_STATUS.md exits 0 (one whole line `scene: <scene_id>` per segment, decorated/list/negated scene lines refused, ids unique, count equal to the segment count, segments unit bound to status unit, sha256(<final_pdf>) equal to the single exact status final_pdf_sha256 with decorated duplicates refused; PDF-ASSEMBLE is the emission owner — its type owes the scene-lines --expect-count deliverable at first assembly, PDF-RAISE10/PDF-APPLY owe preservation on rebuild — PDF-FINAL100 gated it before Hadi's 100 and the parent re-proves it bound at close, so a fake, short or wrong-bytes scene list can never close this composite)
- no child of this unit is open; Hadi stamp verdict is carried by PDF-FINAL100, never the parent

## 5. Report + git stamp
Subject: `<instance_id> unit PDF line closed`
Trailers: `Job-Type: UNIT-PDF@v10` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: children done N/N; final PDF sha; own minutes vs sum of children

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
