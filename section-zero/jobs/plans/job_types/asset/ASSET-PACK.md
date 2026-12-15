---
type_id: ASSET-PACK
title: "Composite: produce and register every planned asset for one unit"
group: asset
subgroup: pack
version: 6
status: draft-for-review
kind: composite
children: ["ASSET-REGISTER", "ASSET-PACK-REVIEW", "AUD-MUSIC-FIND", "AUD-SFX-FIND", "AUD-EDIT", "IMG-GENERATE", "IMG-EDIT", "IMG-FIND", "VID-BLENDER-RENDER", "VID-FIND", "VID-EDIT", "BL-MODEL", "BL-MATERIAL", "BL-LIGHT-CAMERA", "BL-ANIMATE", "BL-STILL", "MG-ELEMENT", "MG-LABEL", "MG-RIG", "MG-EFFECT", "DATA-FIND"]
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["asset", "pack", "composite"]
ready_when: "depends_on PDF-FINAL100 instance DONE at sha for this unit AND ASSET-PLAN instance DONE at sha whose plan pdf_sha equals that final PDF sha (production never starts from a stamp-80 plan); plan rows at most 12, larger plans split into two packs"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "no asset plan on the final PDF sha (a stamp-80 plan must be re-sourced first); an ASSET-PACK for this unit already open (composite_check.py one-open at claim); plan over 12 rows (split first)"
inputs: ["asset plan @sha (plan_sha)", "asset registry @sha", "final PDF sha (final_pdf_sha)", "video + unit standards{}"]
output: "one producing child per non-reuse plan row (objective names plan_row: <id>) plus one ASSET-REGISTER per produced asset and one ASSET-PACK-REVIEW last; closes when every plan row is registry-approved bound to this unit and the final PDF sha"
estimated_minutes: 9
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "non-maker re-runs composite_check.py asset-children/coverage: the child set is derived from the plan rows (producer + register per produced row, review DONE last by done_at, no CANCELLED producer), and every row is approved in the registry bound to this unit, the final PDF sha and an asset sha"
film_or_system: film
skills_to_load: []
standards_groups: ["visual", "audio", "structure"]
instance_fill: ["scope.unit", "source=[asset plan @sha, asset registry @sha, final PDF @sha]", "target_files=[plans/job_instances/<instance_id>.md, plans/hq/<lead_inbox>/<instance_id>-submit.md]", "resolve={unit, asset_plan, asset_registry, lead_inbox, plan_sha, final_pdf_sha}"]
info_flow: "PDF->assets"
compartment: unit
deliverables: [{"kind": "file", "path": "plans/job_instances/<instance_id>.md", "check": "python3 plans/core/jobs/composite_check.py asset-children --instance <instance_id> --unit <unit> --plan <asset_plan> --plan-sha <plan_sha> --type-file plans/job_types/asset/ASSET-PACK.md"}, {"kind": "file", "path": "<asset_registry>", "check": "python3 plans/core/jobs/composite_check.py coverage --plan <asset_plan> --registry <asset_registry> --unit <unit> --pdf-sha <final_pdf_sha> --plan-sha <plan_sha>"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "python3 plans/core/jobs/composite_check.py asset-note --note plans/hq/<lead_inbox>/<instance_id>-submit.md --unit <unit> --plan <asset_plan> --plan-sha <plan_sha>"}, {"kind": "file", "path": "plans/job_instances/<instance_id>.md", "check": "python3 plans/core/jobs/composite_check.py one-open --type ASSET-PACK --unit <unit> --instance <instance_id>"}]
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

# ASSET-PACK — Composite: produce and register every planned asset for one unit

## 1. Start
Own minutes cover minting and closing only; production is in the children. Close order is explicit and checked: ASSET-PACK-REVIEW is the terminal child, DONE last by done_at; this parent writes nothing to the registry and closes by reading it. target_files is exactly this instance file plus the submit note; child instance files belong to the children. Row cap 12 per pack keeps own minutes inside the estimate: claim 1 + mint 2 + at most 3 batched register visits + review/close 2 + seal 1 = 9.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the asset plan rows and their producers (plan_check.py shape: id, medium, role, cite, producer XOR reuse)
2. the asset registry shape: entries {id, status, unit, pdf_sha, asset_path, asset_sha256}; reuse entries carry reuse_approved_for [plan_sha] when approved for this plan; coverage opens asset_path and hashes the real file
3. standards groups visual/audio/structure (V8 image size, A5 music length, S4 licences) as injected; approved means status approved in the registry, never a boolean
4. open instances for this unit; claim-time composite_check.py one-open --type ASSET-PACK --unit <unit> --instance <instance_id> must exit 0 (an instance with an empty lifecycle counts as open)

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Mint one producing child per non-reuse row (at most 12 rows, unique ids, producer XOR reuse per row; a producer outside the children list stops the pack: HELD on ASSET-PLAN), objective naming plan_row: <id>, source pinning the plan as <asset_plan> @<plan_sha>; Blender chains model -> material -> light-camera -> animate/still in that order (2 min).
3. Wait HELD between batched visits (at most 3, excluded from the kill clock): mint ASSET-REGISTER (objective plan_row: <id>, source pinning <asset_plan> @<plan_sha>) for every asset landed since the last visit, never one visit per asset (3 min).
4. When every register is DONE, mint ASSET-PACK-REVIEW; after it is DONE run both composite checks and close (2 min).
5. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- child set equals the plan-derived set exactly: every plan producer is a type in this type's children list (a composite or PDF type as producer is refused), producer XOR reuse per row, one producer + one ASSET-REGISTER per non-reuse row, every child source pins the plan sha, one ASSET-PACK-REVIEW DONE strictly after every other child by done_at as instants with timezone offsets (a tie, or 10:30+02:00 against 09:30Z children, fails); CANCELLED/INVALIDATED refused unless a named redo is DONE; extras refused (composite_check.py asset-children --plan-sha)
- plan non-empty, at most 12 rows, unique row ids, plan file sha256 equals plan_sha, plan pdf_sha equals final_pdf_sha; every row registry-approved bound to this unit + final PDF sha, and coverage opens the registered asset_path and its sha256 equals asset_sha256 (a sha-shaped string alone is refused); reuse approved for this unit/plan, not merely somewhere (composite_check.py coverage)
- submit note carries exactly one each of the whole lines unit: <unit>, coverage: N/N and plan_sha256: <plan_sha> (unit: 70, 2/20, or a contradictory duplicate unit/coverage line refused); whitespace-only refused
- one-open re-proved at close: no other ASSET-PACK for this unit open, including a half-minted one with an empty lifecycle
- superseded assets left registered; retirement only via AB-RETIRE

## 5. Report + git stamp
Subject: `<instance_id> unit asset pack complete`
Trailers: `Job-Type: ASSET-PACK@v6` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A child ESCALATED: the composite holds naming that child; it never closes around a hole.
- Plan changed (PDF sha moved): INVALIDATED, a new ASSET-PLAN first.
