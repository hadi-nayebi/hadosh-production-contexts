---
type_id: BEAT-TEXT-FILL
title: "Fill beat text+captions"
group: json
subgroup: production
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on BEAT-CREATE, AUD-WORD-ONSETS and BEAT-AUDIO-LINK instances DONE at shas; locked transcript present at sha; HELD until transcript extractor checker is built (plan job)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["BEAT-CREATE DONE at sha","locked transcript at sha","AUD-WORD-ONSETS and BEAT-AUDIO-LINK DONE at shas"]
output: "beat text exact from transcript; captions word-for-word at most 20 chars per second"
estimated_minutes: 5
size_bucket: 5
kill_at_minutes: 10
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [transcript, structure, audio]
instance_fill: [objective, source, scope, target_files, target_paths, unit_file, before_file, beat_id, caption_file, lead_inbox]
compartment: beat
info_flow: "transcript"
deliverables: [{"kind": "beat_text", "path": "<unit_file>", "check": "jq -e --arg id <beat_id> '[.unit.beats[]|select(.id==$id)]|length==1 and (.[0].text|type==\"string\" and length>0)' <unit_file>"}, {"kind": "no_duplicate_beats", "path": "<unit_file>", "check": "python3 plans/core/jobs/json_checks.py ids <unit_file> /unit/beats --equal <beat_ids_file>"}, {"kind": "diff_scope", "path": "<unit_file>", "check": "python3 plans/core/jobs/json_checks.py diff-scope --before <before_file> --after <unit_file> --paths '[\"/unit/beats/<beat_idx>/text\"]' --require-change"}, {"kind": "captions", "path": "<caption_file>", "check": "test -s <caption_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result"}]
git_schema: {}
written_by: Noema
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
done_at: ""
own_minutes: ""
attempts: 0
writer: Noema
reviewer_writer: Ravi
---
# BEAT-TEXT-FILL — Fill beat text+captions
## 1. Start
Fill beat text+captions. Ready when: transcript locked. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. HELD on transcript extractor checker (plan job: beat narration from locked transcript by beat id, strip parentheticals, compare .unit.beats[].text; no free-text transcript_text fill — deleted). Text home is .unit.beats[].text (SCHEMA-CHANGE text field); no key added or removed. Captions deliverable is HELD on caption px/cps checker (word-for-word, chars-per-second from injected transcript standards) until built; test -s is presence only, never claimed as proof.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. fill transcript text caption timing anchors CPS/size checks. (~3 min)
3. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- text exact; captions >=34px CPS<=20.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:BEAT-TEXT-FILL@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 10 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
