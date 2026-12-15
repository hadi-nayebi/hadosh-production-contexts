---
type_id: IMG-GENERATE
title: "Generate one image for one planned asset from the stable prompt"
group: asset
subgroup: image
version: 14
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "image", "generate"]
ready_when: "the ASSET-PLAN instance DONE at its sha carries a row of medium image with its PDF panel cite AND the visual standards carry image_min_px, image_min_std and image_provenance_keys AND the stable prompt file exists at its pinned stable_prompt_sha carrying exactly one {content_words} slot"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "standard or stable prompt missing, without exactly one {content_words} slot, or without a full stable_prompt_sha source pin (STOP); a registered approved image already fits (reuse); the row needs real 3D geometry (that is BL-* work, never a flat image)"
inputs: ["asset plan row", "the PDF panel it cites", "stable style prompt", "visual standards{}"]
output: "one image file at least render-frame size plus provenance (prompt, model, seed or id, plan row, panel cite, content_words, image_file and full image_sha binding it to that exact image) under the video assets folder"
estimated_minutes: 14
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "every asset_check passes; a non-maker puts the image beside its PDF panel, scores it out of 10 with a one-line critique before seal (resolve review_score; note --no-failed --score-min score:8 enforces a positive result and numeric 8..10, FAILED/score 7/banana and indented/capitalised duplicate score lines in heading/table/checkbox/hyphenated/flow-mapping form and verdict/lifecycle FAILED and negated results refuse), and the image is attached to any report at whatever score; below 8 the reviewer rejects and the job redoes with the critique (three tries, then escalate); the final review verdict score must equal the submit-note score or the job is REJECTED. Model/seed/prompt-sent truth is reviewer-only: provenance hard-requires prompt/model/seed_or_id/plan_row/cite beside the standards key list (a banana key list never drops them; duplicate keys in any case, indent, heading, table, checkbox, hyphenated or flow-mapping form refuse, and verdict/lifecycle FAILED lines refuse), prompt-derived proves the recorded prompt equals the stable prompt with only the content words substituted into its one {content_words} slot, and plan-row binds the plan file to the pinned plan_sha and asset_id to the plan row id, and prompt-derived --stable-sha binds the stable prompt file to its pinned stable_prompt_sha source pin (a maker-authored stable prompt refuses) — the reviewer proves the named model/seed produced the image, that the recorded prompt was the prompt sent, and that the subject matches panel_cite."
film_or_system: film
skills_to_load: []
standards_groups: ["visual"]
instance_fill: ["scope.asset", "scope.scene", "source=[<asset_plan> @<plan_sha> (ASSET-PLAN), cited PDF panel @sha, <stable_prompt_file> @<stable_prompt_sha>]", "resolve={asset_plan=the pinned ASSET-PLAN plan JSON path, plan_sha, plan_row=asset_plan.row.id, panel_cite=asset_plan.row.cite, asset_id=asset_plan.row.id, image_file, provenance_file, stable_prompt_file, stable_prompt_sha=full sha256 of the stable prompt file at its source pin (minted from the source, never by the maker), content_words=the words written into the stable prompt for this row, image_min_w=standards.visual.image_min_px[0], image_min_h=standards.visual.image_min_px[1], image_min_std=standards.visual.image_min_std, image_provenance_keys=standards.visual.image_provenance_keys, lead_inbox, review_score=the non-maker score out of 10 recorded before seal (>=8 to submit; final review verdict score must equal it)}", "target_files=[plans/job_instances/<instance_id>.md, <image_file>, <provenance_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md]"]
info_flow: "PDF->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <image_file> --min-w <image_min_w> --min-h <image_min_h> --frame-aspect"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py content <image_file> --min-std <image_min_std> --require-opaque"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py still-ext <image_file>"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> prompt_base_sha <stable_prompt_file> && python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> image_sha <image_file> && python3 plans/core/jobs/asset_checks.py record-eq <provenance_file> --equal 'image_file=<image_file>;asset_id=<asset_id>'"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py provenance <provenance_file> --require <image_provenance_keys>,prompt,model,seed_or_id,plan_row,cite,image_file,image_sha,content_words,asset_id"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py plan-row <provenance_file> --plan <asset_plan> --row <plan_row> --cite <panel_cite> --producer IMG-GENERATE --content-words '<content_words>' --plan-sha <plan_sha> --asset-id <asset_id>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require asset,result,score --words result:3 --equal 'asset=<asset_id>;score=<review_score>' --score-min score:8 --no-failed"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py prompt-derived <provenance_file> --stable <stable_prompt_file> --content-words '<content_words>' --stable-sha <stable_prompt_sha>"}]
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
One stable prompt per style, carrying exactly one {content_words} slot; change only the content words for this row. A flat image never stands in for 3D geometry.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the plan row and its PDF panel
2. the stable prompt file
3. visual standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write the content words from the panel into the stable prompt's one {content_words} slot, changing nothing else (2 min).
3. Generate; pick the best of up to 3; save visibly opaque at frame size and frame aspect as displayed (EXIF rotation counted for JPEG, PNG eXIf and WebP EXIF; non-square PNG pHYs sample aspect refused) (5 min).
4. Write provenance tied to plan row and panel cite, recording the exact prompt sent in its `prompt:` field, model, seed_or_id, plan_row, cite, content_words, asset_id (= plan row id), image_file and the full 64-hex image_sha of the delivered image plus prompt_base_sha; run every check (dims --frame-aspect proving displayed orientation and frame aspect from image_min_px, content --require-opaque compositing alpha so transparent/alpha-25 stills refuse, still-ext, record-sha-full prompt_base_sha and image_sha, provenance hard keys beside the standards list with duplicate keys in any form (heading/table/checkbox/hyphenated/flow-mapping) and verdict/lifecycle FAILED refused, plan-row --plan-sha --asset-id binding the plan file to the pinned plan_sha and asset_id to the row id, prompt-derived --stable-sha binding the stable prompt to its pinned stable_prompt_sha, prompt-derived proving the recorded prompt is the stable prompt with only the content words substituted); non-maker scores beside the panel (review_score numeric >=8 enforced by note --no-failed --score-min, or redo); hand to ASSET-REGISTER; write the submit note with exactly one line each `instance: <instance_id>`, `asset: <asset_id>`, `result: <three-plus positive words>`, `score: <review_score>` (asset_checks note proof; result FAILED refuses) (5 min).
5. Seal (1 min): final commit with the stamp → readback at remote head; the step 4 submit note is the seal note — write no second note (a second lead-inbox note lands outside exactly target_files).

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (asset files, job file, inbox note); asset job: no JSON file is written, so no `target_paths` apply.
- displayed size at least image_min_px at frame aspect (dims --frame-aspect: portrait 800x1200 against an 800x600 frame, EXIF-rotated jpeg/png-eXIf/webp-EXIF displaying 600x800 and non-square pHYs sample aspect refuse; zero/negative image_min_px refused, never disabling the proof)
- every provenance key non-empty: the standards image_provenance_keys list PLUS hard-required prompt, model, seed_or_id, plan_row, cite, image_file (=<image_file>), image_sha (full sha256 of <image_file>; a swapped image refuses) and content_words — a banana key list never drops the hard keys, and duplicate keys in any form (heading/table/checkbox/hyphenated/flow-mapping) and verdict/lifecycle FAILED lines refuse
- recorded prompt proven derived from the stable prompt (prompt-derived: stable prompt carries exactly one {content_words} slot and the recorded prompt equals it with only the content words substituted; a photorealistic oil-painting prompt against a flat comic stable prompt refuses; prompt_base_sha is the full 64-hex sha256 of the stable prompt file and prompt-derived --stable-sha proves that file against the pinned stable_prompt_sha source pin, so a maker-authored stable prompt and a 12-char prefix refuse)
- image has real, visibly opaque content (content --require-opaque: std ≥ image_min_std with alpha premultiplied before measuring and mean alpha ≥250; fully transparent and alpha-25 textured stills refuse; zero/negative image_min_std refused)
- still actually decodes exactly one frame with real dimensions and codec matches the .png extension (still-ext; a one-byte .png and png bytes named .mp4 refuse)
- content_words non-empty, provenance content_words equals the plan row's and the minted words (banana/subset refuse, duplicate plan JSON keys refuse), and the words appear in the recorded prompt by exact substitution
- plan_row and panel cite resolve against the ASSET-PLAN plan JSON bound to the pinned plan_sha (plan-row --plan-sha: a plan edited after mint refuses even if its row now reads medium image / producer IMG-GENERATE; exactly one row with that id, its cite/medium/producer equal to this instance, and asset_id resolved from and proven equal to that row id (asset: banana against plan_row row1 refuses))
- submit note proven by asset_checks note --no-failed --require asset,result,score: instance exact, asset equals <asset_id>, result at least 3 distinct positive words (result FAILED nothing generated and banana soup refuse), score equals <review_score> and --score-min score:8 enforces numeric 8..10 (7/banana refuse), duplicate score lines in any form (heading/table/checkbox/hyphenated review-score/flow-mapping), verdict/lifecycle FAILED and negated results (image not generated / no image generated yet) refuse; model/seed/prompt-sent truth is reviewer-only

## 5. Report + git stamp
Subject: `<instance_id> image generated`
Trailers: `Job-Type: IMG-GENERATE@v14` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Three tries miss the panel: ESCALATE with the best try, its honest score and critique; never submit below 8.
