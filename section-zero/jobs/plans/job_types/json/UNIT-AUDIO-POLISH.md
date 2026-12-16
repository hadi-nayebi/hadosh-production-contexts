---
type_id: UNIT-AUDIO-POLISH
title: "Polish pauses vs visuals 80-99"
group: json
subgroup: production
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: "depends_on UNIT-STAMP80, BEAT-CHOREO-ADD and BEAT-VISUAL-ADD instances DONE at shas"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, maker would review own work"
filter_tags: [json, execute, transcript-or-pdf-ready]
side_chats: [builder, reviewer]
inputs: ["UNIT-STAMP80 DONE at sha","BEAT-CHOREO-ADD and BEAT-VISUAL-ADD DONE at shas"]
output: "pause-only diff (lead_s/tail_s); machine gap/onset proof recorded, reviewer listen sample; no word or clip changed; Hadi ear never a gate"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "sample 5 claims from report; pass only if <=1/5 wrong, with evidence"
film_or_system: film
skills_to_load: []
standards_groups: [structure, audio]
instance_fill: [objective, source, scope, target_files, target_paths, unit_file, before_file, pause_record, lead_inbox, source_sha, pause_min_s, pause_max_s, onset_record]
compartment: unit
info_flow: "ops"
deliverables: [{"kind": "pause_only", "path": "<unit_file>", "check": "jq -e -n --slurpfile b <before_file> --slurpfile a <unit_file> --argjson lo <pause_min_s> --argjson hi <pause_max_s> 'def strip: .unit.beats|=map(.audio|=del(.lead_s,.tail_s)); ($b[0]|strip)==($a[0]|strip) and ([$b[0].unit.beats[].id]==[$a[0].unit.beats[].id]) and all($a[0].unit.beats[]; (.audio.lead_s|type==\"number\" and .>=$lo and .<=$hi) and (.audio.tail_s|type==\"number\" and .>=$lo and .<=$hi)) and any(range(0;$a[0].unit.beats|length); ($b[0].unit.beats[.].audio.lead_s!=$a[0].unit.beats[.].audio.lead_s) or ($b[0].unit.beats[.].audio.tail_s!=$a[0].unit.beats[.].audio.tail_s))'"}, {"kind": "pause_record", "path": "<pause_record>", "check": "jq -e --slurpfile b <before_file> --slurpfile a <unit_file> --argjson lo <pause_min_s> --argjson hi <pause_max_s> 'type==\"array\" and length>0 and (([.[].beat]|sort)==([range(0;$a[0].unit.beats|length)|select(($b[0].unit.beats[.].audio.lead_s!=$a[0].unit.beats[.].audio.lead_s) or ($b[0].unit.beats[.].audio.tail_s!=$a[0].unit.beats[.].audio.tail_s))|$a[0].unit.beats[.].id]|sort)) and (([.[].beat]|length)==([.[].beat]|unique|length)) and all(.[]; ((keys_unsorted|sort)==[\"after\",\"beat\",\"before\",\"gap_s\",\"picture_event\"]) and (.beat|type==\"string\" and length>0) and (.before|type==\"number\") and (.after|type==\"number\") and (.gap_s|type==\"number\") and (.picture_event|type==\"string\" and length>0) and (. as $rec | .beat as $id | ([$b[0].unit.beats[]|select(.id==$id)]|length)==1 and ([$a[0].unit.beats[]|select(.id==$id)]|length)==1 and (($rec.before-([$b[0].unit.beats[]|select(.id==$id)][0].audio|.lead_s+.tail_s))|fabs)<0.001 and (($rec.after-([$a[0].unit.beats[]|select(.id==$id)][0].audio|.lead_s+.tail_s))|fabs)<0.001 and ((($rec.gap_s-($rec.after-$rec.before))|fabs)<0.001) and $rec.after>=(2*$lo) and $rec.after<=(2*$hi) and (([[$a[0].unit.beats[]|select(.id==$id)][0]|[.visual,.choreo]|..|strings]|index($rec.picture_event))!=null)))' <pause_record>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result && grep -Eq '^result: ([^ ]+ ){4,}[^ ]+' plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# UNIT-AUDIO-POLISH — Polish pauses vs visuals 80-99
## 1. Start
Polish pauses vs visuals 80-99. Ready when: unit80 visuals present. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; locked transcript + injected standards; template/lifecycle. Nothing else needed.
 Mint rule: target_files at mint includes every deliverable path + note path, mint refuses otherwise. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <worker>` (non-zero = stop, race loser). Readback: `git show FETCH_HEAD:<path> | cmp - <path>` per target file. Note body carries `instance: <instance_id>` and `result: <...>` lines. Pause fields are /unit/beats/*/audio/lead_s and tail_s (SCHEMA-CHANGE pause_after_s alias must align before mint). HELD on pause_min_s/pause_max_s audio standards and on gap-recompute checker (plan jobs): pause_record {beat,before,after,picture_event,gap_s} shape check above is not recomputation, and listened: grep is deleted. Anchor re-check against BEAT-CHOREO-ADD/BEAT-VISUAL-ADD outputs is a review step until the gap checker lands.
## 3. Steps
1. Claim fresh-head first-commit-wins, claimed_by/at commit before work. (~1 min)
2. Read picture onsets from <onset_record> (BEAT-CHOREO-ADD/BEAT-VISUAL-ADD outputs at sha) and current lead_s/tail_s per beat from <before_file> (git show <source_sha>:<unit_file>). (~2 min)
3. Tune only audio.lead_s/audio.tail_s per beat inside [<pause_min_s>,<pause_max_s>] audio-standard bounds (missing bound = HELD, never invent); text/clip/visual byte-identical outside pause fields. (~3 min)
4. Write pause_record [{beat,before,after,picture_event,gap_s}] tied to the diff (before/after = lead+tail sums, gap_s = after-before, picture_event an exact string value under that beat's visual/choreo (field names/substrings refuse); record beat set equals exactly the changed-beat set (unchanged-only/partial coverage refuses)); machine gap proof here, reviewer listen sample in review, Hadi ear never a gate. (~2 min)
5. Seal final commit, remote readback, one-line inbox note. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- pause-only proven by strip-compare (all non-pause fields identical, word/clip/visual change refuses); pause_record typed, covers exactly the changed beats, picture_event exact visual/choreo value; info_flow ops.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:UNIT-AUDIO-POLISH@v7 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
