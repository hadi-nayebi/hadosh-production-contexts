---
type_id: PDF-STAMP80
title: Bring an honest-80 unit PDF to Hadi and record his stamp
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
- checkpoint
- unit
ready_when: 'python3 plans/core/jobs/stamp_check.py ready-pdf --pdf <unit_pdf> --sha <sha> --stage 80 --stamps <unit_dir>/STAMPS.md --score-json - (--prev-stamps <prev_unit_dir>/STAMPS.md | --first-unit),
  fed `python3 plans/context/pdfscore.py <unit_num>` on stdin, exits 0: <unit_pdf> hashes to the full sha256 <sha>; the pdfscore JSON parses strict (duplicate keys and non-finite raw/Infinity refuse, never
  last-wins), the fresh check pdfscore reads is a pass on that same newest PDF and finite raw >= 80 (raw, because pdfscore caps the shown score at 79 until stamped); the previous unit in story order has
  a stamp row; this unit has no stamp row and no verdict on this sha; AND PDF-LEGIBILITY DONE at that same sha whose bound submit note reads verdict: pass with fail_count: 0 (legibility gate deliverable
  exits 0 on the minted legibility_checklist/legibility_note; verdict fail refuses the mint/claim, Hadi is never shown an illegible PDF)'
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: 'the ready-pdf command exits non-zero (it names the reason: below 80, stale or failed fresh check, previous unit unstamped, unit already stamped, sha already judged); another instance
  holds this unit; the minted legibility_note verdict is fail or fail_count above 0, or no PDF-LEGIBILITY DONE exists at this sha'
inputs:
- unit PDF @sha256 (PDF-RAISE10 or PDF-ASSEMBLE)
- fresh_check_<sha>.md + the fresh status pdfscore reads (PDF-FRESH-CHECK)
- pdfscore output for the unit
- this unit's STAMPS.md + the feedback files its rows name (earlier PDF-STAMP80 instances)
- previous unit's STAMPS.md (its PDF-STAMP80) or first_unit
- '<unit_dir>/pdf_score_<sha>.md (OPS-INSTANCE-CREATE writes it at mint from pdfscore.py raw, with sha: <sha> pin + score: N; packet check refuses an unpinned or misnamed score file)'
- PDF-LEGIBILITY checklist + bound submit note for this sha (verdict pass, fail_count 0; PDF-LEGIBILITY)
output: 'a packet file (what Hadi was sent), one new STAMPS.md row with his verdict on the exact sha, and his exact words in this instance''s feedback file, all bound by his message id; r8 edge: deliverable
  5 asset half (asset_checks note --no-failed) accepts the bound verdict values STAMP and REJECT with a positive result, so an honest STAMP/REJECT submit note seals both halves; a FAILED result beside STAMP
  still refuses r9: both deliverable-5 halves refuse link/html/zero-width verdict duplicates and extra winner/approved keys (asset half --exact-keys, pdf-note exact key set); packet/feedback strict keys,
  question and change/item counting recognise link, html, zero-width, fullwidth, explicit-YAML and prose forms and ordered/blockquote/prose change and item lines, and a pdf packet refuses live_ref; pdf-row
  refuses any extra appended STAMPS content beside the one bound row and trailer refuses zero-width wrong-ref lines.'
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: 'every deliverable check exits 0; the reviewer opens the hadi_ref message in the chat transcript and confirms the recorded score and verdict; review commit carries Hadi-Ref; r8 edge: deliverable
  5 asset half (asset_checks note --no-failed) accepts the bound verdict values STAMP and REJECT with a positive result, so an honest STAMP/REJECT submit note seals both halves; a FAILED result beside STAMP
  still refuses; r9: link/html/zero-width verdict duplicates and winner/approved note keys refuse on both halves, decorated packet/feedback keys/questions/changes/items and pdf live_ref refuse, appended
  STAMPS prose/rows and zero-width trailer wrong-ref refuse'
film_or_system: film
skills_to_load: []
standards_groups:
- transcript
- audio
- visual
- structure
instance_fill:
- scope.unit
- 'resolve={unit_dir, unit_pdf, unit_num, sha = full sha256 of unit_pdf (64 hex), prev_unit_dir or first_unit, lead_inbox, instance_id, pdf_score_file=<unit_dir>/pdf_score_<sha>.md written at mint by OPS-INSTANCE-CREATE
  from pdfscore.py raw for this sha, carrying exactly one sha: <sha> pin line and score: N, legibility_instance = the DONE PDF-LEGIBILITY instance for this exact PDF sha, legibility_checklist = that instance''s
  checklist_file, legibility_note = plans/hq/<that instance''s lead_inbox>/<legibility_instance>-submit.md (its submit note, fail_count/verdict machine-bound to the checklist, PDF-LEGIBILITY v7 r7-2)}'
