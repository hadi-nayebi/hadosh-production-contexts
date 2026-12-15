---
type_id: ASSET-PLAN
title: "List every asset a stamped unit PDF needs, one row per asset with its producing type"
group: asset
subgroup: plan
version: 2
status: draft-for-review
kind: atomic
children: []
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["asset", "plan", "pdf-approved"]
ready_when: "the unit PDF has Hadi's stamp 80 (PDF-STAMP80 DONE for this unit) AND the asset registry exists; planning runs in parallel with the 80->99 cleanup"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "unit PDF not stamped 80; an asset plan for this unit on this PDF sha already exists; unit locked at stage 100 and this is not an A/B instance"
inputs: ["the unit PDF @sha (stamp-80 or final)", "asset registry @sha", "video + unit standards{}"]
output: "one asset plan file for the unit: every asset the PDF shows or the narration needs, each row = id, medium (audio|image|video|blender|motion|data), role, PDF page+panel cite, producing type id, and reuse:<registry id> when an approved registered asset already fits"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "the jq command check passes; a non-maker walks the PDF panel by panel and names any visible element with no plan row (miss = REJECTED)"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "audio", "structure"]
instance_fill: ["scope.unit", "source=[unit PDF @sha, asset registry @sha]", "target_files=[<asset_plan>]", "resolve={unit_pdf, asset_registry, asset_plan, lead_inbox}"]
info_flow: "PDF->assets"
compartment: unit
deliverables: [{"kind": "file", "path": "<asset_plan>", "check": "jq -e '(.assets|length>0) and all(.assets[]; .id and .medium and .role and .cite and .producer)' <asset_plan>"}, {"kind": "file", "path": "<asset_plan>", "check": "jq -e '[.assets[].id]|length==(unique|length)' <asset_plan>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -f plans/hq/<lead_inbox>/<instance_id>-submit.md"}]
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

# ASSET-PLAN — List every asset a stamped unit PDF needs, one row per asset with its producing type

## 1. Start
The plan is a list, never production. It may start at stamp 80; when PDF-FINAL100 lands a new sha, re-run on the final sha and re-plan only the panels pdf_checks changes names (re-source, not redo). Reuse beats new: an approved registered asset that fits the role is named reuse, not re-made. Background is a scene element; the void is its invisible state and needs no asset.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the final PDF, panel by panel, with its visual narration lines
2. the asset registry (approved assets and their roles)
3. plans/job_types/asset/ (which type produces which medium)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Walk every panel; write one row per visible element and per sound cue, with page+panel cite (5 min).
3. Match each row against the registry; mark reuse or name the producing type (3 min).
4. Run both jq checks (1 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- every panel element has a row
- ids unique
- every row names a producer or a reuse id

## 5. Report + git stamp
Subject: `<instance_id> asset plan written`
Trailers: `Job-Type: ASSET-PLAN@v2` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A PDF panel is ambiguous about what is shown: HELD on PDF-APPLY for that panel, never guess the asset.
