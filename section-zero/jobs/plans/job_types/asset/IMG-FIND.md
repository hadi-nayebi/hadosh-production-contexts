---
type_id: IMG-FIND
title: "Find one licensed existing image for one planned asset"
group: asset
subgroup: image
version: 8
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "image", "find"]
ready_when: "the ASSET-PLAN instance DONE at its sha carries a row of medium image, source find, with asset_id, ext, frame_w, frame_h and its PDF panel cite AND the visual standards carry image_min_px and image_min_std AND the structure standards carry licence_allow and found_provenance_keys"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "standard missing (STOP); a registered approved image already fits (reuse); the row needs real 3D geometry (BL-* work) or a generated look (IMG-GENERATE)"
inputs: ["asset plan row", "the PDF panel it cites", "visual standards{}"]
output: "one found image at least frame size with real content, plus provenance (source, author, licence name/URL/proof, fit) under the video assets folder"
estimated_minutes: 14
size_bucket: 20
kill_at_minutes: 40
reviewer: "non-maker"
review_method: "every asset_check passes; licence truth beyond the mechanical tie (cc name+version path, pixabay/mixkit licence pages, public-domain proof on the source host) is reviewer-proved: a non-maker opens source_url and licence_url and confirms the page grants this use and names this author (unclear = REJECTED), puts the image beside its panel and scores it out of 10 with a one-line critique in the review commit; below 8 the reviewer rejects; wrong subject is the reviewer call (content refuses blank and noise, not wrong subject)"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.asset", "scope.scene", "source=[asset plan row @sha, cited PDF panel @sha]", "target_files=[<image_file>, <provenance_file>, <candidates_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={asset_id=asset_plan.row.asset_id, plan_row=asset_plan.row.id, image_ext=asset_plan.row.ext (png|jpg|webp), frame_w=asset_plan.row.frame_w, frame_h=asset_plan.row.frame_h, image_file=<video assets dir>/images/<asset_id>.<image_ext>, provenance_file=<video assets dir>/images/<asset_id>.provenance.yaml, candidates_file=<video assets dir>/images/<asset_id>.candidates.md, image_min_w=standards.visual.image_min_px[0], image_min_h=standards.visual.image_min_px[1], image_min_std=standards.visual.image_min_std, found_provenance_keys=standards.structure.found_provenance_keys, licence_allow=standards.structure.licence_allow, lead_inbox}"]
info_flow: "PDF->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <image_file> --min-w <image_min_w> --min-h <image_min_h>"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <image_file> --min-w <frame_w> --min-h <frame_h> --exact"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py still-ext <image_file>"}, {"kind": "file", "path": "<image_file>", "check": "python3 plans/core/jobs/asset_checks.py content <image_file> --min-std <image_min_std>"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py provenance-strict <provenance_file> --require <found_provenance_keys> --licences <licence_allow>"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py min-words <provenance_file> --words fit:4,licence_proof:4"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <provenance_file> image_sha <image_file>"}, {"kind": "file", "path": "<provenance_file>", "check": "python3 plans/core/jobs/asset_checks.py record-eq <provenance_file> --equal 'asset_id=<asset_id>;plan_row=<plan_row>'"}, {"kind": "file", "path": "<candidates_file>", "check": "bash -c \"python3 plans/core/jobs/asset_checks.py candidates <candidates_file> --min 3 --chosen-source \\\"$(sed -n 's/^source_url: *//p' <provenance_file>)\\\"\""}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3 && python3 plans/core/jobs/asset_checks.py record-eq plans/hq/<lead_inbox>/<instance_id>-submit.md --equal 'next=ASSET-REGISTER'"}]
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
2. Search allow-listed sources; record 3 rejected candidates as `candidate: <id> | source: <url> | reject: <reason>`, each distinct (5 min).
3. Pick one (`chosen: <id> | source: <url> | fit: <reason>`), crop and scale to exactly frame_w x frame_h in <image_ext>, write provenance with asset_id, plan_row, the full image sha, a fit and licence_proof of 4+ words (4 min).
4. Run every check; the note names `next: ASSET-REGISTER` (the lead mints it); the reviewer's x/10 lands in the review commit, not here (3 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files` (asset files, job file, inbox note); asset job: no JSON file is written, so no `target_paths` apply.
- size at least image_min_px and exactly the plan row frame (crop proven by size; aspect follows)
- still format proven by codec and the codec matches the file extension (not a renamed video or mislabelled still)
- real content (std)
- allow-listed licence, strict tie: cc name+version path, cc0 public-domain path, pixabay/mixkit licence page on the source host, public-domain proof on the source host, no own-generated
- author and source existence are reviewer-only: no check can prove a URL path or author name is real (a well-formed fake such as a host's /photos/<slug>-<n> passes every shape test), so the non-maker reviewer opens source_url and licence_url and confirms author, image and licence before ASSET-REGISTER accepts the asset
- fit and licence_proof carry at least four distinct words each (a repeated word does not count); provenance tied by exact equality to asset id and plan row and by full sha to the image
- three distinct rejected candidates with distinct sources and reasons, plus exactly one chosen whose source is the provenance source_url
- inbox note names the instance, the result and next: ASSET-REGISTER

## 5. Report + git stamp
Subject: `<instance_id> image found`
Trailers: `Job-Type: IMG-FIND@v8` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 40 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- No allow-listed candidate fits: `lifecycle: FAILED` with cause no-candidate, candidates file + note committed (image deliverables are not required on FAILED); the lead re-plans the row to IMG-GENERATE.
