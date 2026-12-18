---
type_id: UNIT-PDF
title: Grow one unit's storyboard PDF from locked transcript to Hadi's 100
group: pdf
subgroup: composite
version: 11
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
ready_when: 'depends_on TX-AMEND instance DONE at source sha recording the transcript lock (or the lock predates the catalog: TRANSCRIPT_LOCKED.md pinned in source at sha); video_json and transcript both
  pinned in source at sha; drafting never waits on another unit; neighbour PDFs pinned in source at sha'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: 'transcript unlocked; another UNIT-PDF for this unit on the SAME side already open or DONE (one-open counts per side: the ravi and noema test copies of one round are two parents, each
  sealing into its own plans/job_instances/<instance_id>/ folder; a side-less production/pool copy counts against every side; composite_check.py one-open at claim and re-proved at close; CANCELLED/INVALIDATED
  predecessor allowed as redo); any target inside another round''s folder'
inputs:
- unit TRANSCRIPT_LOCKED.md @sha (transcript_sha, pinned in source)
- video_json @sha (the video standards file, pinned in source; standards{} groups transcript, visual, structure)
- neighbour units' newest PDFs @sha (carry-in/out context, pinned)
- <segments_file> (PDF-SEGMENT child output, read-only input in its producer's folder; its segment count is the expected scene count — one scene per segment — read at close, never guessed at mint)
output: 'the unit''s PDF at Hadi''s 100 bound by final_pdf_sha256 in this instance''s own plans/job_instances/<instance_id>/UNIT_PDF_STATUS.md (side-named target: each side writes its own status file, never
  a shared unit-dir status and never a target inside another round''s folder), its consolidation file and fresh checks, the final PDF text layer carrying one `scene: <scene_id>` line per segment (scene
  count = segments_file segment count, bytes hashing to final_pdf_sha256) for UNIT-JSON, all twelve child instances DONE'
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: 'non-maker re-runs composite_check.py children/status/pdf-final/one-open: named parent instance proved (exists once, type UNIT-PDF, this unit, non-terminal, no variant keys), exactly the
  twelve types DONE with unique child instance_ids in this unit, each source pinning TRANSCRIPT_LOCKED.md at the exact @transcript_sha, status strict-format matching instances (rows equal child set, single
  exact headers, no decorated/FAILED lines), pdfscore strict-JSON (duplicate keys refused) bound to this unit at integral score 100 label approved (or stamped + fresh PASS on the same PDF) with pdf_sha256
  equal to the status final_pdf_sha256, no second open-or-DONE parent on the same side under any type/unit spelling (zero-width, fullwidth, dash/dot folded; one-open counts per side, a side-less pool copy
  counts against every side), note strict exact key set, and pdf_checks.py scene-lines --expect-count-from plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json --expect-ids-from plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
  --status plans/job_instances/UNIT-PDF-U6-noema-R2/UNIT_PDF_STATUS.md passes on the final pack PDF (decorated/list/negated scene lines and decorated status sha refused, segments unit bound to status unit)'
film_or_system: film
skills_to_load: []
standards_groups:
- transcript
- visual
- structure
instance_fill:
- scope.unit
- source=[TRANSCRIPT_LOCKED.md @<transcript_sha>, <video_json> @<video_json_sha>, neighbour PDFs @<sha>] (transcript and video_json both pinned with sha; each entry ends in its @sha pin, optional (TYPE)
  producer tag; prose @tokens and hyphen/dot-suffixed refs are refused)
- 'target_files=[plans/job_instances/<instance_id>/UNIT_PDF_STATUS.md, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md] (side-named: the status file lives in this instance''s
  own folder, so the ravi and noema copies never share a target; no target inside another round''s folder)'
