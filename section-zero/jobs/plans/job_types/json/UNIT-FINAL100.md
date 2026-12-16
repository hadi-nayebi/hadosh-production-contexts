---
type_id: UNIT-FINAL100
title: "Bring a stamped unit to a real 99, record Hadi's 100 and lock the unit"
group: json
subgroup: hadi-gate
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["json", "unit", "hadi", "final", "lock"]
ready_when: "python3 plans/core/jobs/stamp_check.py ready-unit --unit-file <unit_file> --sha <sha> --stage 100 --score-file <unit_dir>/json_score_<sha>.md (--prev-unit-file <prev_unit_file> | --first-unit) --live-ref <live_ref> exits 0 (integer approval stage 80, not at 100, UNIT-SCORE >= 99 on this exact live sha, sha on the live branch, no stage-100 verdict on it, previous unit in story order approval stage exactly integer 100 unless first_unit (prev at 80 refuses at the lock gate)) AND `python3 plans/core/jobs/jobs.py children <stamp_instance> --all-done --expect-types <children_expect>` exits 0 (children_expect = UNIT-APPLY,UNIT-AUDIO-POLISH, or UNIT-AUDIO-POLISH alone when applied_note_count is 0: a stamp-80 with zero feedback notes mints no UNIT-APPLY and must still become ready)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "either ready command exits non-zero (it names the reason); another instance holds this unit"
inputs: ["live unit file at the 40-hex live sha (UNIT-APPLY, UNIT-AUDIO-POLISH)", "/unit/approval at stage 80 + its feedback file (UNIT-STAMP80)", "json_score_<sha>.md >= 99 (UNIT-SCORE)", "UNIT-APPLY and UNIT-AUDIO-POLISH instances under the stamp instance (jobs.py children)", "previous unit file /unit/approval (its UNIT-STAMP80 or UNIT-FINAL100) or first_unit"]
output: "a packet file and one new /unit/approval/log entry with his stage-100 verdict on the pre-stamp live sha; on FINAL /unit/approval stage 100 (integer), sha, score, hadi_ref and locked true"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "every deliverable check exits 0 (packet score pinned to the score file and 99 floor, submit note pinned to the stage-100 log entry, ready-unit reads prev-unit-file at stage 100); the reviewer opens the hadi_ref message and confirms his 100; review commit carries Hadi-Ref; strict known-key packet/feedback/score-file/note/trailer formats, packet link bound to the minted live_url and change tags validated against the injected standards ids, strict duplicate-key unit JSON with exact approval/log records and type-sensitive diff, prev locked FINAL and own STAMP log required, unit-note result bound to the verdict, zero-notes packet shape; stamp_check variant-home exits 0 on the unit file (planted beat-level variants, alts key, unit-06-v2.json fork file and a second file with the same unit.id refuse)"
film_or_system: film
skills_to_load: []
standards_groups: ["transcript", "audio", "visual", "structure"]
instance_fill: ["scope.unit", "resolve={prev_unit_file or first_unit, unit_file, unit_dir, sha = the 40-hex live-branch commit Hadi watches, taken before the stamp commit, live_ref, live_url=<exact live URL Hadi watches, packet link equals it>, standards_ids=<csv of injected standards group ids>, children_expect=<UNIT-APPLY,UNIT-AUDIO-POLISH or UNIT-AUDIO-POLISH when applied_note_count=0>, stamp_instance = the unit's DONE UNIT-STAMP80 instance with a STAMP entry, lead_inbox, instance_id, last_seen_sha=<stamp-80 sha from /unit/approval, never none at stage 100>, applied_note_count=<count of applied UNIT-APPLY notes, one packet change line each>}", "source=[<unit_file> @<sha> (UNIT-APPLY|UNIT-AUDIO-POLISH), <unit_dir>/json_score_<sha>.md (UNIT-SCORE), children of <stamp_instance> (UNIT-APPLY, UNIT-AUDIO-POLISH), <prev_unit_file> (UNIT-STAMP80|UNIT-FINAL100) unless first_unit]", "target_files=[plans/job_instances/<instance_id>.md, <unit_file>, <unit_dir>/HADI_PACKET_<instance_id>.md, <unit_dir>/HADI_FEEDBACK_<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_paths=[/unit/approval]", "may_create_paths=[/unit/approval]"]
info_flow: "review"
compartment: unit
ab_role: none
ab_existing: record
deliverables: [{"kind": "file", "path": "<unit_dir>/HADI_PACKET_<instance_id>.md", "check": "python3 plans/core/jobs/stamp_check.py packet --file <unit_dir>/HADI_PACKET_<instance_id>.md --kind unit --sha <sha> --max-questions 2 --stage 100 --score-file <unit_dir>/json_score_<sha>.md --last-seen-sha <last_seen_sha> --expect-change-lines <applied_note_count> --live-url <live_url> --standards-ids <standards_ids>"}, {"kind": "json_path", "path": "<unit_file>#/unit/approval", "check": "python3 plans/core/jobs/stamp_check.py unit-approval --unit-file <unit_file> --sha <sha> --stage 100 --base-rev seal:<instance_id> --feedback <unit_dir>/HADI_FEEDBACK_<instance_id>.md --live-ref <live_ref> && python3 plans/core/jobs/stamp_check.py variant-home --unit-file <unit_file>"}, {"kind": "file", "path": "<unit_dir>/HADI_FEEDBACK_<instance_id>.md", "check": "python3 plans/core/jobs/stamp_check.py feedback --file <unit_dir>/HADI_FEEDBACK_<instance_id>.md --kind unit --sha <sha> --stage 100 --standards-ids <standards_ids>"}, {"kind": "file", "path": "<unit_file>", "check": "python3 plans/core/jobs/stamp_check.py trailer --base-rev seal:<instance_id> --file <unit_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require verdict,sha,score,result --words result:3 --no-failed --exact-keys && python3 plans/core/jobs/stamp_check.py unit-note --file plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --unit-file <unit_file> --sha <sha> --stage 100 --strict-note"}]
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

