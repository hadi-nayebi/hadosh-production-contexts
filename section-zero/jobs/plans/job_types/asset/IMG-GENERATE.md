---
type_id: IMG-GENERATE
title: "Generate one image for one planned asset from the stable prompt"
group: asset
subgroup: image
version: 12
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
output: "one image file at least render-frame size plus provenance (prompt, model, seed or id, plan row, panel cite, content_words, image_file and full image_sha binding it to that exact image) under the video assets folder"
estimated_minutes: 14
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "every asset_check passes; a non-maker puts the image beside its PDF panel, scores it out of 10 with a one-line critique before seal (resolve review_score; note --score-min score:8 enforces numeric 8..10 in the deliverable check, score 7/banana refuse), and the image is attached to any report at whatever score; below 8 the reviewer rejects and the job redoes with the critique (three tries, then escalate); the final review verdict score must equal the submit-note score or the job is REJECTED. Model/seed/prompt-sent truth is reviewer-only: provenance proves key presence and prompt_base_sha equality, not that the named model/seed produced the image or that the recorded prompt was the prompt sent — the reviewer proves those and that the subject matches panel_cite."
film_or_system: film
skills_to_load: []
standards_groups: ["visual"]
instance_fill: ["scope.asset", "scope.scene", "source=[<asset_plan> @<plan_sha> (ASSET-PLAN), cited PDF panel @sha, <stable_prompt_file> @sha]", "resolve={asset_plan=the pinned ASSET-PLAN plan JSON path, plan_sha, plan_row=asset_plan.row.id, panel_cite=asset_plan.row.cite, asset_id, image_file, provenance_file, stable_prompt_file, content_words=the words written into the stable prompt for this row, image_min_w=standards.visual.image_min_px[0], image_min_h=standards.visual.image_min_px[1], image_min_std=standards.visual.image_min_std, image_provenance_keys=standards.visual.image_provenance_keys, lead_inbox, review_score=the non-maker score out of 10 recorded before seal (>=8 to submit; final review verdict score must equal it)}", "target_files=[plans/job_instances/<instance_id>.md, <image_file>, <provenance_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]"]
info_flow: "PDF->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <image_file> --min-w <image_min_w> --min-h <image_min_h>"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py content <image_file> --min-std <image_min_std>"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py still-ext <image_file>"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> prompt_base_sha <stable_prompt_file> && python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> image_sha <image_file> && python3 plans/core/jobs/asset_checks.py record-eq <provenance_file> --equal 'image_file=<image_file>'"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py provenance <provenance_file> --require <image_provenance_keys>,image_file,image_sha,content_words"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py plan-row <provenance_file> --plan <asset_plan> --row <plan_row> --cite <panel_cite> --producer IMG-GENERATE --content-words '<content_words>'"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require asset,result,score --words result:3 --equal 'asset=<asset_id>;score=<review_score>' --score-min score:8"}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"[ -n '<content_words>' ] && p=\\$(grep -m1 '^prompt:' <provenance_file>) && for w in <content_words>; do echo \\\"\\$p\\\" | grep -qiwF \\\"\\$w\\\" || exit 1; done\""}]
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
4. Write provenance tied to plan row and panel cite, recording the exact prompt sent in its `prompt:` field, content_words, image_file and the full 64-hex image_sha of the delivered image plus prompt_base_sha; run every check (dims/content refuse zero/negative image_min_px/image_min_std, still-ext, record-sha-full prompt_base_sha and image_sha so a swapped image or 12-char prefix refuses, provenance incl. image_file/image_sha, plan-row comparing provenance content_words with the plan row's and refusing duplicate plan JSON keys, literal fixed-string content words with empty content_words refused); non-maker scores beside the panel (review_score numeric >=8 enforced by note --score-min, or redo); hand to ASSET-REGISTER; write the submit note with exactly one line each `instance: <instance_id>`, `asset: <asset_id>`, `result: <three-plus words>`, `score: <review_score>` (asset_checks note proof; instance+asset words alone refuse) (5 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (asset files, job file, inbox note); asset job: no JSON file is written, so no `target_paths` apply.
- size at least image_min_px (zero/negative image_min_px or image_min_std refused by dims/content, never disabling the proof)
- every provenance key non-empty incl. image_file (=<image_file>) and image_sha (full sha256 of <image_file>; a swapped image refuses)
- stable prompt unchanged except content words (prompt_base_sha is the full 64-hex sha256 of the stable prompt file (record-sha-full; a 12-char prefix refuses))
- image has real content (std ≥ image_min_std)
- still actually decodes exactly one frame with real dimensions and codec matches the .png extension (still-ext; a one-byte .png and png bytes named .mp4 refuse)
- content_words non-empty and every word appears literally (fixed-string, r.d never matches rod) in the recorded `prompt:` field itself; provenance content_words equals the plan row's content_words (banana/subset refuse, duplicate plan JSON keys refuse)
- plan_row and panel cite resolve against the ASSET-PLAN plan JSON: exactly one row with that id, its cite/medium/producer equal to this instance (asset_checks plan-row; plan_row banana / cite nowhere refuse, grep presence alone never passes)
- submit note proven by asset_checks note --require asset,result,score: instance exact, asset equals <asset_id>, result at least 3 distinct words, score equals <review_score> and --score-min score:8 enforces numeric 8..10 (7/banana refuse) (instance+asset words alone refuse); model/seed/prompt-sent truth is reviewer-only

## 5. Report + git stamp
Subject: `<instance_id> image generated`
Trailers: `Job-Type: IMG-GENERATE@v12` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Three tries miss the panel: ESCALATE with the best try, its honest score and critique; never submit below 8.
