---
type_id: REV-PHONE-WATCH
title: "Phone watch proof"
group: review
subgroup: playback
version: 6
status: draft-for-review
kind: atomic
children: []
owner: lane
role: reviewer
default_lane: reviewer
ready_when: "depends_on UNIT-SCORE instance DONE at sha; live_sha pinned from UNIT-SCORE source build on live_branch; watcher_run != maker_run; phone_width_px (mint refuses outside 320-480, a phone width), min_caption_px, unit_duration_s and standard_ids (exact injected visual/audio standard id list) minted"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope"
do_not_pick_when: "held_on input missing, frozen span, watcher_run == maker_run, live_branch head != live_sha"
filter_tags: [review, reviews]
side_chats: [reviewer]
inputs: ["UNIT-SCORE DONE at sha","live_branch + live_sha build pin","phone_width_px 320-480, min_caption_px, unit_duration_s, standard_ids injected list"]
output: "verdict file: live_sha, watcher_run/maker_run, verdict, ISO timestamp, phone width, caption size, watched duration, defects[] (empty only on pass), repairs[] on fail"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: "non-maker re-runs deliverable checks and spot-watches each defect timestamp_s at phone width; pass only if verdict and defects reproduce"
film_or_system: film
skills_to_load: []
standards_groups: [visual, audio]
instance_fill: [objective, source, scope, target_files, target_paths, verdict_file, live_sha, live_branch, watcher_run, maker_run, phone_width_px, min_caption_px, unit_duration_s, standard_ids, lead_inbox]
compartment: unit
info_flow: "review"
deliverables: [{"kind": "verdict", "path": "<verdict_file>", "check": "jq -e --arg sha '<live_sha>' --arg watcher '<watcher_run>' --arg maker '<maker_run>' --argjson width <phone_width_px> --argjson cap <min_caption_px> --argjson dur <unit_duration_s> --argjson std '<standard_ids>' '.live_sha==$sha and .watcher_run==$watcher and .maker_run==$maker and $watcher!=$maker and (.verdict==\"pass\" or .verdict==\"fail\") and (.timestamp|test(\"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$\")) and ((.timestamp|fromdateiso8601) <= now) and (.phone_width_px==$width and $width>=320 and $width<=480) and (.caption_min_px|type==\"number\") and (if .verdict==\"pass\" then .caption_min_px>=$cap else true end) and (.duration_watched_s|type==\"number\" and .>=$dur) and (.defects|type==\"array\") and (if .verdict==\"pass\" then (.defects|length)==0 else (.defects|length)>0 and (.repairs|type==\"array\" and length>0) end) and (all(.defects[]; (.timestamp_s|type==\"number\" and .>=0 and .<=$dur) and (.kind|type==\"string\" and length>0) and (.note|type==\"string\" and length>=10) and (.standard_id as $s | $std|index($s) != null)))' <verdict_file> && { jq -e '.verdict==\"pass\"' <verdict_file> >/dev/null || for id in $(jq -r '.repairs[]' <verdict_file>); do python3 plans/core/jobs/jobs.py children <instance_id> | awk -v id=\"$id\" '$1==id{f=1} END{exit !f}' || exit 1; done; }"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/container_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --keys result,verdict && grep -qx \"instance: <instance_id>\" plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -qx \"verdict: $(jq -r .verdict <verdict_file>)\" plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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
# REV-PHONE-WATCH — Phone watch proof
## 1. Start
Phone watch proof. Ready when: UNIT-SCORE DONE at sha and live_sha pinned from its source build on live_branch. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work. Mint refuses unless target_files contains <verdict_file> and plans/hq/<lead_inbox>/<instance_id>-submit.md, and sets estimated_minutes = ceil(unit_duration_s/60)+3 re-bucketed to 5/10/20/30/60 with kill_at_minutes = 2x bucket (unit over 57 min: HELD, split the watch).
## 2. Context
Instance front matter; playable build at live_sha on live_branch; injected visual/audio standards (cite standard_id per defect; legibility and caption criteria are the minted phone_width_px/min_caption_px tokens); template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: python3 plans/core/jobs/jobs.py claim <instance_id> --by <watcher_run> on fresh head; refuse if watcher_run == maker_run or live_branch head != live_sha. (~1 min)
2. Watch the whole unit at phone_width_px: legibility, caption size (record caption_min_px), audio feel; record duration_watched_s and every defect as {timestamp_s, kind, note, standard_id}; on fail mint fix instances as children of <instance_id> and list them in repairs — a fail with no routed fix does not seal. (7 min assumed for a 5-minute unit: unit_duration_s/60 + 2; mint re-estimates per Start, estimate 9 = 1+7+1)
3. Re-verify live_branch head still equals live_sha (moved head: HELD, verdict is stale); seal: python3 plans/core/jobs/jobs.py seal <instance_id> --output <verdict_file>; write hq note with exact lines 'instance: <instance_id>', 'verdict: <pass|fail>' matching the verdict file, and 'result: <words>'; read both files back at the new remote head before reporting. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files, which must contain <verdict_file> and the hq note; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- Deliverable check exits 0: live_sha/watcher/maker pinned and distinct, ISO timestamp, phone width and caption criteria met on pass, full duration watched, defects empty only on pass and each defect timestamped inside the unit, fail repairs confirmed by jobs.py children <instance_id>.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:REV-PHONE-WATCH@v6 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at kill_at_minutes (= 2x the minted bucket from section 1, never a hardcoded 20): never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