- source=[<unit_pdf> @<sha> (PDF-RAISE10|PDF-ASSEMBLE), <unit_dir>/fresh_check_<sha>.md (PDF-FRESH-CHECK), <unit_dir>/STAMPS.md (PDF-STAMP80), <prev_unit_dir>/STAMPS.md (PDF-STAMP80) unless first_unit,
  <unit_dir>/pdf_score_<sha>.md @<sha> (OPS-INSTANCE-CREATE at mint, from pdfscore.py raw), <legibility_checklist> @sha, <legibility_note> @sha (PDF-LEGIBILITY of this sha)]
- target_files=[<unit_dir>/HADI_PACKET_<instance_id>.md, <unit_dir>/STAMPS.md, <unit_dir>/HADI_FEEDBACK_<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md, plans/job_instances/<instance_id>.md]
- target_paths=[] (no JSON written)
- may_create_paths=[] (no JSON written)
- depends_on_instances=[PDF-LEGIBILITY of this sha, PDF-FRESH-CHECK of this sha]
info_flow: review
compartment: unit
ab_role: none
ab_existing: record
deliverables:
- kind: gate
  input: true
  path: plans/job_instances/PDF-LEGIBILITY-U10-ravi-R22.files/submit.md
  check: python3 -c "import json,re,sys; c=json.load(open('plans/job_instances/PDF-LEGIBILITY-U10-ravi-R22/checklist.json')); n=open('plans/job_instances/PDF-LEGIBILITY-U10-ravi-R22.files/submit.md').read();
    panels=c.get('panels') or []; f=sum(1 for p in panels if p.get('verdict')=='fail'); pairs=re.findall(r'^(instance|fail_count|verdict):\s*(\S+)\s*$',n,re.M); m=dict(pairs); ok=(c.get('pdf_sha')=='67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5'
    and len(panels)>0 and f==0 and all(p.get('verdict')=='pass' for p in panels) and len(pairs)==3 and m.get('instance')=='PDF-LEGIBILITY-U10-ravi-R22' and m.get('fail_count')=='0' and m.get('verdict')=='pass');
    sys.exit(0 if ok else 1)"
- kind: file
  path: plans/context/units/unit-10/HADI_PACKET_PDF-STAMP80-U10-noema-R20.md
  check: python3 plans/core/jobs/stamp_check.py packet --file plans/context/units/unit-10/HADI_PACKET_PDF-STAMP80-U10-noema-R20.md --kind pdf --sha 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5
    --max-questions 1 --stage 80 --score-file plans/context/units/unit-10/pdf_score_67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5.md --stamps plans/context/units/unit-10/STAMPS.md
- kind: file
  path: plans/context/units/unit-10/STAMPS.md
  check: python3 plans/core/jobs/stamp_check.py pdf-row --stamps plans/context/units/unit-10/STAMPS.md --sha 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5 --stage 80 --base-rev seal:PDF-STAMP80-U10-noema-R20
    --feedback plans/context/units/unit-10/HADI_FEEDBACK_PDF-STAMP80-U10-noema-R20.md
- kind: file
  path: plans/context/units/unit-10/HADI_FEEDBACK_PDF-STAMP80-U10-noema-R20.md
  check: python3 plans/core/jobs/stamp_check.py feedback --file plans/context/units/unit-10/HADI_FEEDBACK_PDF-STAMP80-U10-noema-R20.md
- kind: file
  path: plans/context/units/unit-10/STAMPS.md
  check: python3 plans/core/jobs/stamp_check.py trailer --base-rev seal:PDF-STAMP80-U10-noema-R20 --file plans/context/units/unit-10/STAMPS.md
- kind: hq_note
  path: plans/hq/inbox_noema/PDF-STAMP80-U10-noema-R20-submit.md
  check: bash -c "python3 plans/core/jobs/asset_checks.py note plans/hq/inbox_noema/PDF-STAMP80-U10-noema-R20-submit.md --instance PDF-STAMP80-U10-noema-R20 --require verdict,sha,score,result --words result:3
    --no-failed --exact-keys && python3 plans/core/jobs/stamp_check.py pdf-note --file plans/hq/inbox_noema/PDF-STAMP80-U10-noema-R20-submit.md --instance PDF-STAMP80-U10-noema-R20 --stamps plans/context/units/unit-10/STAMPS.md
    --sha 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5 --stage 80"
