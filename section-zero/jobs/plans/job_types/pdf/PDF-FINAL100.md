---
type_id: PDF-FINAL100
title: "Take a Hadi-stamped unit PDF to a real 99 and record his final 100"
group: pdf
subgroup: hadi-gate
version: 4
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["pdf", "hadi", "final", "unit"]
ready_when: "python3 plans/core/jobs/stamp_check.py ready-pdf --pdf <unit_pdf> --sha <sha> --stage 100 --stamps <unit_dir>/STAMPS.md --score-json - --first-unit, fed `python3 plans/context/pdfscore.py <unit_num>` on stdin, exits 0 (full sha256 of the newest PDF, fresh check pass on that same PDF, raw >= 99, a stamp-80 row exists, no final row, no stage-100 verdict on this sha), AND `python3 plans/core/jobs/pdf_checks.py scene-lines <unit_pdf>` exits 0 (text layer carries the scene list UNIT-JSON recomputes from: one whole line `scene: <scene_id>` per scene, no duplicates; missing lines = not ready, the PDF is rebuilt upstream, never edited here) AND `python3 plans/core/jobs/jobs.py children <stamp_instance> --all-done` exits 0 (every PDF-APPLY minted from his notes is DONE) or the stamp-80 feedback file has no items; story order is already enforced at the PDF-STAMP80 gate"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "either ready command exits non-zero; another instance holds this unit; the pack file name is already in approved_units/MANIFEST.md"
inputs: ["unit PDF @sha256 (PDF-RAISE10 after PDF-APPLY; text layer carries one `scene: <scene_id>` line per scene)", "STAMPS.md with the stamp-80 row + its feedback file (PDF-STAMP80)", "PDF-APPLY instances under the stamp instance (jobs.py children)", "fresh_check_<sha>.md + fresh status pdfscore reads (PDF-FRESH-CHECK)", "plans/shared/approved_units/MANIFEST.md + plans/shared/CHANGELOG.md"]
output: "a packet file, proof the sealed PDF text layer carries the `scene: <scene_id>` scene list (pdf_checks.py scene-lines), one STAMPS row with his verdict at stage 100 on the exact sha; on FINAL the byte-identical PDF in plans/shared/approved_units with a MANIFEST line and a changelog line in the same seal commit"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "every deliverable check exits 0; the reviewer opens the hadi_ref message and confirms his 100; the pack file sha256 equals the stamped sha and pdf_checks.py scene-lines passes on it (one `scene: <scene_id>` line per scene, no duplicates — the list UNIT-JSON recomputes scene ids from); review commit carries Hadi-Ref"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "audio", "visual", "structure"]
instance_fill: ["scope.unit", "resolve={unit_dir, unit_pdf, unit_num, sha = full sha256 of unit_pdf (64 hex), stamp_instance = the unit's DONE PDF-STAMP80 instance with a STAMP row, pack_pdf = plans/shared/approved_units/<pack file name>, lead_inbox, instance_id}", "source=[<unit_pdf> @<sha> (PDF-RAISE10), <unit_dir>/STAMPS.md (PDF-STAMP80), <unit_dir>/fresh_check_<sha>.md (PDF-FRESH-CHECK), PDF-APPLY instances with parent_instance <stamp_instance>]", "target_files=[<unit_dir>/HADI_PACKET_<instance_id>.md, <unit_dir>/STAMPS.md, <unit_dir>/HADI_FEEDBACK_<instance_id>.md, <pack_pdf>, plans/shared/approved_units/MANIFEST.md, plans/shared/CHANGELOG.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[] (no JSON written)", "may_create_paths=[] (no JSON written)"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/HADI_PACKET_<instance_id>.md", "check": "python3 plans/core/jobs/stamp_check.py packet --file <unit_dir>/HADI_PACKET_<instance_id>.md --kind pdf --sha <sha> --max-questions 1"}, {"kind": "file", "path": "<unit_dir>/STAMPS.md", "check": "python3 plans/core/jobs/stamp_check.py pdf-row --stamps <unit_dir>/STAMPS.md --sha <sha> --stage 100 --base-rev seal:<instance_id> --feedback <unit_dir>/HADI_FEEDBACK_<instance_id>.md"}, {"kind": "file", "path": "<unit_dir>/HADI_FEEDBACK_<instance_id>.md", "check": "python3 plans/core/jobs/stamp_check.py feedback --file <unit_dir>/HADI_FEEDBACK_<instance_id>.md"}, {"kind": "file", "path": "<pack_pdf>", "check": "python3 plans/core/jobs/stamp_check.py shared-copy --src <unit_pdf> --dest <pack_pdf> --manifest plans/shared/approved_units/MANIFEST.md --changelog plans/shared/CHANGELOG.md --sha <sha> --base-rev seal:<instance_id> --stamps <unit_dir>/STAMPS.md"}, {"kind": "file", "path": "<unit_pdf>", "check": "python3 plans/core/jobs/pdf_checks.py scene-lines <unit_pdf>"}, {"kind": "file", "path": "<unit_dir>/STAMPS.md", "check": "python3 plans/core/jobs/stamp_check.py trailer --base-rev seal:<instance_id> --file <unit_dir>/STAMPS.md"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -q '<instance_id>' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
hadi_verdict: true
git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default
written_by: Ravi
reviewed_by: ""
# ----- instance fields (empty in the type) -----
instance_id: ""
type_version: ""
lifecycle: ""
held_on: ""
objective: ""
source: []
scope: {video: "", unit: "", segment: "", scene: "", beat: ""}
target_files: []
target_paths: []
may_create_paths: []
depends_on_instances: []
parent_instance: ""
redo_of: ""
deadline: ""
claimed_by: ""
claimed_at: ""
maker_run: ""
held_since: ""
held_minutes: 0
done_at: ""
own_minutes: ""
attempts: 0
---

# PDF-FINAL100 — Take a Hadi-stamped unit PDF to a real 99 and record his final 100

## 1. Start
After Hadi's 80 and his notes are applied, show him the real 99 for his last 1%. On his 100 the PDF becomes a fixed source: it enters the shared pack byte-identical, so its text layer must already carry the scene list UNIT-JSON recomputes scene ids from — one whole line `scene: <scene_id>` per scene, no duplicates (pdf_checks.py scene-lines, gated in ready_when before Hadi sees the 99; emission belongs to the PDF build upstream, this type refuses a PDF without the lines and never edits the sealed bytes). Before claiming, run both ready_when commands; non-zero → do not claim, the instance stays HELD with `held_on` = the line printed. UNIT-FILL-PDF and ASSET-PLAN are not minted here: their own readiness keys on this instance DONE and OPS-INSTANCE-CREATE mints them on its next run (its own duplicate refusal).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. STAMPS.md and every feedback file its rows name (last_seen_sha = the newest row's sha)
2. fresh_check_<sha>.md and pdfscore output
3. PDF-APPLY reports under the stamp instance
4. plans/shared/README.md and approved_units/README.md (only 100% PDFs; MANIFEST and changelog in the same commit)
5. the injected standards groups

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write the packet (sha, last_seen_sha, score = pdfscore raw, voice_note, link, one `- [S:<id>|none]` line per applied note, at most one `Q:`) and send the 99 with the voice note (audio A1) (2 min); then move RUNNING → BLOCKED → HELD with `held_on: Hadi verdict on <sha>` and `held_since` stamped, and commit the packet with a BLOCKED note. The wait is HELD, never RUNNING: it leaves the kill clock (queue-measured `held_minutes`), 0 own minutes.
3. On his answer: HELD → CLAIMABLE → the same lead re-claims the same instance (new kill_at). Append the stage-100 STAMPS row (FINAL at 100, else REJECT) and write the feedback file with the header equal to the row and his exact words (1 min).
4. On FINAL only: copy <unit_pdf> byte-for-byte to <pack_pdf> (never over an existing pack file), add `<sha>  <pack file name>  <bytes>  <one line>` to MANIFEST.md and a changelog entry naming the pack file, the first 12 characters of the sha and the hadi_ref; all in the seal commit (2 min). On REJECT the pack stays untouched.
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` plus create-only inbox notes; no JSON is written, so `target_paths` and `may_create_paths` stay empty.
- packet as in PDF-STAMP80, on this sha (stamp_check packet)
- exactly one stage-100 STAMPS row added by the seal: this full sha, FINAL with score 100 or REJECT below 100, a new message-id hadi_ref, an earlier stamp-80 row present, no earlier final (stamp_check pdf-row)
- feedback header equals the row; his exact words quoted (stamp_check feedback)
- FINAL: source PDF and pack file both hash to the sha, the pack file is new at the seal, exactly one new MANIFEST line `<sha>  <name>`, changelog lines added by the seal name file, sha and hadi_ref; REJECT: pack, MANIFEST and changelog unchanged (stamp_check shared-copy)
- scene list present in the sealed bytes: pdf_checks.py scene-lines on <unit_pdf> exits 0 (≥1 whole line `scene: <scene_id>`, ids unique; the pack copy is byte-identical so the same lines reach UNIT-JSON, whose close checker fails closed without them)
- seal commit carries Hadi-Ref equal to the row (stamp_check trailer)

## 5. Report + git stamp
Subject: `<instance_id> Hadi final unit PDF`
Trailers: `Job-Type: PDF-FINAL100@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: seal commit adds trailer `Hadi-Ref: <hadi_ref>` equal to the recorded verdict (checked by stamp_check trailer); the review commit carries the same trailer (commit_check, hadi_verdict).

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Hadi does not answer: the instance stays HELD on his verdict; the kill clock does not run.
- Hadi below 100: the REJECT row and itemised feedback are the sealed outcome; OPS-INSTANCE-CREATE mints one PDF-APPLY per item with parent_instance = this instance, then PDF-RAISE10 and PDF-FRESH-CHECK on the new sha, then a new PDF-FINAL100 instance through readiness. Open contract point: <pack_pdf> is a target that a REJECT seal does not create, and commit_check refuses a missing target at submit; until commit_check accepts outcome-conditional targets the lead seals a REJECT with `jobs.py invalidate` citing the REJECT row, and a new instance follows.
- hadi_ref is format-checked (stamp_check) and must agree across the record, the feedback header and the seal trailer; no git-side store of Hadi's messages exists, so the non-maker reviewer opens that message id in the chat transcript and confirms the score before DONE.
- Scene lines missing or duplicated: do not claim and do not edit the PDF here (any edit breaks the stamped sha); held_on names the pdf_checks.py scene-lines finding, OPS-INSTANCE-CREATE mints the upstream rebuild (PDF-ASSEMBLE/PDF-RAISE10 emitting one `scene: <scene_id>` text line per scene) plus PDF-FRESH-CHECK on the new sha, then a new PDF-FINAL100 instance.
