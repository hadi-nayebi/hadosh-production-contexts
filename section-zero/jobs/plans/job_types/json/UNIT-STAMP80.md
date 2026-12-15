---
type_id: UNIT-STAMP80
title: "Show Hadi one live unit at an honest 80 and record his stamp in the unit file"
group: json
subgroup: hadi-gate
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["json", "unit", "hadi", "checkpoint"]
ready_when: "python3 plans/core/jobs/stamp_check.py ready-unit --unit-file <unit_file> --sha <sha> --stage 80 --score-file <unit_dir>/json_score_<sha>.md (--prev-unit-file <prev_unit_file> | --first-unit) --live-ref <live_ref> exits 0: UNIT-SCORE wrote score >= 80 for this exact 40-hex live sha, the sha is on the live branch, the previous unit in story order has integer approval stage >= 80, this unit is not already stamped 80 or locked at 100 and has no verdict on this sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "the ready-unit command exits non-zero (it names the reason); another instance holds this unit"
inputs: ["live unit file at the 40-hex live sha (UNIT-JSON, LIVE-PROMOTE)", "json_score_<sha>.md (UNIT-SCORE)", "previous unit file /unit/approval (its UNIT-STAMP80 or UNIT-FINAL100) or first_unit", "earlier HADI_FEEDBACK files for this unit"]
output: "a packet file, one new /unit/approval/log entry with Hadi's verdict on the pre-stamp live sha (stage/sha/score/hadi_ref mirrored on STAMP), and his exact words in this instance's feedback file"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "every deliverable check exits 0 (packet score pinned to the score file and 80 floor, submit note pinned to the log entry); the reviewer opens the hadi_ref message and confirms the score; review commit carries Hadi-Ref"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "audio", "visual", "structure"]
instance_fill: ["scope.unit", "resolve={unit_file, unit_dir, prev_unit_file or first_unit, sha = the 40-hex live-branch commit Hadi watches, taken before the stamp commit, live_ref, lead_inbox, instance_id}", "source=[<unit_file> @<sha> (UNIT-JSON), <unit_dir>/json_score_<sha>.md (UNIT-SCORE), <prev_unit_file> (UNIT-STAMP80|UNIT-FINAL100) unless first_unit]", "target_files=[<unit_file>, <unit_dir>/HADI_PACKET_<instance_id>.md, <unit_dir>/HADI_FEEDBACK_<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[/unit/approval]", "may_create_paths=[/unit/approval]"]
info_flow: "review"
compartment: unit
deliverables: [{"kind": "file", "path": "<unit_dir>/HADI_PACKET_<instance_id>.md", "check": "python3 plans/core/jobs/stamp_check.py packet --file <unit_dir>/HADI_PACKET_<instance_id>.md --kind unit --sha <sha> --max-questions 2 --stage 80 --score-file <unit_dir>/json_score_<sha>.md"}, {"kind": "json_path", "path": "<unit_file>#/unit/approval", "check": "python3 plans/core/jobs/stamp_check.py unit-approval --unit-file <unit_file> --sha <sha> --stage 80 --base-rev seal:<instance_id> --feedback <unit_dir>/HADI_FEEDBACK_<instance_id>.md --live-ref <live_ref> --score-file <unit_dir>/json_score_<sha>.md"}, {"kind": "file", "path": "<unit_dir>/HADI_FEEDBACK_<instance_id>.md", "check": "python3 plans/core/jobs/stamp_check.py feedback --file <unit_dir>/HADI_FEEDBACK_<instance_id>.md"}, {"kind": "file", "path": "<unit_file>", "check": "python3 plans/core/jobs/stamp_check.py trailer --base-rev seal:<instance_id> --file <unit_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require verdict,sha,score,result --words result:3 && python3 plans/core/jobs/stamp_check.py unit-note --file plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --unit-file <unit_file> --sha <sha> --stage 80"}]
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

# UNIT-STAMP80 — Show Hadi one live unit at an honest 80 and record his stamp in the unit file

