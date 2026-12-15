---
type_id: IMG-GENERATE
title: "Generate one image for one planned asset from the stable prompt"
group: asset
subgroup: image
version: 8
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "image", "generate"]
ready_when: "the ASSET-PLAN instance DONE at its sha carries a row of medium image with its PDF panel cite AND the visual standards carry image_min_px, image_min_std and image_provenance_keys AND the stable prompt file exists at sha"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "standard or stable prompt missing (STOP); a registered approved image already fits (reuse); the row needs real 3D geometry (that is BL-* work, never a flat image)"
inputs: ["asset plan row", "the PDF panel it cites", "stable style prompt", "visual standards{}"]
output: "one image file at least render-frame size plus provenance (prompt, model, seed or id, plan row, panel cite) under the video assets folder"
estimated_minutes: 14
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "every asset_check passes; a non-maker puts the image beside its PDF panel, scores it out of 10 with a one-line critique, and the image is attached to any report at whatever score; below 8 the reviewer rejects and the job redoes with the critique (three tries, then escalate) Reviewer proves the recorded prompt was the prompt sent and the subject matches panel_cite."
film_or_system: film
skills_to_load: []
standards_groups: ["visual"]
instance_fill: ["scope.asset", "scope.scene", "source=[ASSET-PLAN row @sha, cited PDF panel @sha, stable prompt file @sha]", "target_files=[plans/job_instances/<instance_id>.md, <image_file>, <provenance_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "target_files=[<image_file>, <provenance_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]"]
info_flow: "PDF->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <image_file> --min-w <image_min_w> --min-h <image_min_h>"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py content <image_file> --min-std <image_min_std>"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py still-ext <image_file>"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha <provenance_file> prompt_base_sha <stable_prompt_file>"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py provenance <provenance_file> --require <image_provenance_keys>"}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"grep -qF 'plan_row: <plan_row>' <provenance_file> && grep -qF 'cite: <panel_cite>' <provenance_file> && grep -Eq '^content_words: [^[:space:]]' <provenance_file>\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "bash -c \"grep -qw '<instance_id>' plans/hq/<lead_inbox>/<instance_id>-submit.md && grep -qw '<asset_id>' plans/hq/<lead_inbox>/<instance_id>-submit.md\""}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"p=\\$(grep -m1 '^prompt:' <provenance_file>) && for w in <content_words>; do echo \\\"\\$p\\\" | grep -qiw \\\"\\$w\\\" || exit 1; done\""}]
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
3. Generate; pick the best of up to 3; save at frame size (5 min).
4. Write provenance tied to plan row and panel cite, recording the exact prompt sent in its `prompt:` field; run every check (dims, content, still-ext so codec matches the .png extension, prompt sha, provenance, content words inside the recorded prompt field); hand to ASSET-REGISTER (5 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (asset files, job file, inbox note); asset job: no JSON file is written, so no `target_paths` apply.
- size at least image_min_px
- every provenance key non-empty
- stable prompt unchanged except content words (prompt_base_sha matches the stable prompt file)
- image has real content (std ≥ image_min_std)
- codec matches the .png extension (still-ext; png bytes named .mp4 refuse)
- every content word appears in the recorded `prompt:` field itself, not merely somewhere in provenance

## 5. Report + git stamp
Subject: `<instance_id> image generated`
Trailers: `Job-Type: IMG-GENERATE@v8` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Three tries miss the panel: ESCALATE with the best try, its honest score and critique; never submit below 8.
