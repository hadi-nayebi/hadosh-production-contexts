---
type_id: UNIT-JSON
title: "Carry one unit's JSON from final PDF to Hadi's 100"
group: json
subgroup: unit-readiness
version: 4
status: draft-for-review
kind: composite
children: ["UNIT-FILL-PDF", "SCENE-CREATE", "SCENE-FILL", "BEAT-TEXT-FILL", "BEAT-AUDIO-LINK", "UNIT-AUDIO-FEEL", "BEAT-VISUAL-ADD", "BEAT-CHOREO-ADD", "UNIT-TRANSITION", "UNIT-SYNC-PDF", "JSON-CHECK", "UNIT-SCORE", "UNIT-STAMP80", "UNIT-APPLY", "UNIT-AUDIO-POLISH", "UNIT-FINAL100"]
owner: lane
default_lane: lead
side_chats: ["lead"]
filter_tags: ["json", "unit", "composite", "pdf-approved"]
ready_when: "the unit's PDF is stamped final (PDF-FINAL100 DONE for this unit) AND the unit file exists with beats[] (UNIT-CREATE and BEAT-CREATE DONE) AND no other UNIT-JSON is live or DONE for this scope.video,scope.unit (instance_checks one-open --key scope.video,scope.unit refuses)"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "unit PDF not stamped final; another UNIT-JSON live or DONE for this video+unit (one-open --key scope.video,scope.unit refuses at claim); unit already at approval stage 100"
inputs: ["unit file @sha (beats[] present)", "the unit's final PDF @sha (scene list)", "asset registry @sha", "video + unit standards{} @sha"]
output: "every child instance minted once, in dependency order, each naming its exact inputs; this parent writes no JSON. UNIT-FINAL100 is the terminal child and the ONLY writer of /unit/approval stage 100; the parent closes after it is DONE by reading (never writing) the approval"
estimated_minutes: 8
size_bucket: 10
kill_at_minutes: 20
reviewer: "non-maker"
review_method: "python3 plans/core/jobs/instance_checks.py close <instance_id> --expect-types UNIT-FILL-PDF,SCENE-CREATE,SCENE-FILL,BEAT-TEXT-FILL,BEAT-AUDIO-LINK,UNIT-AUDIO-FEEL,BEAT-VISUAL-ADD,BEAT-CHOREO-ADD,UNIT-TRANSITION,UNIT-SYNC-PDF,JSON-CHECK,UNIT-SCORE,UNIT-STAMP80,UNIT-AUDIO-POLISH,UNIT-FINAL100 --optional UNIT-APPLY --terminal UNIT-FINAL100 --counts SCENE-CREATE:<scene_count>,SCENE-FILL:<scene_count>,BEAT-TEXT-FILL:<beat_count>,BEAT-AUDIO-LINK:<beat_count>,BEAT-VISUAL-ADD:<beat_count>,BEAT-CHOREO-ADD:<beat_count> exits 0 (counts computed from the pinned PDF scene list and beats[]; terminal strictly after siblings; review maker_run refused) (it also refuses any finished child whose review.by is its maker), then the non-maker reviewer reads the approval check output"
film_or_system: film
skills_to_load: []
standards_groups: ["structure"]
instance_fill: ["scope.video, scope.unit", "source=[final PDF @sha (scene list), unit file @sha (beats[]), asset registry @sha, standards @sha]", "target_files=[the exact child instance files plans/job_instances/<instance_id>-<CHILD-TYPE>-<scope>.md computed at mint from the PDF scene list and the unit beats[], plans/hq/<lead_inbox>/<instance_id>-submit.md]; later UNIT-APPLY/gap-fix children minted by OPS-INSTANCE-CREATE declare their own files in their own instances and are added to this parent's target_files by a mint commit before they claim", "target_paths=[] (this parent writes no JSON)", "may_create_paths=[]", "resolve={unit_file, lead_inbox, scene_count (PDF scene list), beat_count (unit beats[]), approval_sha}"]
info_flow: "assets+PDF->JSON"
compartment: unit
deliverables: [{"kind": "children", "path": "plans/job_instances/<instance_id>.md", "check": "python3 plans/core/jobs/instance_checks.py close <instance_id> --expect-types UNIT-FILL-PDF,SCENE-CREATE,SCENE-FILL,BEAT-TEXT-FILL,BEAT-AUDIO-LINK,UNIT-AUDIO-FEEL,BEAT-VISUAL-ADD,BEAT-CHOREO-ADD,UNIT-TRANSITION,UNIT-SYNC-PDF,JSON-CHECK,UNIT-SCORE,UNIT-STAMP80,UNIT-AUDIO-POLISH,UNIT-FINAL100 --optional UNIT-APPLY --terminal UNIT-FINAL100 --counts SCENE-CREATE:<scene_count>,SCENE-FILL:<scene_count>,BEAT-TEXT-FILL:<beat_count>,BEAT-AUDIO-LINK:<beat_count>,BEAT-VISUAL-ADD:<beat_count>,BEAT-CHOREO-ADD:<beat_count>"}, {"kind": "json_path", "path": "<unit_file>#/unit/approval", "check": "python3 plans/core/jobs/instance_checks.py approval <unit_file> --parent <instance_id> --terminal UNIT-FINAL100"}, {"kind": "hq_note", "path": "plans/hq/<lead_inbox>/<instance_id>-submit.md", "check": "test -s plans/hq/<lead_inbox>/<instance_id>-submit.md && python3 plans/core/jobs/asset_checks.py note plans/hq/<lead_inbox>/<instance_id>-submit.md --instance <instance_id> --require approval_sha,result --words result:3"}, {"kind": "file", "path": "<unit_file>", "check": "bash -c \"git diff --quiet <approval_sha> -- <unit_file>\""}]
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