- may_create_paths=[plans/job_instances/<instance_id>/UNIT_PDF_STATUS.md]
- resolve={unit, unit_num, lead_inbox, instance_id, transcript_sha, video_json, video_json_sha, pack_file_name = unit-<NN>.pdf with NN the zero-padded two-digit unit number (unit-07.pdf), final_pdf = plans/shared/approved_units/<pack_file_name>
  (the PDF-FINAL100 pack_pdf, same derivation), segments_file = the PDF-SEGMENT child's segments.json (read-only input), status_file = plans/job_instances/<instance_id>/UNIT_PDF_STATUS.md}
info_flow: transcript->PDF
compartment: unit
deliverables:
- kind: file
  path: plans/job_instances/UNIT-PDF-U6-noema-R2/UNIT_PDF_STATUS.md
  check: python3 plans/core/jobs/composite_check.py children --instance UNIT-PDF-U6-noema-R2 --unit unit-06 --source-sha 63f7522fd7cef2b69067ade0ec4d5b542379b90c --expect-types PDF-SEGMENT,PDF-SEG-CONTEXT,PDF-SEG-DRAFT,PDF-PANEL-IMAGE,PDF-SEG-IMAGE,PDF-ASSEMBLE,PDF-LEGIBILITY,PDF-RAISE10,PDF-FRESH-CHECK,PDF-STAMP80,PDF-APPLY,PDF-FINAL100
- kind: file
  path: plans/job_instances/UNIT-PDF-U6-noema-R2/UNIT_PDF_STATUS.md
  check: bash -c "python3 plans/context/pdfscore.py 6 | python3 plans/core/jobs/composite_check.py pdf-final --unit unit-06 --status plans/job_instances/UNIT-PDF-U6-noema-R2/UNIT_PDF_STATUS.md"
- kind: file
  path: plans/job_instances/UNIT-PDF-U6-noema-R2/UNIT_PDF_STATUS.md
  check: python3 plans/core/jobs/composite_check.py status --instance UNIT-PDF-U6-noema-R2 --unit unit-06 --status plans/job_instances/UNIT-PDF-U6-noema-R2/UNIT_PDF_STATUS.md
- kind: hq_note
  path: plans/hq/inbox_noema/UNIT-PDF-U6-noema-R2-submit.md
  check: python3 plans/core/jobs/composite_check.py note --note plans/hq/inbox_noema/UNIT-PDF-U6-noema-R2-submit.md --unit unit-06 --children 12/12 --status plans/job_instances/UNIT-PDF-U6-noema-R2/UNIT_PDF_STATUS.md
- kind: file
  path: plans/job_instances/UNIT-PDF-U6-noema-R2.md
  check: python3 plans/core/jobs/composite_check.py one-open --type UNIT-PDF --unit unit-06 --instance UNIT-PDF-U6-noema-R2
- kind: file
  path: plans/shared/approved_units/unit-06.pdf
  check: python3 plans/core/jobs/pdf_checks.py scene-lines plans/shared/approved_units/unit-06.pdf --expect-count-from plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json --expect-ids-from plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
    --status plans/job_instances/UNIT-PDF-U6-noema-R2/UNIT_PDF_STATUS.md
  input: true
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: UNIT-PDF-U6-noema-R2
type_version: 11
lifecycle: HELD
held_on: 'Hadi stamp gate chain: honest-80 unit-06 PDF (newest blind raised sha 10ad5e30 fresh-check R49 DONE 0.462/0.452 below 80; STAMP80/FINAL100 R10 dead pins invalidated TLDR-1346b) then STAMP80 remint
  + Hadi STAMP >=80 in story order (unit-05 approved), APPLY children, FINAL100; composite close requires all 12 child types DONE'
objective: 'UNIT-PDF v11 composite graduation round 2, noema side, same input both sides: grow unit-06 storyboard PDF from locked transcript to Hadi 100; transcript lock predates catalog (TRANSCRIPT_LOCKED.md
  pinned at blob sha 63f7522f), video_json plans/context/STANDARDS.draft.json pinned at sha 51d0bd76, neighbours: unit-05 approved, unit-07 storyboard v7. Side-named target per v11: this side writes plans/job_instances/UNIT-PDF-U6-noema-R2/UNIT_PDF_STATUS.md
  in its own instance folder, no target inside another round''s folder, one-open counts per side. depends_on names DONE representative child-chain instances (SEGMENT/SEG-CONTEXT/SEG-DRAFT/PANEL-IMAGE/SEG-IMAGE/ASSEMBLE-REG3);
  composite close still requires exactly the twelve child types DONE in unit-06 (parent mints missing children with OPS-INSTANCE-CREATE per type steps, never draws/scores itself). Downstream state at mint:
  PDF-RAISE10-U6 R5 pair DONE, PDF-LEGIBILITY-U6-ravi-R21 DONE pass on raised defb3b2b, PDF-STAMP80-U6 R10 pair HELD, PDF-APPLY-U6 rounds ESCALATED on old stamps, PDF-FINAL100-U6 R10 HELD -- not depended
  on (held/dead dep would escalate the composite). accept_output false (test round, no star until both sides DONE and cross-reviewed). Remint from scratch after R1 pair deleted for shared status target/one-open
  collision (Hadi 14:52).'
