---
type_id: AB-SPEC
title: A/B spec
group: ab
subgroup: readiness
version: 5
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
side_chats:
- builder
- reviewer
filter_tags:
- ab
- forward
- transcript-or-pdf-ready
ready_when: Hadi prompt recorded with message ref in source
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope
do_not_pick_when: held_on input missing, frozen span, maker would review own work
inputs:
- Hadi prompt message ref
output: 'spec file for ONE in-film A/B region (scene, or whole unit when the change spans scenes): variants, metric, decision rule, hadi_ref, pointer and the ab_region block the live player plays'
estimated_minutes: 6
size_bucket: 10
kill_at_minutes: 20
reviewer: non-maker
review_method: sample 5 claims from report; pass only if <=1/5 wrong, with evidence
film_or_system: film
skills_to_load: []
standards_groups:
- structure
instance_fill:
- objective
- source
- scope
- target_files
- target_paths
- spec_file
- hadi_ref
- pointer
info_flow: A/B
compartment: unit
deliverables:
- kind: spec
  path: plans/job_instances/AB-SPEC-U02-noema-R3B.files/ab_spec.json
  check: jq -e --arg ref HADI-AB-IN-PLAYER-UX-20261219-2308 '.hadi_ref==$ref and .delivery=="in-film" and (.variants|length>=2) and (.variants|all(.[];type=="string" and length>0)) and (.variants|length==(unique|length))
    and (.metric|type=="string" and length>=3) and (.decision_rule|type=="string" and length>=8) and (.pointer|type=="string" and test("^/unit/(beats|scenes)/[0-9]+(/|$)")) and (.ab_region|type=="object")
    and (.ab_region.id|type=="string" and length>0) and (.ab_region.kind=="scene" or .ab_region.kind=="unit") and (.ab_region.from|type=="string") and (.ab_region.to|type=="string") and (if .ab_region.kind=="scene"
    then (.ab_region.scene|type=="string" and length>0) else ((.ab_region.unit|type=="string" and length>0) and (.ab_region.why_unit|type=="string" and length>=8)) end) and ((.ab_region.lead_s // 5)==5)
    and (.links|not)' plans/job_instances/AB-SPEC-U02-noema-R3B.files/ab_spec.json
- kind: submit_record
  path: plans/job_instances/AB-SPEC-U02-noema-R3B.files/submit.md
  check: python3 plans/core/jobs/asset_checks.py note plans/job_instances/AB-SPEC-U02-noema-R3B.files/submit.md --instance AB-SPEC-U02-noema-R3B --require result
hadi_verdict: false
git_schema: {}
written_by: Ravi
reviewed_by: ''
instance_id: AB-SPEC-U02-noema-R3B
type_version: 5
lifecycle: IN_REVIEW
held_on: ''
objective: 'AB-SPEC v5 test round R3B (noema): Unit 2 twice-token scene region: A = current main, B = twice token/pulse/link restyled to match existing look, packaged as its whole scene, played in-film
  with three-circle countdown, default A, post-region jump-back; no separate links. Same input both sides: Hadi 2026-12-19 23:08/23:11 in-film A/B rule pinned in source. accept_output false.'
source:
- path: plans/context/video_build/HADI-AB-IN-PLAYER-UX-20261219-2308.md
  sha: 32d83ae4dd172d39610f66085252ad3136fc6ccd
- path: plans/context/units/unit-02/unit-02-storyboard-v5.pdf
  sha: 4153b3a0079c03ed38820ec36be1905c53001356
- path: plans/context/STANDARDS.json
  sha: 024ec7a1c75647eeef72221626639d7acad3bb80
scope:
  video: section-zero
  unit: unit-02
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/AB-SPEC-U02-noema-R3B.files/ab_spec.json
- plans/job_instances/AB-SPEC-U02-noema-R3B.files/submit.md
- plans/job_instances/AB-SPEC-U02-noema-R3B.md
target_paths: []
may_create_paths:
- /delivery
- /variants
- /metric
- /decision_rule
- /hadi_ref
- /pointer
- /ab_region
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Context-0030
claimed_at: '2026-12-20T05:33:17+00:00'
maker_run: Context-0030
held_since: ''
held_minutes: 0
done_at: '2026-12-20T05:38:24+00:00'
own_minutes: 5.1
attempts: 0
spec_file: plans/job_instances/AB-SPEC-U02-noema-R3B.files/ab_spec.json
hadi_ref: HADI-AB-IN-PLAYER-UX-20261219-2308
pointer: /unit/beats/11
side: noema
run_kind: test
accept_output: false
priority: 3
lead_inbox: inbox_noema
input_sha: cd44162ef3d44f76d866a38450e37bc6c5ee1e54
flaw_checks: []
flaw_condition: none-recorded
critique:
- pass: 1
  by: mint-ahead-2352
  at: '2026-12-20T05:26:23+00:00'
  verdict: clean
  note: 'pass1 minter audit p0 clean after C76 fix (scope: general tag in plans/_hadi_feedback copy, R3 pair deleted whole and reminted R3B); AB-SPEC v5 in-film scene region U2 twice, source identical both
    sides, Hadi 23:08/23:11 pinned, accept_output false, no hold'
  side: ravi
- pass: 2
  by: critic-mintahead-p2
  at: '2026-12-20T05:31:10+00:00'
  verdict: clean
  note: 'pass2 independent: audit PENDING p1 clean; 3 source inputs exist, git hash-object pins match (HADI-AB-IN-PLAYER-UX 32d83ae4, unit-02 storyboard 4153b3a0, STANDARDS 024ec7a1); source identical both
    sides, objective identical except side tag; distinct vs R1/R2 v3 rounds, R3 invalidated remint; held_on empty, priority 3 matches AB-SPEC rounds, type_version 5 = current AB-SPEC v5, accept_output false,
    target_files under own id'
  side: noema
minted_by: noema
history:
- 2026-12-20T05:25:09+00:00 PLANNED->PENDING minted
- 2026-12-20T05:32:17+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-20T05:33:17+00:00 CLAIMABLE->CLAIMED by Context-0030
- 2026-12-20T05:38:24+00:00 CLAIMED->RUNNING
- 2026-12-20T05:38:24+00:00 RUNNING->SUBMITTED output plans/job_instances/AB-SPEC-U02-noema-R3B.files/ab_spec.json
- 2026-12-20T05:41:18+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent
kill_at: '2026-12-20T05:53:17+00:00'
run_by_other_side: ravi-Context Ravi-only second copy (Hadi 2026-12-19 16:42), claimable 0m
paired_makers:
- Context
- Production
step_stamps_missing: true
seal_output: plans/job_instances/AB-SPEC-U02-noema-R3B.files/ab_spec.json
side_review:
  by: Context-agent
  verdict: 'yes'
  evidence: 'sampled 5 claims: (1) checks 2/2 exit0 (2) ab_spec.json sealed (3) pointer kept as minted flagged A-1599 (4) empty b flagged A-1600 no sha invented (5) sha pinned; 0/5 wrong; cites @32d83ae4dd17'
  at: '2026-12-20T05:41:18+00:00'
  independent: false
  maker_lane: context
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-20T05:41:18+00:00'
  independent: false
---

# AB-SPEC — A/B spec

## 1. Start
A/B spec (v5, Hadi 2026-12-19 23:08 + 23:11, verbatim _hadi_feedback/HADI-AB-IN-PLAYER-UX-20261219-2308.md: every A/B is played INSIDE the main live film, never as separate links. The region is one whole scene (smallest; a one-beat change is packaged as its whole scene); a change that spans several scenes makes the whole unit the region; default = keep each A/B inside one scene. 5 s before the region three bottom-corner circles appear (countdown + A + B), no tap = A; after the region the circles return for 5 s and tapping the other version jumps back to region start -5 s. Schema: section-zero/muse-polish/system/compiler/v2/AB_REGIONS.md. v4 submit-record rule kept. In-flight rounds pin v4 and stand). Ready when: Hadi prompt recorded with message ref in source.

If any `source` path is missing or its sha differs: do not start; set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
1. instance front matter (objective, source pins, scope, spec_file, hadi_ref, pointer, target_files)
2. producer outputs for depends_on_instances; unit transcript/PDF context; Hadi prompt record in source; standards structure group; template/lifecycle

## 3. Steps (stamp each step's start time in the job file)
1. Claim (1 min): `python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>` on a fresh head; only the worker whose claim commit lands first proceeds, the loser takes other work.
2. Pick the region (1 min): list the beats the variant changes, map them to scenes (hidden_files/video_build/SCENES.md / root scenes[]). All in one scene -> kind "scene", from/to = that scene's first/last beat. Spans 2+ scenes -> first try to keep the change inside one scene (default: improve every scene individually); if it truly spans scenes, kind "unit", from/to = the unit's first/last beat, and write why_unit naming the scenes it crosses.
3. Write <spec_file> (4 min): delivery "in-film"; >=2 distinct string variants that differ in what the viewer sees/hears (A = main film as it is); a measurable metric (a number a checker or scorer can produce, not a taste word); a decision rule that recomputes the winner from the metric; hadi_ref; pointer at /unit/beats/<i>/... or /unit/scenes/<i>/... where the variant lives; and ab_region {id, kind, scene|unit (+why_unit for unit), from, to, lead_s 5, b: {nodes: {<existing node id>: {field overrides, never id/time}}, assets: {<new id>: {src, sha256}}}}. No separate A/B links (key links must be absent).
4. Seal (1 min): write the submit record plans/job_instances/<instance_id>.files/submit.md (instance: <instance_id> and result: keys; evidence, not a message to any inbox) -> commit exactly target_files ([<spec_file>, plans/job_instances/<instance_id>.files/submit.md, the job file]) -> read <spec_file> back at the new remote head and confirm its blob sha equals the local one before reporting SUBMITTED.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; the JSON diff stays inside `target_paths`; no key added or removed.
- spec complete: delivery in-film; ab_region kind scene (default) or unit (+why_unit), from/to whole scene or whole unit; variants distinct, metric measurable, decision rule recomputes the winner, pointer no shallower than /unit/beats/<i> or /unit/scenes/<i>; no links key; target_files contains the submit record plans/job_instances/<instance_id>.files/submit.md and no lead-inbox note

## 5. Report + git stamp
Subject: `<instance_id> ab-spec done`
Trailers: `Job-Type: AB-SPEC@v5` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`
Report line: readiness stage, evidence, claimed_at/done_at

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at 20 min from claim: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
