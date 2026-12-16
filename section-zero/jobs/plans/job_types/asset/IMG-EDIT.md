---
type_id: IMG-EDIT
title: "Edit one image: cutout, cleanup, or crop (one named operation)"
group: asset
subgroup: image
version: 9
ab_role: variant-scoped
ab_existing: replace
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["asset", "image", "edit"]
ready_when: "ASSET-PLAN instance DONE whose plan carries a modifier row producer IMG-EDIT with operation (cutout|cleanup|crop), anchor_x/anchor_y, sticker and depends naming its source image row (producer landed ASSET-PLAN v17 + plan_check edit-row keys, r7-2 closed; HELD asset-plan-edit-row lifted v8) AND IMG-FIND or IMG-GENERATE instance DONE at pinned source sha for that depends row (registered approved source); crop instances claimable now, cutout/cleanup instances HELD held_on the OPS-INFRA-REPAIR alpha+anchor modes job until asset_checks alpha/anchor modes land"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "alpha/anchor checker modes missing for a cutout/cleanup instance (HELD on the OPS-INFRA-REPAIR alpha job — dims/content cannot refuse an opaque copy, planted); source sha mismatched; device variants requested (player scales; smaller variant breaks V8, duplicate breaks V2 — never mint variants)"
inputs: ["source image @sha + its provenance record from IMG-FIND/IMG-GENERATE", "ASSET-PLAN edit brief row (operation, panel cite, sticker?)", "visual + structure standards (V2, V4, V8, V9, V10, S1, S4, S5)"]
output: "output_file with the one named operation applied (cutout: alpha criterion per alpha mode; V4 die-cut sticker treatment when the plan row says sticker), anchor preserved within tolerance, plus edit_record (key: value) carrying source provenance forward + operation + source/output sha256 + anchor_x/anchor_y"
estimated_minutes: 7
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "every deliverable command exits 0; anchor preservation is REVIEWER-SAMPLED for crop mints until the anchor checker mode exists: non-maker opens output over a contrasting background, confirms the anchor point and cut-out, and re-runs planted refusals (opaque copy, no-op output==source, fully transparent, shifted anchor, small image, invented provenance); self-asserted in-bounds anchor numbers alone never prove anchor preserved"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.asset", "source=[<source_file> @sha, <asset_plan> @sha]", "target_files=[<output_file>, <edit_record>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={operation=cutout|cleanup|crop from plan row, source_file, source_sha256, output_file, edit_record, frame_w=standards.visual.image_min_px[0], frame_h=standards.visual.image_min_px[1], min_std=standards.visual.image_min_std, provenance_keys=found_provenance_keys (S5) for IMG-FIND source | image_provenance_keys (V9) for IMG-GENERATE source (mint drops --licences for generated source and says so in the instance, D6), licence_allow=standards.structure.licence_allow, asset_plan, asset_plan_sha256, plan_row, source_plan_row, panel_cite, asset_id, sticker, source_instance_file, anchor_x, anchor_y, anchor_tol, anchor_x_min, anchor_x_max, anchor_y_min, anchor_y_max (anchor \u00b1 anchor_tol computed at mint), source_w, source_h, source_provenance_file, provenance_keys_csv (source provenance keys MINUS plan_row: the source row is carried as source_plan_row, never as plan_row — plan_row in the edit record is the edit row, deliverable 6; including plan_row in the csv makes a generated-source crop unsealable, r9-1), lead_inbox}"]
info_flow: "assets->assets"
compartment: scene
deliverables: [{"kind": "file", "path": "<output_file>", "check": "python3 plans/core/jobs/asset_checks.py dims <output_file> --min-w <frame_w> --min-h <frame_h>"}, {"kind": "file", "path": "<output_file>", "check": "python3 plans/core/jobs/asset_checks.py content <output_file> --min-std <min_std>"}, {"kind": "file", "path": "<output_file>", "check": "python3 plans/core/jobs/asset_checks.py still-ext <output_file>"}, {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py provenance <edit_record> --require <provenance_keys> --licences <licence_allow>"}, {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <edit_record> output_sha256 <output_file>"}, {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py record-eq <edit_record> --equal 'operation=<operation>;source_sha256=<source_sha256>;asset_id=<asset_id>;plan_row=<plan_row>;source_plan_row=<source_plan_row>;panel_cite=<panel_cite>'"}, {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py record-values <edit_record> --numeric anchor_x:<anchor_x_min>:<anchor_x_max>,anchor_y:<anchor_y_min>:<anchor_y_max>"}, {"kind": "file", "path": "<edit_record>", "check": "bash -c 'test \"$(sha256sum <output_file>|cut -d\" \" -f1)\" != \"<source_sha256>\"'"}, {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py record-values <edit_record> --numeric crop_x:0:<source_w>,crop_y:0:<source_h>,crop_w:1:<source_w>,crop_h:1:<source_h> && awk -F': *' '$1==\"crop_x\"{x=$2;n++} $1==\"crop_y\"{y=$2;n++} $1==\"crop_w\"{w=$2;n++} $1==\"crop_h\"{h=$2;n++} END{exit !(n==4 && x+w<=<source_w> && y+h<=<source_h>)}' <edit_record>"}, {"kind": "file", "path": "<edit_record>", "check": "bash -c 'for k in $(echo <provenance_keys_csv>|tr \",\" \" \"); do a=$(grep -E \"^$k:\" <edit_record>); b=$(grep -E \"^$k:\" <source_provenance_file>); test -n \"$b\" && test \"$a\" = \"$b\" || exit 1; done'"}, {"kind": "file", "path": "<edit_record>", "check": "python3 plans/core/jobs/asset_checks.py record-sha-full <edit_record> source_sha256 <source_file>"}, {"kind": "file", "path": "<edit_record>", "check": "test \"$(sha256sum <asset_plan>|cut -d' ' -f1)\" = \"<asset_plan_sha256>\" && jq -e --arg id <plan_row> --arg cite <panel_cite> --arg op <operation> --argjson ax <anchor_x> --argjson ay <anchor_y> --arg st <sticker> --arg dep <source_plan_row> '[.assets[]|select(.id==$id)] as $r | ($r|length)==1 and $r[0].producer==\"IMG-EDIT\" and $r[0].depends==$dep and $r[0].cite==$cite and $r[0].operation==$op and $r[0].anchor_x==$ax and $r[0].anchor_y==$ay and (($r[0].sticker//\"false\"|tostring)==$st)' <asset_plan>"}, {"kind": "file", "path": "<edit_record>", "check": "bash -c 'w=$(sed -n \"s/^output_w: *//p\" <edit_record>); h=$(sed -n \"s/^output_h: *//p\" <edit_record>); test -n \"$w\" && test -n \"$h\" && python3 plans/core/jobs/asset_checks.py dims <output_file> --min-w \"$w\" --min-h \"$h\" --exact'"}, {"kind": "file", "path": "<edit_record>", "check": "grep -Eq '^type_id: (IMG-FIND|IMG-GENERATE)$' <source_instance_file> && grep -Fxq 'lifecycle: DONE' <source_instance_file>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require result,next --words result:3,next:3"}]
hadi_verdict: false
git_schema: {}  # overrides only; TEMPLATE + groups/<group>.md default
written_by: Noema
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

# IMG-EDIT — Edit one image: cutout, cleanup, or crop (one named operation)

## 1. Start
One named operation on one approved image. Alpha gap stated, not faked: an opaque photographic copy passes dims+content+still-ext, so cutout/cleanup instances are HELD on the OPS-INFRA-REPAIR alpha+anchor modes job; alpha is proven only by the alpha mode, never by dims/content, and no alpha command appears in deliverables until the mode exists. Crop-only instances may mint before it (D6). Consumers: ASSET-REGISTER (registers result), BEAT-VISUAL-ADD (places it). Compartment scene kept for v3 (D6: decide scene vs unit with the ASSET-REGISTER rewrite).

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. cited panel / plan row (operation, sticker?, anchor, depends = source image row; plan_check refuses edit keys on any other producer)
2. source provenance record
3. visual+structure standards

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check (CLAIMABLE, unclaimed, sources present at sha, not FROZEN) → python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>; loser (claimed_by != self at fresh head) takes other work. Then verify sha256sum <source_file> == <source_sha256> (claim fixes which approved image is edited).
2. Edit (4 min): apply the one named operation only — cutout (alpha cleanup to the alpha-mode criterion; V4 cream/shadow/float sticker treatment when the plan row says sticker), cleanup, or crop. No phone/desktop variants. Preserve the anchor point within <anchor_tol>. Write edit_record key: value lines carrying every source provenance key forward unchanged EXCEPT plan_row (S5/V9; deliverable 10 compares each carried line byte-for-byte to <source_provenance_file> over provenance_keys_csv, which mint builds minus plan_row; invented source_url refuses) — the source row is carried as source_plan_row=<source_plan_row> (bound in deliverable 6, equal to the plan row depends), and plan_row in the edit record is the edit row itself, never the source row; plus operation, source_sha256, output_sha256, asset_id, panel_cite, output_w/output_h (measured output pixel dims, bound to the real output by the exact-dims deliverable so ASSET-REGISTER copies measured dims, never self-asserted), anchor_x, anchor_y, and crop_x/crop_y/crop_w/crop_h (the crop rectangle inside the source frame: deliverable 9 refuses crop_x+crop_w><source_w> or crop_y+crop_h><source_h>, per-field bounds alone never prove the rectangle fits; cleanup/cutout record the full frame). Output byte-identical to source (output_sha256 == source_sha256) refuses for every operation — a no-op edit cannot seal.
3. Check + seal (2 min): run every deliverable check and the planted refusals; seal; readback re-opens the sealed image and re-runs dims/content/still-ext + sha256 on fetched bytes; note.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- dims, content and still-ext pass (small image, fully transparent, flat opaque, wrong extension all refuse; dims alone is never the only check)
- provenance keys + licence carried forward; output_sha256 tied to real file; operation/source_sha256 tied; anchor inside mint bounds
- alpha proven only by the alpha mode (HELD job), never by dims/content

## 5. Report + git stamp
Subject: `<instance_id> image edit <scope.asset>`
Trailers: `Job-Type: IMG-EDIT@v9` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- Alpha/anchor modes missing for cutout/cleanup: HELD held_on the OPS-INFRA-REPAIR alpha job, never claim alpha proven by dims/content.
