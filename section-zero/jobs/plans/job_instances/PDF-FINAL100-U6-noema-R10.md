---
type_id: PDF-FINAL100
title: Take a Hadi-stamped unit PDF to a real 99 and record his final 100
group: pdf
subgroup: hadi-gate
version: 11
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats:
- lead
filter_tags:
- pdf
- hadi
- final
- unit
ready_when: 'python3 plans/core/jobs/stamp_check.py ready-pdf --pdf <unit_pdf> --sha <sha> --stage 100 --stamps <unit_dir>/STAMPS.md --score-json - <prev_arg>, fed `python3 plans/context/pdfscore.py <unit_num>`
  on stdin, exits 0 (full sha256 of the newest PDF, fresh check pass on that same PDF, raw >= 99, a stamp-80 row exists, no final row, no stage-100 verdict on this sha, AND previous unit in story order
  stamped — <prev_arg> is --prev-stamps <prev_unit_dir>/STAMPS.md resolved at mint, or --first-unit only when this is the first unit; never hardcoded, stage 100 checks prev exactly as stage 80), AND `python3
  plans/core/jobs/pdf_checks.py scene-lines <unit_pdf> --expect-ids-from <unit_dir>/segments.json` exits 0 (segments.json re-read at ready time, never a mint-time count: one scene per segment, scene id
  = the segment''s scene_id else its id; the text layer carries exactly those whole lines `scene: <scene_id>` in segment order, no duplicates, no invented ids; missing/short lines = not ready, PDF-ASSEMBLE
  is the emission owner and the PDF is rebuilt upstream, never edited here) AND `python3 plans/core/jobs/jobs.py children <stamp_instance> --all-done` exits 0 (every PDF-APPLY minted from his notes is DONE)
  or the stamp-80 feedback file has no items'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: either ready command exits non-zero; another instance holds this unit; the pack file name is already in approved_units/MANIFEST.md
inputs:
- 'unit PDF @sha256 (PDF-RAISE10 after PDF-APPLY; text layer carries one `scene: <scene_id>` line per segment, emitted by PDF-ASSEMBLE and preserved by PDF-APPLY (PDF-RAISE10 owes no scene-line preservation;
  ready scene-lines gate refuses a line-less PDF))'
- <unit_dir>/segments.json @sha (PDF-SEGMENT; its segment scene ids, in order, are the expected scene list, re-read at ready and at check)
- previous unit's STAMPS.md (story order; or first-unit fact) resolved at mint into prev_arg
- STAMPS.md with the stamp-80 row + its feedback file (PDF-STAMP80)
- PDF-APPLY instances under the stamp instance (jobs.py children)
- fresh_check_<sha>.md + fresh status pdfscore reads (PDF-FRESH-CHECK)
- plans/shared/approved_units/MANIFEST.md + plans/shared/CHANGELOG.md
- '<unit_dir>/pdf_score_<sha>.md (OPS-INSTANCE-CREATE writes it at mint from pdfscore.py raw, with `sha: <sha>` pin + `score: N`; packet check refuses an unpinned or misnamed score file)'
output: 'a packet file (voice_note mp3 and link proven to exist), proof the sealed PDF text layer carries exactly the segment scene ids of segments.json as `scene: <scene_id>` lines in order (pdf_checks.py
  scene-lines --expect-ids-from), one STAMPS row with his verdict at stage 100 on the exact sha; on FINAL the byte-identical PDF in plans/shared/approved_units as unit-<NN>.pdf with a MANIFEST line and
  a changelog line in the same seal commit'
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: every deliverable check exits 0; the reviewer opens the hadi_ref message and confirms his 100, confirms the packet voice_note is speech and the packet link host is really this PDF (both reviewer/Hadi-only;
  machine checks prove non-silence and full-sha naming only); the pack file sha256 equals the stamped sha and pdf_checks.py scene-lines --expect-ids-from plans/context/units/unit-06/segments.json passes
  on it (the list UNIT-JSON recomputes scene ids from); review commit carries Hadi-Ref