hadi_verdict: true
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: PDF-STAMP80-U10-noema-R20
type_version: 11
lifecycle: INVALIDATED
held_on: HELD until PDF-LEGIBILITY-U10-ravi-R22 DONE verdict pass fail_count 0 AND PDF-FRESH-CHECK-U10-ravi-R21 DONE fresh pass pdfscore raw >=80 on v15 blind V44 sha256 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5
  AND the previous unit unit-09 has a Hadi STAMP row >=80 in plans/context/units/unit-09/STAMPS.md (story order; no clean PDF-STAMP80-U9 instance exists yet, so this condition is named in words, not as
  an instance id); then Hadi's stamp is the gate
objective: 'PDF-STAMP80 round R20 v11, noema side, unit-10: bring the v15 blind (cover score withheld) V44 PatrickHand assembled PDF plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG6/unit-10.pdf (sha256 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5),
  produced by DONE PDF-ASSEMBLE-U10-ravi-REG6, to Hadi as an honest-80 stamp packet and record his verdict, consuming same-sha upstream PDF-LEGIBILITY-U10-ravi-R22 (legibility) and PDF-FRESH-CHECK-U10-ravi-R21
  (blind fresh check). Aspect: first blind (v15, cover score withheld) unit-10 stamp packet; concept-space hand-off pages 6-8 to token space as the packet question. Replaces the deleted noema mintall1251
  batch (pre-v15 pins with the maker score on page 1). Same input both sides (ravi-side upstream copies pinned on both). accept_output false.'
source:
- path: plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG6/unit-10.pdf
  sha: fd4a51a1b14c03c5f89d958672882ff2b50d5523
- path: plans/context/STANDARDS.draft.json
  sha: 51d0bd7672cae558b47a8ee2b412b6fe8527f61f
scope:
  video: section-zero
  unit: unit-10
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/context/units/unit-10/HADI_PACKET_PDF-STAMP80-U10-noema-R20.md
- plans/context/units/unit-10/STAMPS.md
- plans/context/units/unit-10/HADI_FEEDBACK_PDF-STAMP80-U10-noema-R20.md
- plans/hq/inbox_noema/PDF-STAMP80-U10-noema-R20-submit.md
- plans/job_instances/PDF-STAMP80-U10-noema-R20.md
- plans/context/units/unit-10/pdf_score_67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5.md
target_paths: []
may_create_paths: []
depends_on_instances:
- PDF-ASSEMBLE-U10-ravi-REG6
- PDF-LEGIBILITY-U10-ravi-R22
- PDF-FRESH-CHECK-U10-ravi-R21
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: ''
claimed_at: ''
maker_run: ''
held_since: '2026-12-17T22:11:54+00:00'
held_minutes: 0
done_at: ''
own_minutes: ''
attempts: 0
side: noema
run_kind: test
accept_output: false
priority: 20
hadi_exception: 'Hadi 2026-12-17 14:52 EST main chat: a batch with the same flaw is deleted and reminted from scratch, never repaired; remint of noema mintall1251 STAMP80/FINAL100 (pinned pre-ASSEMBLE-v15
  PDFs printing the maker score on page 1) on the v15 score-withheld REG6 PDF; Hadi 12:48/13:19 100 shared PDF-chain test jobs, exact producer dependencies'