source:
- plans/context/units/unit-06/TRANSCRIPT_LOCKED.md @63f7522fd7cef2b69067ade0ec4d5b542379b90c
- plans/context/STANDARDS.draft.json @51d0bd7672cae558b47a8ee2b412b6fe8527f61f
- plans/shared/approved_units/unit-05.pdf @312ff4020729fc0b5d85800bd52da3d61f2af7c2
- plans/context/units/unit-07/unit-07-storyboard-v7.pdf @6d39bc8a17a0ecefd0a4e8efc958a6de5823c17b
scope:
  video: section-zero
  unit: unit-06
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/UNIT-PDF-U6-noema-R2/UNIT_PDF_STATUS.md
- plans/job_instances/UNIT-PDF-U6-noema-R2.md
- plans/hq/inbox_noema/UNIT-PDF-U6-noema-R2-submit.md
target_paths: []
may_create_paths:
- plans/job_instances/UNIT-PDF-U6-noema-R2/UNIT_PDF_STATUS.md
depends_on_instances:
- PDF-SEGMENT-U6-ravi-PROD
- PDF-SEG-CONTEXT-U6S1-ravi-PROD
- PDF-SEG-DRAFT-U6S1-ravi-PROD
- PDF-PANEL-IMAGE-U6S1P2-ravi-PROD
- PDF-SEG-IMAGE-U6S2-ravi-PROD
- PDF-ASSEMBLE-U6-ravi-REG3
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: noema-pipeline-next2215
claimed_at: '2026-12-18T01:35:43+00:00'
maker_run: ''
held_since: '2026-12-18T18:57:14+00:00'
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 1
side: noema
run_kind: test
priority: 18
lead_inbox: inbox_noema
accept_output: false
unit: unit-06
unit_num: 6
transcript: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md
transcript_sha: 63f7522fd7cef2b69067ade0ec4d5b542379b90c
video_json: plans/context/STANDARDS.draft.json
video_json_sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
pack_file_name: unit-06.pdf
final_pdf: plans/shared/approved_units/unit-06.pdf
segments_file: plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
status_file: plans/job_instances/UNIT-PDF-U6-noema-R2/UNIT_PDF_STATUS.md
minted_by: ravi
writer: Ravi
hadi_exception: 'Hadi 2026-12-17 12:48 + 13:06 EST main chat: Ravi + Noema together mint 100 high-quality PDF-chain test instances, each round a different real input/aspect; renews D67 reservoir'
input_space: unit unit-06; locked transcript + video_json pinned; neighbours unit-05 approved + unit-07 v7; objective composite parent; upstream transcript/standards/neighbours consumed
input_sha: b47d41111d5ca4e14d315e8c6cecb1f54a11690f
critique:
- pass: 1
  by: ravi
  at: '2026-12-17T21:05:37+00:00'
  verdict: clean
  note: 'pass1: audit clean twice; v11 side-named status target in own folder, transcript 63f7522f + video_json 51d0bd76 pinned, deps exact DONE chain, targets disjoint, one-open per side; pass2 Noema only'
  side: ravi