## 1. Start
Only a lead runs this. Hadi watches the live link, never a clip. The approval lives in the unit file because if it is not in the JSON it does not exist. approval/sha is the pre-stamp live sha he watched: the stamp commit changes the file, so it can never be the sha of the file that holds it. Before claiming, run the ready_when command; non-zero → do not claim, the instance stays HELD with `held_on` = the line printed. Formats are defined in plans/core/jobs/stamp_check.py.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. json_score_<sha>.md (score, gaps)
2. /unit/approval/log and the feedback files it names (last_seen_sha = the newest entry's sha, else none)
3. the live link at the sha
4. the injected standards groups (each change line and feedback item cites the id it touches)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write the packet (sha, last_seen_sha, score exactly the json_score_<sha>.md score (>= 80, stamp_check packet --stage 80 --score-file pins it; a score-3 packet refuses), voice_note naming an existing non-empty .mp3, live_ref header and a live link naming that live_ref or the sha (an unrelated link refuses; header keys exactly once, duplicates refuse), one `- [S:<id>|none]` line per change, at most two `Q:` lines) and send the live link with the voice note (audio A1) (2 min); then move RUNNING → BLOCKED → HELD with `held_on: Hadi verdict on <sha>` and `held_since` stamped, and commit the packet with a BLOCKED note. The wait is HELD, never RUNNING: it leaves the kill clock (queue-measured `held_minutes`), 0 own minutes.
3. On his answer: HELD → CLAIMABLE → the same lead re-claims the same instance (new kill_at). Append one /unit/approval/log entry {sha, stage 80, score, verdict STAMP|REJECT, hadi_ref, feedback: HADI_FEEDBACK_<instance_id>.md, at}; on STAMP set /unit/approval stage 80 (integer), sha, score, hadi_ref (2 min).
4. Write the feedback file: header equal to the entry, his exact words as `>` lines, one `- [S:<id>|none]` item per note (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` plus create-only inbox notes; in the unit file only /unit/approval changes (diff-scope inside stamp_check unit-approval), where keys may be created.
- packet: 40-hex sha, last_seen_sha, score == json_score_<sha>.md score and >= 80 (packet --stage 80 --score-file), header keys exactly once (duplicate score lines refuse), existing non-empty .mp3 voice note, live link naming the sha or the packet live_ref header (unrelated real-host link refuses), tagged change lines, at most two questions (stamp_check packet)
- the seal adds exactly one log entry (earlier entries untouched): this sha, integer stage 80, integer score, entry score pinned to json_score_<sha>.md (unit-approval --score-file; entry 100 vs file 80 refuses), STAMP (>= 80) or REJECT at the honest score (Hadi may reject an 85; verdict is his call, separate from the machine score, and seals without falsifying it below 80), a new message-id hadi_ref, this instance's feedback file; STAMP mirrors stage/sha/score/hadi_ref, REJECT leaves them unchanged; nothing outside /unit/approval changed; a stage-100 unit is never touched; sha is on the live branch (stamp_check unit-approval)
- feedback header equals the entry; his exact words quoted; every item tagged (stamp_check feedback)
- seal commit carries Hadi-Ref equal to the entry (stamp_check trailer)
- submit note verdict/sha/score exactly one line each and equal to the stage-80 /unit/approval/log entry for this sha (stamp_check unit-note; sha deadbeef / score 999 refuse)

## 5. Report + git stamp
Subject: `<instance_id> Hadi stamp unit JSON`
Trailers: `Job-Type: UNIT-STAMP80@v5` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: seal commit adds trailer `Hadi-Ref: <hadi_ref>` equal to the recorded verdict (checked by stamp_check trailer); the review commit carries the same trailer (commit_check, hadi_verdict).

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Hadi does not answer: the instance stays HELD on his verdict; the kill clock does not run.
- Hadi scores below 80: the REJECT log entry and itemised feedback are the sealed outcome (DONE); OPS-INSTANCE-CREATE mints one UNIT-APPLY per item with parent_instance = this instance, then UNIT-SCORE on the new live sha and a new UNIT-STAMP80 instance through readiness.
- hadi_ref is format-checked (stamp_check) and must agree across the record, the feedback header and the seal trailer; no git-side store of Hadi's messages exists, so the non-maker reviewer opens that message id in the chat transcript and confirms the score before DONE.