film_or_system: film
skills_to_load: []
standards_groups:
- transcript
- audio
- visual
- structure
instance_fill:
- scope.uni, standards_ids = comma-separated standard ids in the injected standards groups exactly as injected (never invented; 'none' only when no standard ids are injected)}
- 'resolve={unit_dir, unit_pdf, unit_num, sha = full sha256 of unit_pdf (64 hex), stamp_instance = the unit''s DONE PDF-STAMP80 instance with a STAMP row, prev_arg = --prev-stamps <prev_unit_dir>/STAMPS.md,
  or --first-unit only if unit_num is the first unit in story order, pack_file_name = unit-<NN>.pdf (NN zero-padded two-digit unit_num), pack_pdf = plans/shared/approved_units/<pack_file_name>, lead_inbox,
  instance_id, applied_notes = count of DONE PDF-APPLY children of stamp_instance (0 only when stamp-80 feedback has no items), pdf_score_file=<unit_dir>/pdf_score_<sha>.md written at mint by OPS-INSTANCE-CREATE
  from pdfscore.py raw for this sha, carrying exactly one sha: <sha> pin line and score: N}'
- source=[<unit_pdf> @<sha> (PDF-RAISE10), <unit_dir>/segments.json @<sha> (PDF-SEGMENT), <unit_dir>/STAMPS.md (PDF-STAMP80), <prev_unit_dir>/STAMPS.md when prev_arg names it, <unit_dir>/fresh_check_<sha>.md
  (PDF-FRESH-CHECK), PDF-APPLY instances with parent_instance <stamp_instance>, <unit_dir>/pdf_score_<sha>.md @<sha> (OPS-INSTANCE-CREATE at mint, from pdfscore.py raw)]
- target_files=[<unit_dir>/HADI_PACKET_<instance_id>.md, <unit_dir>/STAMPS.md, <unit_dir>/HADI_FEEDBACK_<instance_id>.md, <pack_pdf>, plans/shared/approved_units/MANIFEST.md, plans/shared/CHANGELOG.md,
  plans/hq/<lead_inbox>/<instance_id>-submit.md]
- target_paths=[] (no JSON written)
- may_create_paths=[] (no JSON written)
- 'conditional_targets=[{path: <pack_pdf>, evidence_file: <unit_dir>/STAMPS.md, present_if_regex: ''\| 100 \| 100 \| FINAL \|'', absent_if_regex: ''\| 100 \| \d+ \| REJECT \|''}, {path: plans/shared/approved_units/MANIFEST.md,
  evidence_file: <unit_dir>/STAMPS.md, present_if_regex: ''\| 100 \| 100 \| FINAL \|'', absent_if_regex: ''\| 100 \| \d+ \| REJECT \|''}, {path: plans/shared/CHANGELOG.md, evidence_file: <unit_dir>/STAMPS.md,
  present_if_regex: ''\| 100 \| 100 \| FINAL \|'', absent_if_regex: ''\| 100 \| \d+ \| REJECT \|''}] (commit_check outcome-conditional: REJECT seal seals with pack/MANIFEST/changelog untouched and absent
  from the commit; FINAL requires them)'
info_flow: review
compartment: unit
deliverables:
- kind: file
  path: plans/context/units/unit-06/HADI_PACKET_PDF-FINAL100-U6-noema-R10.md
  check: python3 plans/core/jobs/stamp_check.py packet --file plans/context/units/unit-06/HADI_PACKET_PDF-FINAL100-U6-noema-R10.md --kind pdf --sha defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a
    --max-questions 1 --stage 100 --score-file plans/context/units/unit-06/pdf_score_defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a.md --stamps plans/context/units/unit-06/STAMPS.md --expect-change-lines
    0 --standards-ids "$(cat plans/job_instances/PDF-FINAL100-U6-noema-R10.files/standards_ids.txt)"