writer: Ravi
lead_inbox: inbox_noema
input_space: unit-10 whole-unit v15 blind V44 PDF 67757ff522cf (PDF-ASSEMBLE-U10-ravi-REG6); stamp-80 packet; upstream PDF-LEGIBILITY-U10-ravi-R22+PDF-FRESH-CHECK-U10-ravi-R21 same sha
minted_by: ravi
unit_dir: plans/context/units/unit-10
unit_pdf: plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG6/unit-10.pdf
unit_num: '10'
sha: 67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5
prev_unit_dir: plans/context/units/unit-09
pdf_score_file: plans/context/units/unit-10/pdf_score_67757ff522cf1b73e08d77ac50a28105bb3bb89647e8917dd7fd6507442524c5.md
legibility_instance: PDF-LEGIBILITY-U10-ravi-R22
legibility_checklist: plans/job_instances/PDF-LEGIBILITY-U10-ravi-R22/checklist.json
legibility_note: plans/job_instances/PDF-LEGIBILITY-U10-ravi-R22.files/submit.md
pdf: plans/job_instances/PDF-ASSEMBLE-U10-ravi-REG6/unit-10.pdf
input_sha: 2571d595dd3a8f698f8d5277e8c5530a0d25e9c8
critique:
- pass: 1
  by: ravi-approve2
  at: '2026-12-17T22:13:04+00:00'
  verdict: clean
  note: 'pass1 ravi approve2: pinned v15 blind REG6 unit-10.pdf sha256 67757ff5 (cover score withheld, PatrickHand only), type current, deps exact (ASSEMBLE-U10-ravi-REG6 DONE, LEGIBILITY-U10-ravi-R22,
    FRESH-CHECK-U10-ravi-R21 on same sha; prev-unit story order in words, no clean STAMP80-U9 exists), no template residue (U11/U12 tokens 0), audit clean x2; replaces batch-flawed R5 deleted DEL-1711'
  side: ravi
- pass: 2
  by: noema-pipeline-next1730
  at: '2026-12-17T22:20:13+00:00'
  verdict: flagged
  note: 'pass2 noema flagged honest: pair identical input_sha 2571d595, v15 blind REG6 unit-10.pdf sha256 67757ff5 PatrickHand, deps ASSEMBLE-U10-ravi-REG6 DONE + LEGIBILITY-U10-ravi-R22 CLAIMED + FRESH-CHECK-U10-ravi-R21
    CLAIMED verified targeted, held_on exact incl prev unit-09 Hadi stamp missing; C13 both copies share canonical unit-10 STAMPS.md target (A-294 side-name vs canonical-owner call owed) not fake-clean;
    stays HELD no readiness flip'
  side: noema
held_count: 1
history:
- 2026-12-17T22:11:54+00:00 PLANNED->HELD minted
- '2026-12-18T13:26:31+00:00 HELD->INVALIDATED TLDR-0821h held-clear: dead pin sha 67757ff5 fresh-check DONE below 80 (fresh R21) and no longer newest PDF; ready_when can never pass on this sha; successor
  remints only when unit reaches story order with fresh-pass>=80 PDF (U6 stamp first)'
---

# PDF-STAMP80 — Bring an honest-80 unit PDF to Hadi and record his stamp

