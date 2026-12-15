---
type_id: IMG-FIND
title: "Find one licensed existing image for one planned asset"
group: asset
subgroup: image
version: 10
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "image", "find"]
ready_when: "the ASSET-PLAN instance DONE at its sha carries a row of medium image, source find, with asset_id, ext, frame_w, frame_h and its PDF panel cite AND the asset registry is pinned in source at sha AND the visual standards carry image_min_px and image_min_std AND the structure standards carry licence_allow and found_provenance_keys AND `python3 plans/core/jobs/asset_checks.py frame-check <frame_w> <frame_h> --min-w <image_min_w> --min-h <image_min_h>` exits 0 (the frame is at least image_min_px, so exact-frame and min-size can pass together)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "standard missing (STOP); frame-check refuses (frame_w/frame_h below image_min_px: the row is unsealable, re-plan it, never claim); a registered approved image in the pinned registry already fits (reuse); the row needs real 3D geometry (BL-* work) or a generated look (IMG-GENERATE)"
inputs: ["asset plan row @sha", "the PDF panel it cites @sha", "asset registry @sha (reuse check)", "visual standards{} (image_min_px, image_min_std)", "structure standards{} (licence_allow, found_provenance_keys)"]
output: "one found image exactly frame size (frame at least image_min_px) with real content, plus provenance (source, author, licence name/URL/proof, fit) under the video assets folder; the submit note binds asset_id, plan_row and the full image sha"
estimated_minutes: 14
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "every asset_check passes; licence truth beyond the mechanical tie (cc name+version path, pixabay/mixkit licence pages, public-domain proof on the source host) is reviewer-proved: a non-maker opens source_url and licence_url and confirms the page grants this use and names this author (unclear = REJECTED), puts the image beside its panel and scores it out of 10 with a one-line critique in the review commit; below 8 the reviewer rejects; wrong subject is the reviewer call (content refuses blank and noise, not wrong subject)"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.asset", "scope.scene", "source=[asset plan row @sha, cited PDF panel @sha, asset registry @sha]", "target_files=[<image_file>, <provenance_file>, <candidates_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={asset_id=asset_plan.row.asset_id, plan_row=asset_plan.row.id, asset_registry=the pinned asset registry path, image_ext=asset_plan.row.ext (png|jpg|webp), frame_w=asset_plan.row.frame_w, frame_h=asset_plan.row.frame_h, image_file=<video assets dir>/images/<asset_id>.<image_ext>, provenance_file=<video assets dir>/images/<asset_id>.provenance.yaml, candidates_file=<video assets dir>/images/<asset_id>.candidates.md, image_min_w=standards.visual.image_min_px[0], image_min_h=standards.visual.image_min_px[1], image_min_std=standards.visual.image_min_std, found_provenance_keys=standards.structure.found_provenance_keys, licence_allow=standards.structure.licence_allow, lead_inbox, panel_cite=asset_plan.row.panel_cite}"]
info_flow: "PDF->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<image_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <image_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py dims <image_file> --min-w <image_min_w> --min-h <image_min_h>; fi\""}, {"kind": "file", "path": "<image_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <image_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py dims <image_file> --min-w <frame_w> --min-h <frame_h> --exact; fi\""}, {"kind": "file", "path": "<image_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <image_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py still-ext <image_file>; fi\""}, {"kind": "file", "path": "<image_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <image_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py content <image_file> --min-std <image_min_std>; fi\""}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <image_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py provenance-strict <provenance_file> --require <found_provenance_keys> --licences <licence_allow>; fi\""}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <image_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py min-words <provenance_file> --words fit:4,licence_proof:4,aspect_note:4; fi\""}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <image_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> image_sha <image_file>; fi\""}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <image_file> && test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py record-eq <provenance_file> --equal 'asset_id=<asset_id>;plan_row=<plan_row>;panel_cite=<panel_cite>'; fi\""}, {"kind": "file", "path": "<candidates_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then python3 plans/core/jobs/asset_checks.py candidates <candidates_file> --min 3 --no-chosen; else python3 plans/core/jobs/asset_checks.py candidates <candidates_file> --min 3 --chosen-source-from <provenance_file>; fi\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require asset_id,plan_row,result,next --words result:3 && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'next=IMG-GENERATE;asset_id=<asset_id>;plan_row=<plan_row>'; else test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require asset_id,plan_row,image_sha,result,next --words result:3 && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'next=ASSET-REGISTER;asset_id=<asset_id>;plan_row=<plan_row>' && python3 plans/core/jobs/asset_checks.py record-sha-full plans/hq/<lead_inbox>/<instance_id>-submit.md image_sha <image_file>; fi\""}, {"kind": "file", "path": "<provenance_file>", "check": "bash -c \"if grep -q '^lifecycle: FAILED' plans/job_instances/<instance_id>.md; then test ! -e <provenance_file>; else python3 plans/core/jobs/asset_checks.py record-values <provenance_file> --numeric source_w:1:,source_h:1:; fi\""}]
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
1. the plan row and its PDF panel at sha
2. visual and structure standards
3. the asset registry at its pinned sha, for reuse

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Run frame-check from ready_when (refusal → HELD on the re-plan, never search for an unsealable frame); search allow-listed sources; record 3 rejected candidates as `candidate: <id> | source: <url> | reject: <reason>`, each distinct ignoring query-string variants of one source path (5 min).
3. Pick one (`chosen: <id> | source: <url> | fit: <reason>`), crop (never stretch) and scale to exactly frame_w x frame_h in <image_ext>, write provenance with asset_id, plan_row, panel_cite (the plan row cite, exact), source_w/source_h (the source image pixel size before crop), aspect_note of 4+ words stating crop-vs-stretch for the reviewer (aspect truth is reviewer-only: exact frame dims cannot show a stretched source, so source dims + note make it visible), the full image sha, a fit and licence_proof of 4+ words (4 min).
4. Run every check; the note carries `asset_id: <asset_id>`, `plan_row: <plan_row>`, `image_sha: <full sha of the image file>`, result and `next: ASSET-REGISTER` (the lead mints it for this asset, bound by record-eq and record-sha-full); the reviewer's x/10 lands in the review commit, not here (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (asset files, job file, inbox note); asset job: no JSON file is written, so no `target_paths` apply.
- frame-check exit 0 at claim (frame at least image_min_px); size at least image_min_px and exactly the plan row frame (crop proven by size; aspect follows)
- still format proven by codec and the codec matches the file extension (not a renamed video or mislabelled still)
- real content (std)
- allow-listed licence, strict tie: cc name+version path, cc0 public-domain path, pixabay/mixkit licence page on the source host, public-domain proof on the source host, no own-generated
- author and source existence are reviewer-only: no check can prove a URL path or author name is real (a well-formed fake such as a host's /photos/<slug>-<n> passes every shape test), so the non-maker reviewer opens source_url and licence_url and confirms author, image and licence before ASSET-REGISTER accepts the asset
- fit and licence_proof carry at least four distinct words each (a repeated word does not count); provenance tied by exact equality to asset id and plan row and by full sha to the image
- three distinct rejected candidates with distinct sources (query/fragment variants of one path count once) and reasons, plus exactly one chosen whose source is the provenance source_url, parsed the same way provenance-strict parses it (a quoted YAML source_url passes)
- inbox note binds the instance, asset_id and plan_row by record-eq and image_sha by full sha to the image file, with result and next: ASSET-REGISTER (a note announcing the wrong asset refuses)
- FAILED no-candidate shape seals on its own checks: every deliverable branches on lifecycle FAILED — 1-8 and 11 require image and provenance absent (a stray image/provenance on FAILED refuses), 9 is candidates --no-chosen, 10 is the note binding asset_id/plan_row with next: IMG-GENERATE; no image or provenance is required or allowed on FAILED
- provenance records panel_cite exact to the plan row, numeric source_w/source_h, and a 4+ word aspect_note; the reviewer compares source aspect to frame aspect and rejects a stretch the exact-dims check cannot see

## 5. Report + git stamp
Subject: `<instance_id> image found`
Trailers: `Job-Type: IMG-FIND@v10` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- No allow-listed candidate fits: `lifecycle: FAILED` with cause no-candidate; commit only the candidates file (3 distinct rejects, no chosen line) and a note with asset_id, plan_row, result and `next: IMG-GENERATE`, with no image and no provenance file present — all eleven deliverables branch on lifecycle FAILED (1-8,11 absent-file shape; 9 --no-chosen; 10 IMG-GENERATE note), so the failure seals through its own list; the lead re-plans the row to IMG-GENERATE.
- frame-check refuses at claim: HELD on the ASSET-PLAN re-plan (frame below image_min_px is unsealable), never a search.
