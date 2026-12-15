---
type_id: VID-EDIT
title: "Cut one video clip to the planned in/out and size"
group: asset
subgroup: video
version: 9
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "video", "edit"]
ready_when: "the ASSET-PLAN instance DONE at its sha carries the row (planned length, frame size, panel cite) AND the source clip is registered approved with width, height and duration (VID-FIND or VID-BLENDER-RENDER instance DONE) AND the visual standards carry image_min_std, video_check_samples (V11) and edit_segment_min_ssim (V13)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "source clip not registered approved; the edit would need new footage (re-plan to VID-FIND or VID-BLENDER-RENDER); timing would be set here (timing is a JSON anchor, never baked into the clip)"
inputs: ["registered source clip @sha", "asset plan row", "visual standards{}"]
output: "one edited clip (in/out, crop, scale only) at frame size with real content, plus an edit record naming the source sha and the exact edit; the clip carries no timing decisions"
estimated_minutes: 13
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "every check passes; the moment chosen against the panel is reviewer-only (like burned-in text): a non-maker plays the clip once beside its panel and confirms right content, no black frames, no burned-in text. Speed, segment-vs-record, crop, command and streams are mechanical"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.asset", "scope.scene", "source=[source clip @sha, asset plan row + panel cite @sha]", "target_files=[<clip_file>, <edit_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={asset_id=asset_plan.row.asset_id, clip_file=<video assets dir>/video/<asset_id>.mp4, edit_record=<video assets dir>/video/<asset_id>.edit.yaml, clip_min_s=asset_plan.row.min_s, clip_max_s=asset_plan.row.max_s, frame_w=asset_plan.row.frame_w, frame_h=asset_plan.row.frame_h, source_clip=asset_registry.source.path, source_dur_s=asset_registry.source.duration_s, source_w=asset_registry.source.width, source_h=asset_registry.source.height, image_min_std=standards.visual.image_min_std, video_check_samples=standards.visual.video_check_samples, edit_segment_min_ssim=standards.visual.edit_segment_min_ssim, lead_inbox}; in_s/out_s are chosen in step 2 and live only in the edit record (checks read them from there; never minted)"]
info_flow: "PDF->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py duration <clip_file> --min <clip_min_s> --max <clip_max_s>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <clip_file> --min-w <frame_w> --min-h <frame_h> --exact"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py content <clip_file> --min-std <image_min_std> --samples <video_check_samples>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py motion <clip_file> --samples <video_check_samples>"}, {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py provenance <edit_record> --require source_sha,in_s,out_s,scale,ffmpeg_cmd"}, {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py record-values <edit_record> --numeric in_s:0:<source_dur_s>,out_s:0:<source_dur_s> --pattern scale=^<frame_w>x<frame_h>$"}, {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py edit-record-strict <edit_record> <clip_file> --source <source_clip> --source-dur <source_dur_s> --source-w <source_w> --source-h <source_h>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py segment-match <source_clip> <clip_file> --record <edit_record> --samples <video_check_samples> --min <edit_segment_min_ssim>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py streams <clip_file> --video 1 --audio 0 --other 0"}, {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <edit_record> source_sha <source_clip>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3 && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'next=ASSET-REGISTER'"}]
hadi_verdict: false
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

# VID-EDIT — Cut one video clip to the planned in/out and size

## 1. Start
In/out, crop and scale only. Speed, holds and placement are JSON decisions; never bake them into the file.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the source clip and its registry row
2. the plan row
3. visual standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Pick in_s/out_s against the panel; write them into the edit record (2 min).
3. Cut, crop, scale to exactly frame_w x frame_h with one command `ffmpeg -ss <in_s> -i <source_clip> -t <out-in> -vf [crop=w:h:x:y,]scale=<frame_w>:<frame_h> -an <clip_file>` (whole argv allowlist: exactly one -i, one -ss, one -t/-to, -vf crop/scale only, -an; -pix_fmt only if equal to the source pixel format; -stream_loop/-itsoffset/-map/second -i and any other flag refused by edit-record-strict), recorded verbatim with crop, scale and the full source sha (5 min).
4. Run every check (duration, exact dims, content, motion, edit record strict, segment match, streams, full source sha); the note names `next: ASSET-REGISTER` (4 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (asset files, job file, inbox note); asset job: no JSON file is written, so no `target_paths` apply.
- length within the plan row bounds
- exact frame size (aspect follows; never stretched)
- real content in every sampled frame; clip moves and never loops
- edit record: in/out inside the source duration, out-in equals clip duration, crop none (then no command crop) or exactly the command crop, x/y non-negative, rectangle inside source frame; crop/scale args exactly numeric w:h:x:y / w:h, extra parameters (flags, out_range) refuse; recorded input/output resolved paths equal source/clip paths, not basenames; duplicate record keys and out_s<=in_s refuse in every record checker, and the recorded ffmpeg argv is allowlisted whole: exactly one -i (the source), one -ss in_s, one -t/-to out_s, output is the clip, -vf holds only crop and scale (each at most once), -an; -pix_fmt refused unless equal to the source pixel format, and -stream_loop, -itsoffset, -map, a second -i, -filter_complex/-lavfi/-af and any other flag refused
- clip matches the source at in_s + t at every sampled point (segment-match): a speed change or another segment fails
- exactly one video stream, no audio, no other stream
- edit record carries the full source sha
- inbox note names the instance, the result and next: ASSET-REGISTER

## 5. Report + git stamp
Subject: `<instance_id> clip edited`
Trailers: `Job-Type: VID-EDIT@v9` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Source too short or wrong content: HELD on the source row; never stretch or loop to fit.
