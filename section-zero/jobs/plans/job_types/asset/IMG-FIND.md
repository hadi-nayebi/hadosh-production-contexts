---
type_id: IMG-FIND
title: "Find one licensed existing image for one planned asset"
group: asset
subgroup: image
version: 6
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "image", "find"]
ready_when: "the ASSET-PLAN instance DONE at its sha carries a row of medium image, source find, with its PDF panel cite AND the visual standards carry image_min_px, image_min_std and the structure licence_allow list"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "standard missing (STOP); a registered approved image already fits (reuse); the row needs real 3D geometry (BL-* work) or a generated look (IMG-GENERATE)"
inputs: ["asset plan row", "the PDF panel it cites", "visual standards{}"]
output: "one found image at least frame size with real content, plus provenance (source, author, licence name/URL/proof, fit) under the video assets folder"
estimated_minutes: 14
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "every asset_check passes; a non-maker opens the licence URL and confirms the use is allowed (unclear = REJECTED), puts the image beside its panel and scores it out of 10 with a one-line critique; below 8 the reviewer rejects; wrong subject is the reviewer call (content check refuses blank and noise, not wrong subject)"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.asset", "scope.scene", "target_files=[<image_file>, <provenance_file>, <candidates_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={image_file=<video assets dir>/images/<asset_id>.<ext>, provenance_file=<video assets dir>/images/<asset_id>.provenance.yaml, image_min_w=standards.visual.image_min_px[0], image_min_h=standards.visual.image_min_px[1], image_min_std=standards.visual.image_min_std, found_provenance_keys=standards.structure.found_provenance_keys, licence_allow=standards.structure.licence_allow, lead_inbox, asset_id, plan_row=asset_plan.row.id, candidates_file=<video assets dir>/images/<asset_id>.candidates.md}"]
info_flow: "PDF->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <image_file> --min-w <image_min_w> --min-h <image_min_h>"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py aspect <image_file> --w <image_min_w> --h <image_min_h>"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py still-format <image_file>"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py content <image_file> --min-std <image_min_std>"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py provenance <provenance_file> --require <found_provenance_keys> --licences <licence_allow>"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha <provenance_file> image_sha <image_file>"}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"grep -qF 'asset_id: <asset_id>' <provenance_file> && grep -qF 'plan_row: <plan_row>' <provenance_file>\""}, {"kind": "file", "path": "<candidates_file>", "check": "bash -c \"test $(grep -cE '^candidate: [^[:space:]].*reject:' <candidates_file>) -ge 3\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "bash -c \"grep -q '[^[:space:]]' plans/hq/<lead_inbox>/<instance_id>-submit.md\""}]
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

# IMG-FIND — Find one licensed existing image for one planned asset

## 1. Start
A found image is chosen for truth to the panel, not prettiness. The licence decides first: no clear allow-listed licence, no image.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the plan row and its PDF panel
2. visual standards
3. the registry, for reuse

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Search allow-listed sources for 3 candidates; record each with its reject reason (5 min).
3. Pick one at frame aspect, crop to frame if needed, write provenance tied to asset id, plan row and image sha (4 min).
4. Run every check; hand to ASSET-REGISTER (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- size at least image_min_px
- frame aspect, still format proven by codec (not a renamed video)
- real content (std)
- allow-listed licence on its own host, hostname parsed exactly
- provenance tied to this asset id, plan row and image sha

## 5. Report + git stamp
Subject: `<instance_id> image found`
Trailers: `Job-Type: IMG-FIND@v6` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- No allow-listed candidate fits: SUBMIT candidates and why each failed; the lead re-plans the row to IMG-GENERATE.
