---
type_id: IMG-GENERATE
title: "Generate one image for one planned asset from the stable prompt"
group: asset
subgroup: image
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "image", "generate"]
ready_when: "an asset plan row of medium image with its PDF panel cite exists AND the visual standards carry image_min_px and image_provenance_keys AND the stable prompt for this style exists"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "standard or stable prompt missing (STOP); a registered approved image already fits (reuse); the row needs real 3D geometry (that is BL-* work, never a flat image)"
inputs: ["asset plan row", "the PDF panel it cites", "stable style prompt", "visual standards{}"]
output: "one image file at least render-frame size plus provenance (prompt, model, seed or id, plan row, panel cite) under the video assets folder"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "both asset_checks pass; a non-maker puts the image beside its PDF panel, scores it out of 10 with a one-line critique, and the image is attached to any report at whatever score"
film_or_system: film
skills_to_load: []
standards_groups: ["visual"]
instance_fill: ["scope.asset", "scope.scene", "target_files=[<image_file>, <provenance_file>]", "resolve={image_file=<video assets dir>/images/<asset_id>.png, provenance_file=<video assets dir>/images/<asset_id>.provenance.yaml, image_min_w=standards.visual.image_min_px[0], image_min_h=standards.visual.image_min_px[1], image_provenance_keys=standards.visual.image_provenance_keys, image_min_std=standards.visual.image_min_std, prompt_diff=<provenance_file>, lead_inbox}"]
info_flow: "PDF->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <image_file> --min-w <image_min_w> --min-h <image_min_h>"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py content <image_file> --min-std <image_min_std>"}, {"kind": "file", "path": "<prompt_diff>", "check": "python3 plans/core/jobs/asset_checks.py provenance <provenance_file> --require prompt_base_sha,content_words"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py provenance <provenance_file> --require <image_provenance_keys>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -f plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# IMG-GENERATE — Generate one image for one planned asset from the stable prompt

## 1. Start
One stable prompt per style; change only the content words for this row. A flat image never stands in for 3D geometry.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the plan row and its PDF panel
2. the stable prompt file
3. visual standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write the content words from the panel into the stable prompt (2 min).
3. Generate; pick the best of up to 3; save at frame size (4 min).
4. Write provenance; run both checks; hand to ASSET-REGISTER (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- size at least image_min_px
- every provenance key non-empty
- stable prompt unchanged except content words
- image has real content (std ≥ image_min_std); provenance records the stable prompt's sha and the content words used, so a changed prompt is visible

## 5. Report + git stamp
Subject: `<instance_id> image generated`
Trailers: `Job-Type: IMG-GENERATE@v2` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Three tries miss the panel: SUBMIT the best with its honest score and critique; the reviewer decides redo vs IMG-EDIT.
