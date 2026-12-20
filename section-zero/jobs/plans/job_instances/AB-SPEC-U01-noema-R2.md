---
type_id: AB-SPEC
title: A/B spec
group: ab
subgroup: readiness
version: 3
status: draft-for-review
kind: atomic
children: []
owner: lane
role: builder
default_lane: builder
ready_when: Hadi prompt recorded with message ref in source
pick_when: lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on same scope
do_not_pick_when: held_on input missing, frozen span, maker would review own work
filter_tags:
- ab
- forward
- transcript-or-pdf-ready
side_chats:
- builder
- reviewer
inputs:
- Hadi prompt message ref
output: spec file with variants, metric, decision rule and hadi_ref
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
- lead_inbox
compartment: unit
info_flow: A/B
deliverables:
- kind: spec
  path: plans/job_instances/AB-SPEC-U01-noema-R2.files/ab_spec.json
  check: jq -e --arg ref HADI-U1U2-95-ABTEST-20261219-2111 '.hadi_ref==$ref and (.variants|length>=2) and (.variants|all(.[];type=="string" and length>0)) and (.variants|length==(unique|length)) and (.metric|type=="string"
    and length>=3) and (.decision_rule|type=="string" and length>=8) and (.pointer|type=="string" and test("^/unit/(beats|scenes)/[0-9]+(/|$)"))' plans/job_instances/AB-SPEC-U01-noema-R2.files/ab_spec.json
- kind: hq_note
  path: plans/job_instances/AB-SPEC-U01-noema-R2.files/submit.md
  check: python3 plans/core/jobs/asset_checks.py note plans/job_instances/AB-SPEC-U01-noema-R2.files/submit.md --instance AB-SPEC-U01-noema-R2 --require result
git_schema: {}
written_by: Noema
instance_id: AB-SPEC-U01-noema-R2
type_version: 3
lifecycle: DONE
held_on: ''
objective: 'AB-SPEC v3 test round R2 (noema): Unit 1 added-asset A/B: A = current main (added arrows and scene vignette/wash as-is), B = same elements restyled/removed to match existing Unit 1 asset look;
  spec must define measurable look-match metric and decision rule, variant equal or better in every aspect, Hadi chooses with/without. Hadi prompt 2026-12-19 21:11 EST (U1/U2 scored 95, not locked, A/B
  era; one A/B at a time, workers propose only, taste goes to A/B for Hadi to choose), recorded in source. Same input/version both copies, Ravi-only lanes Context=A TestB=B, cross-review by non-maker lane.'
source:
- path: plans/context/video_build/HADI-U1U2-95-ABTEST-20261219-2111.md
  sha: d8174f6a1805c4ad1d9be47c94d12e66debc5471
- path: plans/context/units/unit-01/unit-01-APPROVED-v9.pdf
  sha: 99451b012f82a01683fd78cfeff7a1b435e1dbc7
- path: plans/context/STANDARDS.json
  sha: 024ec7a1c75647eeef72221626639d7acad3bb80
scope:
  video: section-zero
  unit: unit-01
  segment: ''
  scene: ''
  beat: ''
target_files:
- plans/job_instances/AB-SPEC-U01-noema-R2.files/ab_spec.json
- plans/job_instances/AB-SPEC-U01-noema-R2.files/submit.md
- plans/job_instances/AB-SPEC-U01-noema-R2.md
target_paths: []
may_create_paths:
- /variants
- /metric
- /decision_rule
- /hadi_ref
- /pointer
depends_on_instances: []
parent_instance: ''
redo_of: ''
deadline: ''
claimed_by: Context-2223
claimed_at: '2026-12-20T03:25:40+00:00'
done_at: '2026-12-20T03:27:43+00:00'
own_minutes: 2.0
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: noema
run_kind: test
accept_output: false
priority: 3
spec_file: plans/job_instances/AB-SPEC-U01-noema-R2.files/ab_spec.json
hadi_ref: HADI-U1U2-95-ABTEST-20261219-2111
pointer: /unit/beats/0
lead_inbox: inbox_ravi
minted_by: ravi
input_sha: ef35135167e27906af640206edf73dcc53d0ac06
flaw_checks: []
flaw_condition: none-recorded
critique:
- pass: 1
  by: unblock2154-critic1
  at: '2026-12-20T03:17:34+00:00'
  verdict: clean
  note: 'pass1: Hadi 21:11 prompt record in source at blob sha, approved/storyboard PDF + STANDARDS pinned, same input_sha both copies, distinct objective per round (U2 restyle R1, U1 restyle R2), spec_file/hadi_ref/pointer
    filled, target note in inbox_ravi, no held_on (input exists now)'