# UNIT-FINAL100 — Bring a stamped unit to a real 99, record Hadi's 100 and lock the unit

## 1. Start
After his 80 and every note applied, show Hadi the real 99 on the live link for his last 1%. On his 100 the unit is locked: later changes enter only as A/B variants, and the only variant home is /unit/variants in this same unit file (one entry per variant set opened by a DONE AB-SPEC, overrides addressed by beat/scene id); a fork copy of the unit file or variant data anywhere else is refused (AB_MODEL F4). approval/sha is the pre-stamp live sha he watched. Before claiming, run both ready_when commands; non-zero → do not claim, the instance stays HELD with `held_on` = the line printed. The next unit's UNIT-STAMP80 and LIVE-PROMOTE read the lock through their own readiness; nothing is fired from here.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. /unit/approval/log and every feedback file it names
2. json_score_<sha>.md (>= 99)
3. UNIT-APPLY and UNIT-AUDIO-POLISH reports under the stamp instance
4. the injected standards groups

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write the packet (sha, last_seen_sha = the stamp-80 sha, score exactly the json_score_<sha>.md score (>= 99, stamp_check packet --stage 100 --score-file pins it; a score-3 packet refuses), voice_note naming an existing non-empty .mp3, link equal to live_url, one `- [S:<id>|none]` line per applied note with <id> in standards_ids (or the single `- [S:none] no applied notes ...` line when applied_note_count is 0), at most two `Q:`) and send the live link with the voice note (audio A1) (2 min); then move RUNNING → BLOCKED → HELD with `held_on: Hadi verdict on <sha>` and `held_since` stamped, and commit the packet with a BLOCKED note. The wait is HELD, never RUNNING: it leaves the kill clock (queue-measured `held_minutes`), 0 own minutes.
3. On his answer: HELD → CLAIMABLE → the same lead re-claims the same instance (new kill_at). Append one /unit/approval/log entry {sha, stage 100, score, verdict FINAL|REJECT, hadi_ref, feedback, at}; on FINAL set stage 100 (integer), sha, score, hadi_ref and locked true (JSON boolean) (2 min).
4. Write the feedback file: header equal to the entry and his exact words (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` plus create-only inbox notes; in the unit file only /unit/approval changes (diff-scope inside stamp_check unit-approval), where keys may be created.
- packet on this sha: score == json_score_<sha>.md score and >= 99, existing non-empty .mp3 voice note, real-host live link (stamp_check packet --stage 100 --score-file)
- the seal adds exactly one log entry: this sha, integer stage 100, FINAL with score 100 or REJECT below 100, a new message-id hadi_ref; base stage was integer 80; FINAL mirrors stage 100/sha/score/hadi_ref with locked exactly true (100.0, 1 and "true" refused); REJECT leaves the mirror unchanged; nothing outside /unit/approval changed; sha on the live branch (stamp_check unit-approval)
- feedback header equals the entry; his exact words quoted (stamp_check feedback)
- seal commit carries Hadi-Ref equal to the entry (stamp_check trailer)
- submit note verdict/sha/score exactly one line each and equal to the stage-100 /unit/approval/log entry for this sha (stamp_check unit-note; a note announcing a lock that never happened refuses)
- packet/feedback/score-file/submit-note/trailer strict known-key formats: duplicate keys in heading, bold, table, checkbox, indented, capitalised and equals forms, extra keys and indented change/item/question lines outside the counted set refuse; feedback deliverable bound to sha and stage 100 (sha banana refuses)
- packet link equals the minted live_url (never a self-asserted live_ref header or a 12-hex prefix on any host) and change-line standard tags validate against standards_ids (invented tags refuse)
- unit and prev-unit JSON parsed strictly; exact approval and log-entry key sets with typed mirror fields, type-sensitive diff outside /unit/approval, prev stage 100 locked with a FINAL log entry and own stage 80 with a STAMP log entry required at ready
- unit-note binds result to the recorded verdict with --strict-note and the note carries --no-failed --exact-keys (FAILED/REJECTED-not-locked/banana results beside verdict FINAL refuse)
- zero-feedback-notes path reachable: UNIT-APPLY optional in the children ready gate when applied_note_count is 0 and the packet accepts the explicit no-notes change line at expect-change-lines 0
- one variant home: stamp_check variant-home refuses variants/alts/forks keys anywhere but /unit/variants, a /unit/variants that is not a list of sets each with set_id+spec_ref+hadi_ref, a fork-named sibling (<stem>-v2/_alt/-fork/-B.json) and any second JSON file in the unit dir carrying the same unit.id (AB_MODEL F4)

## 5. Report + git stamp
Subject: `<instance_id> Hadi final unit JSON`
Trailers: `Job-Type: UNIT-FINAL100@v7` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: seal commit adds trailer `Hadi-Ref: <hadi_ref>` equal to the recorded verdict (checked by stamp_check trailer); the review commit carries the same trailer (commit_check, hadi_verdict).

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Hadi does not answer: the instance stays HELD on his verdict; the kill clock does not run.
- Hadi below 100: the REJECT entry and itemised feedback are the sealed outcome; stage stays 80; OPS-INSTANCE-CREATE mints one UNIT-APPLY per item with parent_instance = this instance, then UNIT-SCORE and a new UNIT-FINAL100 instance through readiness.
- Lock enforcement: `stamp_check.py lock-guard BEFORE AFTER` refuses any change to a locked unit outside /unit/approval/log and /unit/variants, the single variant home (selftested; stamp_check variant-home refuses every other home and fork files); wiring it into commit_check for every commit is owed (Ravi). Until wired, the lock is checked by the reviewer of every later commit on that unit file, and LIVE-PROMOTE treats a lock-guard refusal as BLOCKED.
- hadi_ref is format-checked (stamp_check) and must agree across the record, the feedback header and the seal trailer; no git-side store of Hadi's messages exists, so the non-maker reviewer opens that message id in the chat transcript and confirms the score before DONE.