- kind: file
  path: plans/context/units/unit-06/STAMPS.md
  check: python3 plans/core/jobs/stamp_check.py pdf-row --stamps plans/context/units/unit-06/STAMPS.md --sha defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a --stage 100 --base-rev seal:PDF-FINAL100-U6-noema-R10
    --feedback plans/context/units/unit-06/HADI_FEEDBACK_PDF-FINAL100-U6-noema-R10.md
- kind: file
  path: plans/context/units/unit-06/HADI_FEEDBACK_PDF-FINAL100-U6-noema-R10.md
  check: python3 plans/core/jobs/stamp_check.py feedback --file plans/context/units/unit-06/HADI_FEEDBACK_PDF-FINAL100-U6-noema-R10.md --kind pdf --sha defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a
    --stage 100 --standards-ids "$(cat plans/job_instances/PDF-FINAL100-U6-noema-R10.files/standards_ids.txt)"
- kind: file
  path: plans/shared/approved_units/unit-06.pdf
  check: python3 plans/core/jobs/stamp_check.py shared-copy --src plans/context/units/unit-06/unit-06-raise10-ravi-r5.pdf --dest plans/shared/approved_units/unit-06.pdf --manifest plans/shared/approved_units/MANIFEST.md
    --changelog plans/shared/CHANGELOG.md --sha defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a --base-rev seal:PDF-FINAL100-U6-noema-R10 --stamps plans/context/units/unit-06/STAMPS.md
    --pack-file-name unit-06.pdf
- kind: file
  path: plans/context/units/unit-06/unit-06-raise10-ravi-r5.pdf
  check: python3 plans/core/jobs/pdf_checks.py scene-lines plans/context/units/unit-06/unit-06-raise10-ravi-r5.pdf --expect-ids-from plans/context/units/unit-06/segments.json
  input: true
- kind: file
  path: plans/context/units/unit-06/STAMPS.md
  check: python3 plans/core/jobs/stamp_check.py trailer --base-rev seal:PDF-FINAL100-U6-noema-R10 --file plans/context/units/unit-06/STAMPS.md
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-FINAL100-U6-noema-R10-submit.md
  check: bash -c "python3 plans/core/jobs/asset_checks.py note plans/hq/inbox_noema/PDF-FINAL100-U6-noema-R10-submit.md --instance PDF-FINAL100-U6-noema-R10 --require verdict,sha,pack,score,result --words
    result:3 --no-failed && python3 plans/core/jobs/stamp_check.py pdf-note --file plans/hq/inbox_noema/PDF-FINAL100-U6-noema-R10-submit.md --instance PDF-FINAL100-U6-noema-R10 --stamps plans/context/units/unit-06/STAMPS.md
    --sha defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a --stage 100 --pack-file-name unit-06.pdf"
hadi_verdict: true
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-FINAL100-U6-noema-R10
type_version: 11
lifecycle: INVALIDATED
held_on: HELD until PDF-STAMP80-U6-noema-R10 DONE with a Hadi STAMP row >=80 on sha256 defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a and every PDF-APPLY child of PDF-STAMP80-U6-noema-R10
  DONE; the pinned sha is re-pinned at release to the PDF Hadi stamped (APPLY may rebuild it)
objective: 'PDF-FINAL100 round R10 v11, noema side, unit-06: final-100 packet + shared-pack copy for unit-06 after PDF-STAMP80-U6-noema-R10 (Hadi stamp-80) and its APPLY children, pinned to the RAISE10-raised
  PDF plans/context/units/unit-06/unit-06-raise10-ravi-r5.pdf (sha256 defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a). Supersedes FINAL100-U6 R5 (chained to the REG3 STAMP80 R5). Same
  input both sides. accept_output false.'