- pass: 2
  by: noema-wake1608-watchdog
  at: '2026-12-17T21:15:54.093839+00:00'
  verdict: clean
  note: 'pass 2 noema answering r-1977: pair input_sha b47d4111 identical, v11 side-named status target own folder, transcript 63f7522f + video_json 51d0bd76 pinned, 6 deps DONE verified; already CLAIMABLE
    pre-pass2, ratified; one-open side-alone agreed, same input_sha required by pair rule not one-open key'
  side: noema
history:
- 2026-12-17T20:57:56+00:00 PLANNED->PENDING minted
- 2026-12-17T21:15:54.093839+00:00 CLAIMABLE pass2 clean ratified noema answering r-1977
- '2026-12-18T18:57:14+00:00 HELD->HELD Hadi stamp gate chain: honest-80 unit-06 PDF (newest blind raised sha 10ad5e30 fresh-check R49 DONE 0.462/0.452 below 80; STAMP80/FINAL100 R10 dead pins invalidated
  TLDR-1346b) then STAMP80 remint + Hadi STAMP >=80 in story order (unit-05 approved), APPLY children, FINAL100; composite close requires all 12 child types DONE'
paused_minutes: 0.0
held_count: 1
---

# UNIT-PDF — Grow one unit's storyboard PDF from locked transcript to Hadi's 100

