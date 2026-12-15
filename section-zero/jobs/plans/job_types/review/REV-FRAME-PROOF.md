---
type_id: REV-FRAME-PROOF
title: "Prove one rendered frame matches its approved still and panel"
group: review
subgroup: frame
version: 7
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: reviewer
side_chats: ["reviewer"]
filter_tags: ["review", "frame", "proof"]
ready_when: "producer_kind pinned at mint separates the cases: clip = a VID-BLENDER-RENDER instance DONE (producer_instance pinned, maker_run on it) and the asset registry holds registered entries for the clip and its approved reference still at their sha256 naming that producer, and the ASSET-PLAN row for asset_id names the panel cite and that producing type; still = a BL-STILL instance DONE likewise (clip_file is that still, frame_at_s=0, no clip extraction is claimed); frame_at_s is a mint pin, never negative; AND the visual standards carry render_ref_min_ssim (V12), image_min_std (V10) and panel_min_score (V15; missing any = STOP at mint, never a hard-coded number) AND the reviewer run is not the maker run"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "no approved reference still exists (BL-STILL first); the question is motion or story (REV-PHONE-WATCH); the reviewer made the render"
inputs: ["registered clip/still with producer instance id at sha", "approved reference still at sha", "asset plan row with panel cite and producing type, asset registry, frame time pin", "render maker run", "visual + structure standards{}"]
output: "one proof file and the extracted frame: asset, panel cite and score, frame time, extraction command, clip and reference sha256, threshold, ssim of the extracted frame itself, verdict pass/change with catalog-checked defects"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "frame content and both ssim checks (frame vs reference, clip vs frame at frame_at_s) plus review_checks.py frame-proof pass (recorded ssim equals measured within 0.01, extract_cmd names clip_file, frame_at_s and frame_file as tokens, defect fixes are producing types only) and frame-note binds the note (strict known keys, positive negation-aware result, --no-failed); content check --require-opaque so a transparent frame refuses; a second non-maker opens the extracted frame beside the panel Honest verdict change exempt from note --no-failed positive list; result gate refuses distant/hardly/curly-apostrophe negation, rejected/killed/cancelled and embedded verdict/ssim/asset_id keys; maker compare folds fullwidth/dash/underscore/homoglyph respellings. Extract argv is an exact allowlist (bare ffmpeg/cp, -ss/-i/-frames:v/-y only, frame_file sole output; filter inputs movie=/filter_complex/_script, extra outputs and path argv0 refuse); negative frame_at_s and ssim --at refuse; frame-proof binds producer instance DONE, registry entries and plan row."
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.scene", "source=[producer instance DONE @sha, clip or still @sha256, reference still @sha256, ASSET-PLAN row, maker run]", "target_files=[<proof_file>, <frame_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={asset_id, producer_instance, asset_registry, asset_plan, unit, unit_dir=the unit directory holding proof and frame, producer_kind=clip|still pinned at mint, proof_file=<unit_dir>/frame_proof_<asset_id>_<clip_sha12>.md, frame_file=<unit_dir>/frame_<asset_id>_<clip_sha12>.png (paths carry the clip sha prefix so two clips never collide; mint refuses a path already sealed for another clip), clip_file=asset registry clip path for producer_kind clip or registered still path for producer_kind still (source only, never a target or deliverable path), ref_still=asset registry still path, frame_at_s=mint-pinned frame time for clip (never negative), 0 for still, panel_cite=plan row panel cite, maker_run, reviewer_run=filled at claim, render_ref_min_ssim=standards.visual.render_ref_min_ssim (V12), image_min_std=standards.visual.image_min_std (V10), panel_min_score=standards.visual.panel_min_score (V15), video_json=video standards file at sha, lead_inbox}"]
info_flow: "review"
compartment: scene
deliverables: [{"kind": "file", "path": "<frame_file>", "check": "python3 plans/core/jobs/asset_checks.py content <frame_file> --min-std <image_min_std> --require-opaque"}, {"kind": "file", "path": "<frame_file>", "check": "python3 plans/core/jobs/asset_checks.py ssim <frame_file> <ref_still> --at 0 --min <render_ref_min_ssim> && python3 plans/core/jobs/asset_checks.py ssim <clip_file> <frame_file> --at <frame_at_s> --min <render_ref_min_ssim>"}, {"kind": "file", "path": "<proof_file>", "check": "python3 plans/core/jobs/review_checks.py frame-proof <proof_file> --asset-id <asset_id> --panel-cite <panel_cite> --frame-at-s <frame_at_s> --threshold <render_ref_min_ssim> --panel-min <panel_min_score> --reviewer-run <reviewer_run> --maker-run <maker_run> --catalog plans/job_types --frame <frame_file> --ref-still <ref_still> --clip-file <clip_file> --standards <video_json> --producer-kind <producer_kind> --image-min-std <image_min_std> --producer-instance <producer_instance> --instances-dir plans/job_instances --registry <asset_registry> --plan <asset_plan> --unit <unit>"}, {"kind": "file", "path": "<proof_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <proof_file> clip_sha <clip_file>"}, {"kind": "file", "path": "<proof_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <proof_file> ref_sha <ref_still>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require asset_id,verdict,ssim,result --words result:3 --no-failed && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'asset_id=<asset_id>' && python3 plans/core/jobs/review_checks.py frame-note plans/hq/<lead_inbox>/<instance_id>-submit.md <proof_file>"}]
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
One frame, proven. The frame is extracted from the registered file, never re-rendered for the proof, and the extracted frame itself is what gets ssim-compared (visual V12 threshold, V2 real 3D, structure S1 identity). Confirm at claim that your run id is not the pinned maker_run (normalized compare: case and zero-width/format characters fold, so a respelled maker run refuses).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the registered clip or still and reference still, with producer_kind and producer instance id
2. the plan row: panel cite and producing type; the registry entries for clip and reference still; frame_at_s pin
3. visual V12/V10/V15/V2 and structure S1

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Extract the frame at <frame_at_s> from <clip_file> to <frame_file> (producer_kind still: frame_at_s is 0 and the frame is taken from the registered still, never claimed as clip extraction); record extract_cmd as exact allowlisted argv (bare ffmpeg or, still only, cp <clip_file> <frame_file>; only -ss/-i/-frames:v 1/-y tokens, <frame_file> the sole output; filter inputs, extra outputs, a second -i/-ss and a path argv0 refuse; the reference still is never an input in any form), <frame_at_s> and <frame_file> as exact tokens, plus frame_at_s, clip_sha and ref_sha (full sha256) in the proof (2 min).
3. Run content --require-opaque (V10; a fully transparent frame refuses, gray ssim drops alpha) and ssim on the extracted <frame_file> itself against <ref_still>, and ssim <clip_file> against <frame_file> at <frame_at_s> so a copied reference frame refuses; put the frame beside its panel and score it out of 10 against panel_min_score (V15) with the panel cite recorded (3 min).
4. Write the proof in strict known-key format only (exact column-0 keys asset_id/panel_cite/panel_score/threshold/ssim/reviewer_run/maker_run/frame_at_s/clip_sha/ref_sha/extract_cmd/verdict plus defect lines; heading/table/checkbox/bold/blockquote/equals/quoted/indented/hyphenated duplicates, status FAILED, extra keys and contradictory prose refuse): asset_id, panel_cite, panel_score, threshold, measured ssim, reviewer_run, maker_run, exactly one verdict; pass only when ssim is within 0..1 and at or above the threshold and panel_score at or above <panel_min_score> (V15), change names each defect with a producing catalog fix type, never review/ops/system (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Claim commit touches the job file only; submit commit touches exactly `target_files` (job file and inbox note included); no JSON file is written, so no `target_paths` apply.
- extracted frame passes content --require-opaque (transparent frame refuses) and ssim against the reference still at the V12 threshold, and the clip itself ssim-matches the frame at frame_at_s — a copied reference or wrong-time frame refuses
- review_checks.py frame-proof exit 0: strict known-key proof format, threshold/panel_min/image_min_std in sane ranges and exactly equal to standards.visual render_ref_min_ssim/panel_min_score/image_min_std loaded with a strict JSON parser (duplicate keys at any level, duplicate list-form key entries and boolean standard values refuse; zero bar refused), pins exact, recorded ssim equals measured within 0.01, extract_cmd parses as exact extraction argv (ffmpeg -i clip -ss frame_at_s ... frame_file for clip, at most one -i and one -ss, clip named once, reference still never an input; still names the registered still, never clip extraction; echo refused), proof/frame filenames match the exact frame_proof_<asset_id>_<clip_sha12>.md / frame_<asset_id>_<clip_sha12>.png patterns with clip_sha12 as its own segment (non-prefixed or substring names refuse, never skipped), defect fixes producing types only, reviewer not the maker (normalized case/format-character compare); clip_sha and ref_sha match the real files at full sha256; negative frame_at_s refuses and ssim --at negative refuses; producer instance DONE of the producing type in <unit> with maker_run equal to the pin, registry registered entries for clip and reference still at recorded shas naming the producer, and plan row cite/producer equal to pins — a ghost producer or unregistered clip refuses
- submit note verdict, ssim and asset_id equal the proof (frame-note strict known keys instance/asset_id/verdict/ssim/result; FAILED, negated or non-positive result refuses under frame-note and note --no-failed); presence-only never seals Honest change note seals under --no-failed; negated/rejected/embedded-key results refuse.

## 5. Report + git stamp
Subject: `<instance_id> frame proven`
Trailers: `Job-Type: REV-FRAME-PROOF@v7` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Frame does not resemble the approved still: verdict change, defect names the producing type (for example VID-BLENDER-RENDER or BL-LIGHT-CAMERA); never lower the ssim bar to pass.
