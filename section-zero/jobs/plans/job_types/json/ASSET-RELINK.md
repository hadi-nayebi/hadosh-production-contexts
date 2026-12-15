---
type_id: ASSET-RELINK
title: "Point one JSON element at a replaced asset, nothing else moves"
group: json
subgroup: assets
version: 13
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: builder
side_chats: ["builder"]
filter_tags: ["json", "asset", "relink"]
ready_when: "the replacement asset is registered and approved (ASSET-REGISTER DONE) AND the element naming the old asset is identified by unit + JSON path"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "replacement not registered; more than one element in scope (one instance per element); unit locked at stage 100 and this is not an A/B instance"
inputs: ["unit file @sha", "asset registry entry for old and new asset (registry_file deliverable is kind input_proof only, outside target_files: read-only, never written or committed by this job)", "the element's JSON path", "unit_before mint extraction at unit_before_sha (kind input_proof only, outside target_files: never worker-supplied, never edited or committed by this job)"]
output: "the element references the new asset id/path; the unit file differs from unit_before only in that leaf's raw token, every anchor, offset and sibling element byte-identical (diff-scope --byte); old asset left registered, approved or retired (retirement is ASSET-PACK's call; relinking away from a retired asset is allowed)"
estimated_minutes: 10
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the eq, before-eq and diff-scope --leaf --byte checks prove the diff is exactly the one reference leaf token; check-all-held over the whole video exits 0 only clean with lifecycle SUBMITTED, or with every finding/missing/legacy unit outside scope.unit and the job file lifecycle HELD naming each in held_on (never a SUBMITTED seal over them, never a HELD seal over a clean video, root findings refuse; the HELD seal lands RUNNING -> BLOCKED -> HELD with a Lifecycle: HELD trailer, commit_check.py refusing a mismatched or missing trailer on that path); before-at-sha ties unit_before byte-for-byte to git show unit_before_sha:<unit_file> with unit_before_sha a full 40-hex sha pinned in the job file front-matter source for the unit file, so the pinned hash is not mint-trusted; claimed-head reads claimed_head back from the job file, verifies it is the parent/grandparent of the claim commit, and binds claimed_at as a timezone-aware instant not before that commit's time and not in the future; reviewer confirms the new asset is the approved replacement, not a lookalike; registry-swap reads only the canonical top-level entries list ASSET-REGISTER writes (one key across register, pack coverage and relink; an assets-shaped registry refuses), refuses a medium outside audio|image|video|blender|motion|data, and reads width/height/duration_s from each entry's measured{} with the per-medium requirements applied; before-at-sha requires exactly one source pin for the unit file, duplicate pins at different shas refusing even when one matches unit_before_sha, and any second source entry naming the unit file in another spelling or form ((TYPE)-suffixed string, non-normalised path, capitalised Path dict key, list form) refuses as duplicate/unparseable, never ignored; registry-swap parses duplicate-JSON-key-strict, dimensions come from measured{} only (top-level width/height/duration_s refuses), both rows carry asset_path + asset_sha256 and the new asset's file exists and hashes to asset_sha256; the submit-note check runs asset_checks note --no-failed with duplicate detection folding case/indent, so result: FAILED beside a SUBMITTED seal refuses; claimed-head duplicate front-matter detection folds case/indent; r12: submit note strict known-key format (--exact-keys, result required; heading/table/checkbox/hyphenated duplicates, heading/table FAILED lines, extra banana keys and FAILED prose refuse, negated result refuses); registry-swap exact entry/measured key sets, case-insensitive duplicate id, asset_path extension matching the medium, in-tree resolution, unit/unit_before/registry file itself refused as the asset, measured non-empty for every medium; before-at-sha canonicalises the unit-file basename case-insensitively and strips trailing-dot decoration when counting source pins, front-matter duplicate keys inside flow mappings refuse; claimed-head and the shared front-matter reader refuse hyphenated and flow-map duplicate bound keys and bind type_id to a catalog type and lifecycle to a known non-failed value; check-all-held parses the video config duplicate-JSON-key-strict and held_on negation does not name a unit"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "structure"]
instance_fill: ["scope.unit", "scope.path (element_path = RFC6901 JSON pointer to the asset-reference leaf, e.g. /unit/beats/0/visual/asset; never dotted syntax, never a parent pointer)", "source=[unit file @<full 40-hex sha> (this pin is unit_before_sha; before-at-sha refuses a short sha, a source pin naming a different sha, duplicate source pins for the unit file (exactly one pin), or any second source entry naming the unit file in another spelling/form ((TYPE) suffix, non-normalised path, capitalised Path key, list form)), registry @sha]", "target_files=[<unit_file>, plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]; <registry_file> and <unit_before> are input proofs only (deliverable kind input_proof), outside target_files and exempt from the commit-touches-exactly-target_files check", "target_paths=[<element_path>]", "resolve={video_config, unit_before_sha256=<full sha256 of the unit file bytes at unit_before_sha, verified by before-at-sha against git, never mint-trusted>, unit_file, element_path, old_asset, new_asset, registry_file, lead_inbox, unit_before=<unit file extracted by OPS-INSTANCE-CREATE at the source sha, never worker-supplied>, unit_before_sha=<source sha the extraction came from>, unit=scope.unit (must equal the video_config units[].id for that unit, check-all-held refuses otherwise), claimed_head=<full 40-hex fresh head sha checked at claim, written by step 2 into job-file front-matter field claimed_head beside claimed_by/claimed_at, read back by the claimed-head deliverable check>}"]
info_flow: "assets->JSON"
compartment: beat
deliverables: [{"kind": "json_path", "path": "<unit_file>#<element_path>", "check": "python3 plans/core/jobs/json_checks.py eq <unit_file> <element_path> <new_asset>"}, {"kind": "json_path", "path": "<unit_file>#<element_path>", "check": "python3 plans/core/jobs/json_checks.py diff-scope --before <unit_before> --after <unit_file> --paths <element_path> --require-change --leaf --byte"}, {"kind": "json_path", "path": "<unit_before>#<element_path>", "check": "python3 plans/core/jobs/json_checks.py eq <unit_before> <element_path> <old_asset>"}, {"kind": "input_proof", "path": "<registry_file>", "check": "python3 plans/core/jobs/json_checks.py registry-swap <registry_file> <old_asset> <new_asset> --unit-file <unit_file> --unit-before <unit_before>"}, {"kind": "file", "path": "<unit_file>", "check": "python3 plans/core/jobs/json_checks.py check-all-held --config <video_config> --scope-unit <unit> --job-file plans/job_instances/<instance_id>.md"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require unit,old_asset,new_asset,element_path,result --equal 'unit=<unit>;old_asset=<old_asset>;new_asset=<new_asset>;element_path=<element_path>' --no-failed --exact-keys"}, {"kind": "input_proof", "path": "<unit_before>", "check": "python3 plans/core/jobs/json_checks.py before-at-sha <unit_before> <unit_before_sha256> --unit-file <unit_file> --sha <unit_before_sha> --job-file plans/job_instances/<instance_id>.md"}, {"kind": "file", "path": "plans/job_instances/<instance_id>.md", "check": "python3 plans/core/jobs/json_checks.py claimed-head plans/job_instances/<instance_id>.md <claimed_head>"}]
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

# ASSET-RELINK — Point one JSON element at a replaced asset, nothing else moves

## 1. Start
A relink changes one reference. If timing, size or position must change with the new asset, that is BEAT-VISUAL-ADD / BEAT-CHOREO-ADD work, not this job.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the registry entries for old and new asset (same role, approved)
2. the element and its anchors in the unit file

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Write claimed_head (the full 40-hex fresh head checked at claim) into the job file beside claimed_by/claimed_at (claimed_at a timezone-aware ISO instant, not before the claimed head's commit time); verify unit_before is the mint extraction at unit_before_sha with before-at-sha (full 40-hex sha pinned by exactly one front-matter source entry for the unit file; duplicate pins and any second entry naming the unit file in another spelling/form refuse, bytes equal git show unit_before_sha:<unit_file>, pinned hash recomputed from git, never mint-trusted); re-verify the new asset registered approved, old approved or retired, same known medium (audio|image|video|blender|motion|data; unknown refuses) and role after case/space normalization, in the canonical entries registry ASSET-REGISTER writes (assets-shaped and duplicate-JSON-key registries refuse), dimensions from measured{} only (top-level width/height/duration_s refuses), both rows carrying asset_path + asset_sha256 with the new asset's file existing and hashing to asset_sha256 (2 min).
3. Swap the reference at the one RFC6901 leaf pointer element_path in place, touching no other byte; old_asset must differ from new_asset (2 min).
4. Run check-all-held with the video config (whole video), scope unit and job file; confirm the byte diff is exactly the one leaf token. The seal binds to its outcome both ways: clean seals lifecycle SUBMITTED with a Lifecycle: SUBMITTED trailer; findings/missing/legacy only outside scope.unit seal only as the HELD shape — RUNNING -> BLOCKED (held_on naming each such unit) -> HELD, never RUNNING -> HELD directly (illegal jump) and never a SUBMITTED trailer on the HELD seal (commit_check.py refuses both); a HELD seal over a clean video refuses in check-all-held (3 min).
5. Write the submit note with instance, unit, old_asset, new_asset and element_path exactly as in resolve, plus a positive result line (result: swapped <old_asset> for <new_asset> at <element_path>); the note check runs --no-failed and folds case/indent on duplicate keys, so a FAILED result or a capitalised/indented contradictory duplicate refuses beside the seal (1 min).
6. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- diff is exactly the one reference leaf token, siblings byte-identical (diff-scope --leaf --byte check)
- check-all-held exits 0: clean with lifecycle SUBMITTED, or only out-of-scope units finding/missing/legacy with lifecycle HELD and held_on naming each, sealed RUNNING -> BLOCKED -> HELD with a Lifecycle: HELD trailer; in-scope or root findings refuse, and clean + HELD refuses
- new asset re-verified registered approved at swap time; old asset approved or retired; claimed_head in the job file equals resolve claimed_head, is the parent/grandparent of the claim commit, and claimed_at parses as a timezone-aware instant not before that commit's time (120 s skew) and not in the future (claimed-head check); unit_before bytes equal the unit file at unit_before_sha in git, unit_before_sha full 40-hex and pinned in front-matter source for the unit file (before-at-sha check)
- <registry_file> (registry-swap) and <unit_before> (before-at-sha) deliverables are kind input_proof: read-only inputs outside target_files, exempt from the commit-touches-exactly-target_files check; this job never writes or commits either
- registry-swap exits 0 only on the canonical entries registry (duplicate JSON keys refuse) with a known medium, per-medium dimensions/duration from measured{} only (top-level dimension fields refuse) equal, both rows carrying asset_path + asset_sha256 and the new asset file existing and hashing to asset_sha256; before-at-sha exits 0 only with exactly one canonical source pin for the unit file and no second entry naming it in any spelling/form; the submit note passes asset_checks note --no-failed (positive result, no FAILED, duplicate keys refused in any case/indent); claimed-head refuses duplicate front-matter keys in any case/indent; r12 exact registry/measured keys, case-insensitive duplicate id, extension-vs-medium, in-tree asset, unit/registry itself refused, strict known-key note, hyphenated/flow duplicate bound keys and catalog type/lifecycle bound in claimed-head, decorated second source pins and flow-scope duplicates refused, duplicate config keys and negated held_on refused

## 5. Report + git stamp
Subject: `<instance_id> asset relinked`
Trailers: `Job-Type: ASSET-RELINK@v13` · `Lifecycle: <SUBMITTED if check-all-held clean | HELD if HELD shape>` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- new asset dimensions/duration break the element: stop, HELD on a visual-add instance; never stretch here.
- Registry schema is the canonical top-level entries list ASSET-REGISTER writes (one key across register, pack coverage and relink; an assets list refuses) with status: approved; approved:true rows refuse. Medium must be a known audio|image|video|blender|motion|data value; an unknown medium refuses instead of escaping the dimension proof, dimensions are read from measured{} only (a top-level width/height/duration_s refuses), duplicate JSON keys anywhere in the registry refuse, and both rows must carry asset_path + asset_sha256 with the new asset's file existing and hashing to asset_sha256 (an approved record with no asset behind it refuses; the old file is not opened, a retired asset's file may be gone). Role equality is after case/space normalization, as plan_check. Dimensions/duration must match the old asset exactly in registry-swap, and absent width/height (image/video/blender/motion) or duration_s (audio/video) on either asset refuses instead of defaulting to zero; dimensions never recorded, or a different fit, is HELD naming the tolerance decision, never silently relinked.
- check_all routing via check-all-held: check_all exit 2 (usage/config/unreadable) is a mint defect, fix resolve and re-mint, never seal; missing/legacy units or findings only outside scope.unit are HELD naming each such unit in held_on, and check-all-held passes only in that HELD shape, sealed RUNNING -> BLOCKED -> HELD with a Lifecycle: HELD trailer (RUNNING -> HELD is an illegal jump; commit_check.py refuses a SUBMITTED or missing trailer on the HELD seal); findings in scope.unit or root are this job's to fix or HELD on the named input. A SUBMITTED seal over any of them, and a HELD seal over a clean video, refuse in the deliverable check.
- before-at-sha or claimed-head refusal: the mint pinned a before file that is not the unit file at unit_before_sha, unit_before_sha is short or not the sha front-matter source pins for the unit file, a second source entry names the unit file in another spelling/form ((TYPE) suffix, non-normalised path, capitalised Path key, list form), claimed_head is missing, short, invented or not bound to the claim commit, or claimed_at is unparseable, timezone-naive, before the claimed head's commit or in the future: fix the mint/claim record and re-mint or re-claim, never edit unit_before, claimed_head or claimed_at to match by hand.