source:
- path: plans/context/units/unit-06/unit-06-raise10-ravi-r5.pdf
  sha: c1b691606048fc92f39cc41e13d72cb0f923e24c
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
- path: plans/job_instances/PDF-SEGMENT-U6-ravi-PROD/segments.json
  sha: 3a7e141575a744ed378ad021ef4f18e38bd8f312
scope:
  video: section-zero
  unit: unit-06
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/context/units/unit-06/HADI_PACKET_PDF-FINAL100-U6-noema-R10.md
- plans/context/units/unit-06/STAMPS.md
- plans/context/units/unit-06/HADI_FEEDBACK_PDF-FINAL100-U6-noema-R10.md
- plans/shared/approved_units/unit-06.pdf
- plans/shared/approved_units/MANIFEST.md
- plans/shared/CHANGELOG.md
- plans/hq/inbox_noema/PDF-FINAL100-U6-noema-R10-submit.md
- plans/job_instances/PDF-FINAL100-U6-noema-R10.md
- plans/context/units/unit-06/pdf_score_defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a.md
- plans/context/units/unit-06/segments.json
target_paths: []
may_create_paths:
- plans/context/units/unit-06/segments.json
depends_on_instances:
- PDF-STAMP80-U6-noema-R10
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
maker_run: ''
held_since: '2026-12-18T05:20:44+00:00'
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
side: noema
run_kind: test
accept_output: false
priority: 1
hadi_exception: 'Hadi 2026-12-17 12:48/13:06 EST main chat: 100 shared minted PDF-chain test jobs, Ravi+Noema together; Hadi 13:19: every minted job made right the first time, placeholders are dependencies
  so jobs are picked by dependency'
writer: Ravi
lead_inbox: inbox_noema
input_space: unit-06 RAISE10-raised PDF defb3b2bfe5c; final-100 packet + shared pack; upstream PDF-STAMP80-U6-noema-R10 + APPLY children
minted_by: ravi
standards_ids: T1,T2,T3,T4,A1,A2,A3,A4,A5,A6,A8,A10,A11,A12,A13,A14,A15,A16,A17,A18,A19,A20,A21,A22,A23,A24,A25,A26,V1,V2,V3,V4,V5,V6,V7,V8,V9,V10,V11,V12,V13,V14,V15,V16,V17,V18,V19,V20,V21,V22,V23,V24,V25,V26,V27,V28,V29,V30,V31,V32,V33,V34,V35,V36,V37,V38,V39,V40,V41,V42,V43,V44,S1,S2,S3,S4,S5,S6,S7,S8,S9,S10,S11,S12,S13,S14,S15,S16,S17,S18,S19,S20
conditional_targets:
- path: plans/shared/approved_units/unit-06.pdf
  evidence_file: plans/context/units/unit-06/STAMPS.md
  present_if_regex: \| 100 \| 100 \| FINAL \|
  absent_if_regex: \| 100 \| \d+ \| REJECT \|
- path: plans/shared/approved_units/MANIFEST.md
  evidence_file: plans/context/units/unit-06/STAMPS.md
  present_if_regex: \| 100 \| 100 \| FINAL \|
  absent_if_regex: \| 100 \| \d+ \| REJECT \|
- path: plans/shared/CHANGELOG.md
  evidence_file: plans/context/units/unit-06/STAMPS.md
  present_if_regex: \| 100 \| 100 \| FINAL \|
  absent_if_regex: \| 100 \| \d+ \| REJECT \|