## 1. Start
The lead shows Hadi one unit PDF at an honest 80: the PDF, its score, and what changed since he last saw it. His score replaces ours. Only a lead runs this. Before claiming, run the ready_when command; non-zero → do not claim, the instance stays HELD with `held_on` = the line it printed. Formats (STAMPS row, feedback header, packet, sha kind, hadi_ref) are defined in plans/core/jobs/stamp_check.py.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. pdfscore output for the unit (raw, fresh, caps)
2. fresh_check_<sha>.md
3. STAMPS.md and the feedback files its rows name (last_seen_sha = the newest row's sha, else none)
4. the injected standards groups (each change line and feedback item cites the id it touches)
5. the minted legibility_checklist + legibility_note for this sha (verdict pass, fail_count 0, checked before the packet is written)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write <unit_dir>/HADI_PACKET_<instance_id>.md (sha, last_seen_sha, score = pdfscore raw, voice_note, link = a local file hashing to <sha> or a URL carrying the full <sha> (12-hex prefix on any host proves nothing; host truth and voice speech reviewer/Hadi-only), one `- [S:<id>|none]` line per change (id a real standards group id [TAVS]<number>, e.g. V2, or none; [S:BANANA1]/[S:Z9] refuse; indented untagged change lines refuse), at most one question line in any Q: spelling (indented, unspaced `Q:extra`, bullet/bold forms all count); packet header keys canonical exactly once, capitalised/indented/unknown keys (Sha:/Score:/verdict:/banana:) refuse); send the PDF with the voice note (Ravi TTS until the final run, audio A1; the packet check proves the named mp3 exists and is non-silent audio, mean above -40 dBFS, so what he hears is proven, not just named) (2 min); then move RUNNING → BLOCKED → HELD with `held_on: Hadi verdict on <sha>` and `held_since` stamped, and commit the packet with a BLOCKED note. The wait is HELD, never RUNNING: it leaves the kill clock (queue-measured `held_minutes`), 0 own minutes.
3. On his answer: HELD → CLAIMABLE → the same lead re-claims the same instance (new kill_at). Append one STAMPS row `| <sha> | 80 | <his score> | STAMP or REJECT | <hadi_ref> | HADI_FEEDBACK_<instance_id>.md | <YYYY-MM-DD HH:MM> |` and write the feedback file: header equal to the row with received_at equal to the row at (future dates refuse), capitalised/indented/unknown header or body keys refuse, his exact words as `>` lines, one `- [S:<id>|none]` item per note (real [TAVS]<number> id or none; indented untagged items refuse) (2 min).
4. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` plus create-only inbox notes; no JSON is written, so `target_paths` and `may_create_paths` stay empty.
- legibility gate exit 0: the minted legibility_checklist pdf_sha equals sha, every panel verdict is pass (fail_count recomputed 0), and the minted legibility_note carries exactly one instance/fail_count/verdict line each naming legibility_instance with fail_count: 0 and verdict: pass; a verdict fail / fail_count above 0 note, a lying pass note over a failing checklist, duplicate bound lines, or a checklist bound to another sha all refuse (consumer half of PDF-LEGIBILITY r7-2); ab_role none / ab_existing record: stamps the one unit PDF sha, never a variant
- packet: full sha, last_seen_sha bound to the newest STAMPS row before this instance's own row (none only when no prior row; a prior same-sha REJECT cannot hide behind none; invented last_seen_sha refuses, stamp_check packet --stamps), score pinned to pdf_score_<sha>.md with sha pin, .mp3 voice note exists non-silent (speech reviewer/Hadi-only), link a local file hashing to <sha> or URL with full <sha>, change lines tagged with a real standards group id [TAVS]<number> or none (indented untagged lines refuse), at most one question in any Q: spelling (indented/unspaced/bullet/bold count), header keys canonical exactly once with capitalised/indented/unknown keys refusing (stamp_check packet)
- exactly one STAMPS row added by the seal commit: this full sha, stage 80, integer score, STAMP (>= 80) or REJECT (below 100), real non-future at date/time with feedback received_at equal to it, a message-id hadi_ref not used before, this instance's feedback file; earlier rows untouched; pdf-row re-proves ready state at seal — base already stamped or this sha already judged at stage 80 refuses (stamp_check pdf-row)
- feedback header equals the row (received_at = row at, never future; capitalised/indented/unknown header and body keys refuse); his exact words quoted (>= 20 characters, no placeholder); every item tagged with a real [TAVS]<number> id or none, indented untagged items refuse; a REJECT has at least one item (stamp_check feedback)
- seal commit carries Hadi-Ref equal to this instance's row, bound by the seal diff so re-runs after a later verdict row still pass; a contradictory lower-case or indented hadi-ref line beside the bound trailer refuses (stamp_check trailer)
- submit note is a bound note (asset_checks note --no-failed): instance, result and score keys present, a FAILED result anywhere refuses; a note with only the instance id refuses
- packet header keys exactly once, score pinned to pdf_score_<sha>.md (sha pin required) raw >= 80, link full-sha/hashing file; submit note verdict/sha/score exactly once and equal to the new STAMPS row, capitalised/indented bound-key duplicates refuse, result exactly once starting with the recorded verdict and never FAILED anywhere (stamp_check pdf-note; duplicate score -5/999 and result contradicting verdict refuse)

## 5. Report + git stamp
Subject: `<instance_id> Hadi stamp unit PDF`
Trailers: `Job-Type: PDF-STAMP80@v11` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: seal commit adds trailer `Hadi-Ref: <hadi_ref>` equal to the recorded verdict (checked by stamp_check trailer); the review commit carries the same trailer (commit_check, hadi_verdict).

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Hadi does not answer: the instance stays HELD on his verdict; nothing else waits on it and the kill clock does not run.
- Hadi scores below 80: the REJECT row and his itemised feedback are the sealed outcome (DONE, Film-Delta none); OPS-INSTANCE-CREATE mints one PDF-APPLY per feedback item with parent_instance = this instance; the next PDF sha gets a new instance through readiness.
- hadi_ref is format-checked (stamp_check) and must agree across the record, the feedback header and the seal trailer; no git-side store of Hadi's messages exists, so the non-maker reviewer opens that message id in the chat transcript and confirms the score before DONE.
- Legibility verdict fail on this sha: do not claim and do not send the packet (HELD, held_on naming the legibility_note); the fail routes by the checklist fix_type, and the fixed PDF's new sha re-enters through readiness with its own PDF-LEGIBILITY pass.