# UNIT-JSON — Carry one unit's JSON from final PDF to Hadi's 100

## 1. Start
Own minutes cover only minting and closing; the work is in the children, and each child carries its own standards groups (this parent carries structure only: S1 every decision in JSON, S3 unit owns flat scenes[] and beats[]). The child wait is a HELD state, never own time.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. the unit's final PDF @sha (scene list) and the unit file @sha (beat ids)
2. plans/job_types/json/<CHILD>.md for each child type (ready_when, inputs, standards_groups)
3. open instances for this unit: python3 plans/core/jobs/jobs.py list, filtered by scope.unit

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): fresh-head check → write `claimed_by`, `claimed_at` → commit before work.
2. Claim guard (0.5 min): `python3 plans/core/jobs/instance_checks.py one-open <instance_id> --key scope.video,scope.unit` must exit 0; non-zero → CANCELLED as duplicate, take other work.
3. Mint every known child in one commit (3 min), each with parent_instance = this instance, source = the PDF/registry/standards shas pinned here plus the unit file at the head its depends_on producers leave, and depends_on_instances in this order: UNIT-FILL-PDF → SCENE-CREATE (one per PDF scene) → SCENE-FILL (its scene) · BEAT-TEXT-FILL (one per beat, after UNIT-FILL-PDF) → BEAT-AUDIO-LINK (its beat's text) → UNIT-AUDIO-FEEL (all audio links) → BEAT-VISUAL-ADD (its beat's scene fill + audio link) → BEAT-CHOREO-ADD (its visual) → UNIT-TRANSITION (all choreo + audio feel) → UNIT-SYNC-PDF → JSON-CHECK → UNIT-SCORE → UNIT-STAMP80 → UNIT-AUDIO-POLISH → UNIT-FINAL100 (depends on every other child). Run `instance_checks.py missing <instance_id> --expect-types UNIT-FILL-PDF,SCENE-CREATE,SCENE-FILL,BEAT-TEXT-FILL,BEAT-AUDIO-LINK,UNIT-AUDIO-FEEL,BEAT-VISUAL-ADD,BEAT-CHOREO-ADD,UNIT-TRANSITION,UNIT-SYNC-PDF,JSON-CHECK,UNIT-SCORE,UNIT-STAMP80,UNIT-AUDIO-POLISH,UNIT-FINAL100` → exit 0 before going on; jobs.py mint refuses an existing id, so no child is minted twice.
4. Wait HELD on children (0 own min): `jobs.py state <instance_id> BLOCKED --note children` then `HELD --note children:<UNIT-FINAL100 child id>`; held_since is stamped and the wait never counts toward own minutes or the kill clock. Readiness is the engine (`jobs.py readiness`), not this parent: each child turns CLAIMABLE when its depends_on are DONE. Later children are minted by OPS-INSTANCE-CREATE with parent_instance = this instance: one UNIT-APPLY per Hadi feedback item after UNIT-STAMP80, and a new JSON-CHECK + UNIT-SCORE on the new sha after gap fixes (gap-fix children take the UNIT-SCORE as parent); it re-points the still-unclaimed UNIT-STAMP80/UNIT-FINAL100 depends_on in the same fan-out commit.
5. Resume and close (1.5 min): when the terminal child is DONE, move HELD → CLAIMABLE and re-claim this same instance; run the close check and the approval check (stage 100 int, locked true, hadi_ref, sha equal to the sha UNIT-FINAL100 approved); this parent never writes approval, so the close cannot depend on itself.
6. Child scope keys (at mint): every SCENE-* child carries scope.video,scope.unit,scope.scene=<scene id>; every BEAT-* child carries scope.video,scope.unit,scope.scene,scope.beat=<beat id>; counts in the close check come from the pinned PDF scene list and beats[]. Gap-fix JSON-CHECK/UNIT-SCORE children keep parent_instance = this instance (UNIT-SCORE named in depends_on), so this close sees them; re-pointing depends_on is refused for any child already claimed (lifecycle not CLAIMABLE).
7. Seal (1 min): final commit with the stamp → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- The mint commit and the close commit touch exactly `target_files` plus this instance's own job file; this parent writes no JSON, so `target_paths` and `may_create_paths` are empty and any JSON in either diff refuses.
- close check exit 0: every expected child type finished once per scope and source, none open, no cancelled/invalidated/rejected child counted as done, every finished child reviewed by a non-maker, UNIT-FINAL100 finished last ; close counts prove one group per scene/beat, terminal strictly last, no review by maker_run
- approval check exit 0: stage 100, locked true, hadi_ref present, sha == the sha UNIT-FINAL100 approved, written by UNIT-FINAL100 only
- hq note non-empty

## 5. Report + git stamp
Subject: `<instance_id> unit JSON complete`
Trailers: `Job-Type: UNIT-JSON@v4` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
- A child REJECTED: jobs.py review mints `<child>-R` for a different worker (same parent, type, scope); dependents keep waiting on the redo. A child ESCALATED: this parent stays HELD with held_on naming that child; OPS-QUEUE-REPAIR diagnoses it, the replacement is minted with the same parent/type/scope and OPS-INSTANCE-CREATE re-points every unclaimed dependent's depends_on_instances in one fan-out commit; the composite never closes around a hole.
- A source sha changes (PDF, registry or standards): OPS-INSTANCE-CREATE invalidates the dependent children transitively (jobs.py invalidate) and re-mints them; this parent stays HELD.