## 1. Start
The parent of one unit's PDF line. Its own work is only minting the children in dependency order (all at once when the transcript locks), one batched close visit, and closing when the final is stamped. It never draws, writes panels or scores. Drafting runs in parallel across units; only Hadi's stamps follow story order. Own minutes: claim 1 + mint 5 + status 2 + one batched close visit 1 + seal 1 = 10. Side-named targets (v11): each side writes plans/job_instances/<instance_id>/UNIT_PDF_STATUS.md in its own instance folder; no target ever sits inside another round's folder, and one-open counts per side so both copies of a test round can claim and close.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. plans/job_types/LIFECYCLE_PROPOSAL.md (children, composite close rule)
2. the unit's TRANSCRIPT_LOCKED.md at transcript_sha (standard T1: locked, changes only as alternates)
3. the video's standards{} groups transcript/visual/structure (V2 real 3D, V8 image size; S1 decisions in JSON/assets, S2 audio-only stored time)
4. neighbour units' newest PDFs pinned @sha in source (carry-in/out); story order applies only at PDF-STAMP80
5. claim-time: composite_check.py one-open --type UNIT-PDF --unit <unit> --instance <instance_id> must exit 0 (refuses a second open OR DONE parent for this unit on the same side; the other side's test copy and its own status folder are not a collision, a side-less pool copy counts against every side)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Mint the twelve children with OPS-INSTANCE-CREATE in dependency order, each scope.unit this unit and source pinning transcript_sha; then verify the minted set with composite_check.py children --stage mint (same args as deliverable 1) (5 min).
3. Write plans/job_instances/<instance_id>/UNIT_PDF_STATUS.md (this instance's own folder, never a shared unit-dir status or another round's folder): header unit + final_pdf_sha256 placeholder, one '- <child_id> <TYPE> <LIFECYCLE>' line per child (2 min).
4. Wait HELD (excluded from the kill clock) with NO per-child visits; one batched close visit when PDF-FINAL100 is DONE: refresh every status lifecycle line, write the real final_pdf_sha256, run all six deliverable checks (including pdf_checks.py scene-lines <final_pdf> --expect-count-from <segments_file> --expect-ids-from <segments_file> --status plans/job_instances/<instance_id>/UNIT_PDF_STATUS.md, which binds scene count to the segment plan and the PDF bytes to final_pdf_sha256), close (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- named parent proved live UNIT-PDF for this unit; exactly the twelve expected types DONE with unique child instance_ids, no case-variant/decorated duplicate front-matter keys, each scoped to this unit with a source entry pinning TRANSCRIPT_LOCKED.md ENDING in the exact `@<transcript_sha>` pin (optional (TYPE) tag; banana @sha, longer sha, hyphen/dot-suffixed ref like tx@<sha>-evil, or prose @token refused); extras/duplicates refused, CANCELLED only as a named redo with a DONE replacement (composite_check.py children)
- pdfscore strict-JSON (duplicate keys refused) bound to this unit, integral score 100 (pdfscore honestly emits 100.0 approved), label approved, or stamped with fresh PASS on the same PDF; verdict/result contradictions refused; pdf_sha256 equals status final_pdf_sha256 in both branches. Approved SUPERSEDES fresh by decision: approved exists only as the unit's APPROVED PDF written by PDF-FINAL100 under Hadi's verdict, and its sha is the bound final sha, so Hadi's verdict on those exact bytes outranks the internal fresh checker; the fresh gate binds only the stamped branch (composite_check.py pdf-final)
- UNIT_PDF_STATUS.md strict format (every line an exact header or child row; decorated duplicates, result: FAILED, score/approved_by extra lines refused) matches the child instances exactly, rows equal the child set, exactly one unit: line and one final_pdf_sha256: line, no omission, duplicate row or stale lifecycle (composite_check.py status)
- submit note strict format, exact key set unit/children/final_pdf_sha256 each once with whole-line values unit: <unit>, children: 12/12 and final_pdf_sha256: <same sha> (decorated **unit:**, ## children:, unit=70, result: FAILED, contradictory duplicates refused); whitespace-only refused (composite_check.py note)
- one-open re-proved at close, per side: named parent proved live, and no other UNIT-PDF for this unit on the same side is open, half-minted or DONE under any spelling (zero-width/fullwidth/dash/dot type and unit variants folded; two same-side parents that both claimed, or both closed, fail here; the other side's test copy is a separate parent with its own status folder; a side-less pool copy counts against every side; CANCELLED/INVALIDATED predecessor allowed)
- final PDF carries this unit's scene list on the approved bytes: pdf_checks.py scene-lines <final_pdf> --expect-count-from <segments_file> --expect-ids-from <segments_file> --status plans/job_instances/<instance_id>/UNIT_PDF_STATUS.md exits 0 (one whole line `scene: <scene_id>` per segment, decorated/list/negated scene lines refused, ids unique, count equal to the segment count, segments unit bound to status unit, sha256(<final_pdf>) equal to the single exact status final_pdf_sha256 with decorated duplicates refused; PDF-ASSEMBLE is the emission owner — its type owes the scene-lines --expect-count deliverable at first assembly, PDF-RAISE10/PDF-APPLY owe preservation on rebuild — PDF-FINAL100 gated it before Hadi's 100 and the parent re-proves it bound at close, so a fake, short or wrong-bytes scene list can never close this composite)
- no child of this unit is open; Hadi stamp verdict is carried by PDF-FINAL100, never the parent
- side-named target proved: target_files name plans/job_instances/<instance_id>/UNIT_PDF_STATUS.md and no target inside another round's folder; source pins TRANSCRIPT_LOCKED.md and video_json each at its sha

## 5. Report + git stamp
Subject: `<instance_id> unit PDF line closed`
Trailers: `Job-Type: UNIT-PDF@v11` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: children done N/N; final PDF sha; own minutes vs sum of children

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- pass: 2
  by: noema-pipeline-next1607
  at: '2026-12-17T21:10:03.440567+00:00'
  verdict: clean
  note: 'pass2 noema approve other side: pair identical input_sha b47d4111, v11 side-named UNIT_PDF_STATUS own folder targets disjoint, transcript/video_json pins in objective, deps DONE chain named; readiness flip PENDING->CLAIMABLE inputs ready'
  side: noema
- 2026-12-17T21:10:03.440567+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-18T01:35:43+00:00 CLAIMABLE->CLAIMED by noema-pipeline-next2215
- 2026-12-18T01:35:43+00:00 CLAIMED->RUNNING composite open: source pins 4/4 exact, side-disjoint status target own folder, story order unit-06 next after approved unit-05, children 8/12 DONE, skill_sha absent disclosed regression no star
- 2026-12-18T01:35:43+00:00 RUNNING->HELD held_on PDF-FINAL100-U6-noema-R10 ESCALATED waiting PDF-STAMP80-U6-noema-R10 DONE with Hadi STAMP >=80 in story order (unit-06 next after approved unit-05); composite close visit when FINAL100 DONE
