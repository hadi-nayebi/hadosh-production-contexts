---
type_id: REV-FRAME-PROOF
title: "Prove one rendered frame matches its approved still and panel"
group: review
subgroup: frame
version: 1
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["review", "frame", "proof"]
ready_when: "a clip or still is registered with its approved reference still AND the plan row names the frame time and panel AND the visual standards carry render_ref_min_ssim and image_min_std"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "no approved reference still exists (BL-STILL first); the question is motion or story (REV-PHONE-WATCH); the reviewer made the render"
inputs: ["registered clip/still @sha", "approved reference still @sha", "asset plan row", "visual standards{}"]
output: "one proof file: extracted frame, ssim value, content result, verdict pass/change with defects named"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the proof format gate passes; a second non-maker opens the extracted frame beside the panel"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.asset", "scope.scene", "source=[clip @sha, reference still @sha]", "target_files=[<proof_file>, <frame_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={proof_file=<unit_dir>/frame_proof_<asset_id>.md, frame_file=<unit_dir>/frame_<asset_id>.png, clip_file=asset_registry.clip.path, ref_still=asset_registry.still.path, ref_still_at_s=asset_registry.still.frame_s, render_ref_min_ssim=standards.visual.render_ref_min_ssim, image_min_std=standards.visual.image_min_std, lead_inbox}"]
info_flow: "review"
compartment: scene
deliverables: [{"kind": "file", "path": "<frame_file>", "check": "python3 plans/core/jobs/asset_checks.py content <frame_file> --min-std <image_min_std>"}, {"kind": "file", "path": "<clip_file>", "check": "python3 plans/core/jobs/asset_checks.py ssim <clip_file> <ref_still> --at <ref_still_at_s> --min <render_ref_min_ssim>"}, {"kind": "file", "path": "<proof_file>", "check": "bash -c \"grep -Eq '^ssim: [0-9.]+$' <proof_file> && grep -Eq '^verdict: (pass|change)$' <proof_file> && { grep -q '^verdict: pass$' <proof_file> || grep -Eq '^defect: .+ fix: [A-Z][A-Z-]+$' <proof_file>; }\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# REV-FRAME-PROOF — Prove one rendered frame matches its approved still and panel

## 1. Start
One frame, proven. The frame is extracted from the registered file, never re-rendered for the proof.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the registered clip and reference still
2. the plan row and panel
3. visual standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Record the fresh head sha; extract the frame at the still time (2 min).
3. Run content and ssim checks; put the frame beside its panel (3 min).
4. Write the proof file with ssim value and verdict (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- frame extracted from the registered file at the named time
- ssim at or above render_ref_min_ssim, value recorded
- change verdict names each defect with its fixing type

## 5. Report + git stamp
Subject: `<instance_id> frame proven`
Trailers: `Job-Type: REV-FRAME-PROOF@v1` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Frame does not resemble the approved still: verdict change, defect names VID-BLENDER-RENDER or BL-LIGHT-CAMERA; never lower the ssim bar to pass.