unit_dir: plans/context/units/unit-06
unit_pdf: plans/context/units/unit-06/unit-06-raise10-ravi-r5.pdf
unit_num: '6'
sha: defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a
pdf: plans/context/units/unit-06/unit-06-raise10-ravi-r5.pdf
stamp_instance: PDF-STAMP80-U6-noema-R10
prev_unit_dir: plans/context/units/unit-05
prev_arg: --prev-stamps plans/context/units/unit-05/STAMPS.md
pack_file_name: unit-06.pdf
pack_pdf: plans/shared/approved_units/unit-06.pdf
applied_notes: 0
pdf_score_file: plans/context/units/unit-06/pdf_score_defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a.md
input_sha: 000d15cb3218f8879c83898ad43ac1d965c06a18
critique:
- pass: 1
  by: ravi-main
  at: '2026-12-17T18:46:03+00:00'
  verdict: flagged
  note: 'pass1 ravi-main: pins RAISE10-raised unit-06 PDF sha256 defb3b2bfe5c both copies (same input_sha); depends_on exact (STAMP80: PDF-RAISE10-U6-ravi-R5 + own-side PDF-LEGIBILITY-U6-*-R21 + PDF-FRESH-CHECK-U6-*-R20;
    FINAL100: own-side PDF-STAMP80-U6-*-R10); held_on names those ids; no MISSING; C54 fixed in place (pdf key added beside sha, input_sha unchanged). Remaining C13: both copies share canonical unit-06
    STAMPS.md/pdf_score/shared-pack targets — the open A-294 side-name vs canonical-owner call both leads owe, same on every STAMP80/FINAL100 pair; not fake-clean.'
  side: ravi
- pass: 2
  by: Production
  at: '2026-12-18T05:22:53+00:00'
  verdict: flagged
  note: 'Production 0021 critique pass2 fallback: audit HELD p1 C51 no skill pin; dep PDF-STAMP80-U6-noema-R10 HELD needs blind-safe raised PDF + FRESH pair raw>=80, pin defb3b2b needs remint (A-611); unit-06
    STAMPS.md, segments.json, pdf_score_defb3b2b absent, scene-lines exit1; cannot run as minted, remint pair when STAMP80+APPLY live on raised sha>=99 with skill pin/score/segments'
  side: ravi
  pass2_by_fallback: true
- pass: 3
  by: Context
  at: '2026-12-18T05:57:29+00:00'
  verdict: flagged
  note: 'Context 0056 critique pass3 fallback: audit HELD p2 C51 no skill pin (convention skill PDF-FINAL100.skill.md unpinned); dep PDF-STAMP80-U6-noema-R10 HELD, its pin defb3b2b needs remint on blind-safe
    raised sha (A-611 family); unit-06 STAMPS.md, segments.json, pdf_score_defb3b2b absent so ready-pdf/scene-lines cannot pass; source PDF sha defb3b2b matches pin but that sha is superseded upstream;
    cannot run as minted, remint pair when STAMP80+APPLY live on raised sha>=99 with skill pin/score/segments'
  side: ravi
  pass2_by_fallback: true
- pass: 4
  by: TestB
  at: '2026-12-18T06:29:43+00:00'
  verdict: flagged
  note: 'TestB 0128 critique-fallback pass4: audit HELD p3 C51 no skill pin (convention skill exists); pair same input_sha 000d15cb3218, source pins 3/3 git hash-object match, raised PDF sha256 defb3b2b
    matches held_on; cannot run as minted: dep PDF-STAMP80-U6-noema-R10 HELD (no Hadi stamp-80), unit-06 STAMPS.md and pdf_score_defb3b2b absent, both copies share canonical STAMPS/shared-pack targets (A-294);
    remint/held until STAMP80+APPLY DONE on sha raw>=99 with skill pin, score file, segments scene-lines; not fake-clean'
  side: ravi
  pass2_by_fallback: true
- pass: 5
  by: Forward
  at: '2026-12-18T06:40:31+00:00'
  verdict: flagged
  note: 'Forward 0127 critique pass5: audit HELD p4 C51 no skill pin (convention skill PDF-FINAL100.skill.md exists unpinned); C1 source-missing is local sync absence only - at head d57e5ff7 raised PDF
    blob c1b691606048 and segments blob 3a7e141575 both match source pins; cannot run as minted: dep PDF-STAMP80-U6-noema-R10 HELD awaiting blind-safe raised PDF + FRESH pair, so defb3b2b pin needs remint
    on new sha, unit-06 STAMPS.md and pdf_score_defb3b2b absent at head, both copies share canonical STAMPS/shared-pack targets (A-294); held_on exact, pair same input; remint when STAMP80+APPLY DONE on
    sha raw>=99 with skill pin, score file, segments scene-lines; not fake-clean'
  side: noema