- pass: 2
  by: unblock2154-critic2
  at: '2026-12-20T03:19:39+00:00'
  verdict: clean
  note: 'pass2 distinct critic: paired copy exists same input_sha (R1 d67d0d04, R2 ef351351), Hadi prompt record in source pinned, objective distinct scoped A/B era, deliverable check binds spec variants/metric/decision_rule/hadi_ref/pointer,
    ready_when met, release to CLAIMABLE'
held_since: ''
history:
- 2026-12-20T03:16:31+00:00 PLANNED->PENDING minted
- 2026-12-20T03:20:44+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-20T03:25:40+00:00 CLAIMABLE->CLAIMED by Context-2223
- 2026-12-20T03:27:43+00:00 CLAIMED->RUNNING
- 2026-12-20T03:27:43+00:00 RUNNING->SUBMITTED output plans/job_instances/AB-SPEC-U01-noema-R2.files/ab_spec.json
- 2026-12-20T03:30:28+00:00 SUBMITTED->IN_REVIEW side-review yes by Context-agent
- 2026-12-20T03:45:53+00:00 IN_REVIEW->DONE
maker_run: Context-2223
held_minutes: 0
hadi_verdict: false
kill_at: '2026-12-20T03:45:40+00:00'
run_by_other_side: ravi-Context Ravi-only second copy (Hadi 2026-12-19 16:42), claimable 4m
paired_makers:
- Context
step_stamps_missing: true
seal_output: plans/job_instances/AB-SPEC-U01-noema-R2.files/ab_spec.json
side_review:
  by: Context-agent
  verdict: 'yes'
  evidence: 'sampled 5 claims: (1) variants present (2) metric present (3) decision_rule present (4) pointer present (5) 3/3 source pins verified; 0/5 wrong; cites @d8174f6a1805; checks 2/2 exit0'
  at: '2026-12-20T03:30:28+00:00'
side_reviews:
- by: Context-agent
  verdict: 'yes'
  at: '2026-12-20T03:30:28+00:00'
reviewed_at: '2026-12-20T03:45:53+00:00'
review_wait_minutes: 18.2
review:
  by: ravi-sprint-review-2239
  verdict: 'yes'
  evidence: 'non-maker cross-review maker Context-2223; checks rerun exit0; sampled 5: (1) pins 3/3 cite d8174f6a1805 99451b012f82 024ec7a1c756 (2) variants A main as-is vs B arrows restyled vignette restyled/removed
    (3) look_match 4 sub-penalties reported separately (4) B gate +10 sub-penalty tolerance mask-only diff then Hadi chooses (5) hadi_ref HADI-U1U2-95-ABTEST-20261219-2111 pointer /unit/beats/0 as minted
    fill A-1574; 0/5 wrong; session UNCLEAR0 BLOCKED0 SKIP0'
  at: '2026-12-20T03:45:53+00:00'
---
# AB-SPEC — A/B spec
## 1. Start
A/B spec. Ready when: Hadi prompt. Missing/sha-mismatch source: HELD held_on exact input, seal BLOCKED, take other work.
## 2. Context
Instance front matter; producer outputs for depends_on; unit transcript/PDF context; Hadi ARC/walkthrough; standards; template/lifecycle. Nothing else needed.
## 3. Steps
1. Claim: `python3 plans/core/jobs/jobs.py claim <instance_id> --by <lane>` on a fresh head; only the worker whose claim commit lands first proceeds, the loser takes other work. (~1 min)
2. Write <spec_file>: >=2 distinct string variants that differ in what the viewer hears/sees, a measurable metric (a number a checker or scorer can produce, not a taste word), a decision rule that recomputes the winner from the metric, hadi_ref, and pointer at /unit/beats/<i>/... or /unit/scenes/<i>/... where the variant value will live. (~4 min)
3. Seal: commit exactly target_files ([<spec_file>, plans/hq/<lead_inbox>/<instance_id>-submit.md], note carrying `instance: <instance_id>` and `result:` keys), push, read <spec_file> back at the new remote head and confirm its blob sha equals the local one before reporting SUBMITTED. (~1 min)
## 4. Done-check (deterministic)
- Commit touches exactly target_files; JSON diff inside target_paths (+may_create_paths CREATE only); FILL/LINK no key add/remove.
- spec complete: variants distinct strings, metric measurable, decision rule recomputes the winner, pointer no shallower than /unit/beats/<i> or /unit/scenes/<i>; target_files contains the hq note path.
## 5. Report + git stamp
Subject instance_id change. Trailers Job-Type:AB-SPEC@v3 Lifecycle:SUBMITTED Film-Delta System-Delta Seal-Output Seal-Review:pending Own-Minutes Schema-Version:1. Report readiness stage, evidence, claimed_at/done_at.
## 6. Failure
Checker refusal fix once, second FAILED cause. Kill at 20 min: never merge partial, step+cause, change something, reactivate; twice ESCALATED type-vs-input. Review no REJECTED -R different worker.