held_count: 2
history:
- 2026-12-17T18:44:41+00:00 PLANNED->HELD minted
- '2026-12-17T22:16:43+00:00 HELD->ESCALATED producer held twice: PDF-STAMP80-U6-noema-R10'
- 2026-12-18T05:20:44+00:00 ESCALATED->HELD HELD until PDF-STAMP80-U6-noema-R10 DONE with a Hadi STAMP row >=80 on sha256 defb3b2bfe5c6a392078f8ec495fcf7cbad6931f3de9aca90b68c5ecd6700d6a and every PDF-APPLY
  child of PDF-STAMP80-U6-noema-R10 DONE; the pinned sha is re-pinned at release to the PDF Hadi stamped (APPLY may rebuild it)
- 2026-12-18T18:53:08+00:00 HELD->INVALIDATED upstream PDF-STAMP80-U6-noema-R10 invalidated
chain_strikes: 0
rehold_ack:
- PDF-STAMP80-U6-noema-R10
---

# PDF-FINAL100 — Take a Hadi-stamped unit PDF to a real 99 and record his final 100

## 1. Start
After Hadi's 80 and his notes are applied, show him the real 99 for his last 1%. On his 100 the PDF becomes a fixed source: it enters the shared pack byte-identical as unit-<NN>.pdf, so its text layer must already carry exactly one scene line per segment in segments.json, ids equal to the segment scene ids in order — pdf_checks.py scene-lines --expect-ids-from <unit_dir>/segments.json, gated in ready_when before Hadi sees the 99; emission belongs to PDF-ASSEMBLE at first assembly (its type owes that deliverable; PDF-APPLY owes preservation on rebuild; PDF-RAISE10 owes none and is not claimed), this type refuses a short or line-less PDF and never edits the sealed bytes. Before claiming, run every ready_when command including ready-pdf with the minted <prev_arg> (story order binds at stage 100, never hardcoded --first-unit); non-zero → do not claim, the instance stays HELD with `held_on` = the line printed. UNIT-FILL-PDF and ASSET-PLAN are not minted here: their own readiness keys on this instance DONE and OPS-INSTANCE-CREATE mints them on its next run (its own duplicate refusal).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. STAMPS.md and every feedback file its rows name (last_seen_sha = the newest row's sha)
2. fresh_check_<sha>.md and pdfscore output
3. PDF-APPLY reports under the stamp instance
4. plans/shared/README.md and approved_units/README.md (only 100% PDFs; MANIFEST and changelog in the same commit)
5. the injected standards groups

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write the packet (sha, last_seen_sha, score = pdfscore raw, voice_note = an existing non-empty .mp3, link = a local file hashing to <sha> or a URL carrying the full <sha> (12-hex prefix on any host proves nothing; host truth reviewer/Hadi-only), exactly <applied_notes> `- [S:<id>|none]` change lines, one per applied PDF-APPLY note (stamp_check packet --expect-change-lines <applied_notes>), at most one question in any q/Q form (q:, indented Q: and Q:no-space all count), exactly the applied change lines counting indented ones, and only canonical column-0 lowercase header keys (capitalised/indented/unknown keys in packet, feedback or the pinned score file refuse); voice_note mp3 exists non-silent and that it is speech is reviewer/Hadi-only (a sine tone passes the machine check)) and send the 99 with the voice note (audio A1) (2 min); then move RUNNING → BLOCKED → HELD with `held_on: Hadi verdict on <sha>` and `held_since` stamped, and commit the packet with a BLOCKED note. The wait is HELD, never RUNNING: it leaves the kill clock (queue-measured `held_minutes`), 0 own minutes. Variant bound keys, questions and change lines refuse in every form a reader sees (zero-width/BOM/fullwidth-colon, heading, table, italic, link, flow-mapping, html; star/plus/numbered change lines), and change-line standard tags must be in the injected <standards_ids> (invented V99/T0 refuse; stamp_check packet --standards-ids).
3. On his answer: HELD → CLAIMABLE → the same lead re-claims the same instance (new kill_at). Append the stage-100 STAMPS row (FINAL at 100, else REJECT; at/received_at never in the future; STAMPS.md is whole-file append-only, prose and table header included) and write the feedback file with the header equal to the row and his exact words (1 min). The seal appends exactly the one row: appended non-row prose (a contradictory verdict/score line or heading) refuses, and the row date is never earlier than the prior STAMPS row (a backdated FINAL refuses; stamp_check pdf-row).
4. On FINAL only: copy <unit_pdf> byte-for-byte to <pack_pdf> (never over an existing pack file), copy only to the minted <pack_file_name> (shared-copy --pack-file-name binds the dest basename; a wrong-unit name refuses), add exactly one MANIFEST line `<sha>  <pack file name>  <bytes>  <affirmative one line, no FAILED/negation>` and exactly one changelog line `- <pack file name> added, sha <first 12 of sha>, Hadi <hadi_ref>`; all in the seal commit (2 min). On REJECT the pack stays untouched. The MANIFEST description is one affirmative line carrying no second verdict/score/pack/sha and no revoked/void/non-approved/superseded wording, and MANIFEST/changelog diffs are multisets (a duplicated old line refuses; stamp_check shared-copy).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` plus create-only inbox notes; no JSON is written, so `target_paths` and `may_create_paths` stay empty.
- packet as in PDF-STAMP80, on this sha: score pinned to pdf_score_<sha>.md (minted by OPS-INSTANCE-CREATE, `sha: <sha>` pin required), exactly <applied_notes> change lines, link a local file hashing to <sha> or URL with full <sha>, voice_note mp3 exists non-silent (speech reviewer/Hadi-only) (stamp_check packet; evil-host sha12 link, unpinned score file, generic single change line refused); capitalised/indented/unknown keys beside the packet or score-file header, extra q/Q-form questions and indented extra change lines refuse (stamp_check packet strict keys); zero-width/BOM/fullwidth-colon, heading, table, italic, link, flow-mapping and html score/verdict lines, extra questions in those forms, star/plus/numbered extra change lines and invented standard tags outside <standards_ids> refuse, including a heading Score line in the pinned score file (stamp_check packet/feedback --standards-ids <standards_ids>)
- exactly one stage-100 STAMPS row added by the seal: this full sha, FINAL with score 100 or REJECT below 100 (REJECT at 100 refused), a real at date/time, a new message-id hadi_ref, an earlier stamp-80 row present, no earlier final (stamp_check pdf-row); at and feedback received_at are never future dates and the whole STAMPS file is append-only including non-row prose and the table header (stamp_check pdf-row); appended non-row prose after the seal row and a row date earlier than the prior STAMPS row refuse (stamp_check pdf-row)
- feedback header equals the row; his exact words quoted (stamp_check feedback); bound keys in zero-width/fullwidth/heading/table/italic/link/flow forms in header or body, star/plus/numbered items and invented standard tags refuse (stamp_check feedback --standards-ids <standards_ids>)
- FINAL: source PDF and pack file both hash to the sha, the pack file is new at the seal, exactly one new MANIFEST line `<sha>  <name>  <bytes>` with bytes = pack file size, changelog lines added by the seal name file, sha and hadi_ref; REJECT: pack dest bytes identical to base (tampered pre-existing dest refused), MANIFEST and changelog unchanged (stamp_check shared-copy); dest basename equals minted <pack_file_name>, MANIFEST/changelog are exact affirmative shapes with no FAILED or negation text (a NOT-published changelog or FAILED MANIFEST description refuses); MANIFEST descriptions carrying a contradictory verdict/score/pack/sha or revoked/void/non-approved/superseded wording refuse, and duplicated old MANIFEST/changelog lines refuse (multiset diff, stamp_check shared-copy)
- scene list bound to this unit in the sealed bytes: pdf_checks.py scene-lines <unit_pdf> --expect-ids-from <unit_dir>/segments.json exits 0 (the whole `scene: <scene_id>` lines equal the segment scene ids of segments.json in order, unique; an invented id such as scene: banana fails even at the right count; the pack copy is byte-identical so the same list reaches UNIT-JSON); segments.json parses strictly (duplicate JSON keys refuse), segment ids are non-empty strings (bool/numeric refuse) and capitalised Scene:/SCENE: lines in the text layer refuse; scene claims in bold/heading/table/checkbox/code-span/italic/link/flow forms and scene= or colon-less Scene lines in the text layer refuse (pdf_checks scene-lines)
- seal commit carries Hadi-Ref equal to the row (stamp_check trailer); extra lowercase or indented Hadi-Ref trailer lines refuse (trailer refs match any case, any indent); extra Hadi-Ref lines in zero-width/fullwidth-colon/heading/bold/table/checkbox/flow/link/italic/code forms refuse (stamp_check trailer)
- submit note is bound, not id-only: stamp_check pdf-note --stage 100 --pack-file-name <pack_file_name> binds verdict/score/sha to the STAMPS row and pack = <pack_file_name> on FINAL or none on REJECT (banana verdict/pack refuse); capitalised/indented duplicate bound note keys and a FAILED anywhere in the result line refuse (stamp_check pdf-note); zero-width/BOM/link-form duplicate bound keys, status/lifecycle FAILED lines and negated/withdrawn result text refuse (asset_checks note --no-failed and stamp_check pdf-note)

## 5. Report + git stamp
Subject: `<instance_id> Hadi final unit PDF`
Trailers: `Job-Type: PDF-FINAL100@v11` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: seal commit adds trailer `Hadi-Ref: <hadi_ref>` equal to the recorded verdict (checked by stamp_check trailer); the review commit carries the same trailer (commit_check, hadi_verdict).

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Hadi does not answer: the instance stays HELD on his verdict; the kill clock does not run.
- Hadi below 100: the REJECT row and itemised feedback are the sealed outcome; OPS-INSTANCE-CREATE mints one PDF-APPLY per item with parent_instance = this instance, then PDF-RAISE10 and PDF-FRESH-CHECK on the new sha, then a new PDF-FINAL100 instance through readiness. <pack_pdf>, MANIFEST and CHANGELOG are outcome-conditional targets declared in conditional_targets: commit_check accepts their absence exactly when the seal adds a stage-100 REJECT row (pack/MANIFEST/changelog untouched, absent from commit) and requires them on FINAL; a REJECT seal seals, never HELD on the checker.
- hadi_ref is format-checked (stamp_check) and must agree across the record, the feedback header and the seal trailer; no git-side store of Hadi's messages exists, so the non-maker reviewer opens that message id in the chat transcript and confirms the score before DONE.
- Scene lines missing, duplicated or not equal to the segment scene ids: do not claim and do not edit the PDF here (any edit breaks the stamped sha); held_on names the pdf_checks.py scene-lines finding and the emission owner PDF-ASSEMBLE (whose type owes scene-lines --expect-ids-from at assembly; PDF-APPLY owes preservation), OPS-INSTANCE-CREATE mints that upstream rebuild plus PDF-FRESH-CHECK on the new sha, then a new PDF-FINAL100 instance. A line-less PDF is never a rebuild loop with no obliged producer: the producer is named here and in PDF-ASSEMBLE's owed fix.
