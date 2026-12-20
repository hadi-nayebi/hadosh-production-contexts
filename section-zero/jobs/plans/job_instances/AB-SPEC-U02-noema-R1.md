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
  path: plans/job_instances/AB-SPEC-U02-noema-R1.files/ab_spec.json
  check: jq -e --arg ref HADI-U1U2-95-ABTEST-20261219-2111 '.hadi_ref==$ref and (.variants|length>=2) and (.variants|all(.[];type=="string" and length>0)) and (.variants|length==(unique|length)) and (.metric|type=="string"
    and length>=3) and (.decision_rule|type=="string" and length>=8) and (.pointer|type=="string" and test("^/unit/(beats|scenes)/[0-9]+(/|$)"))' plans/job_instances/AB-SPEC-U02-noema-R1.files/ab_spec.json
- kind: hq_note
  path: plans/job_instances/AB-SPEC-U02-noema-R1.files/submit.md
  check: python3 plans/core/jobs/asset_checks.py note plans/job_instances/AB-SPEC-U02-noema-R1.files/submit.md --instance AB-SPEC-U02-noema-R1 --require result
git_schema: {}
written_by: Noema
instance_id: AB-SPEC-U02-noema-R1
type_version: 3
lifecycle: DONE
held_on: ''
objective: 'AB-SPEC v3 test round R1 (noema): Unit 2 added-asset restyle A/B: A = current main (twice token/pulse/link images, added arrows and the black arrow as-is), B = same assets restyled to match
  existing Unit 1/Unit 2 asset look (line weight, palette, texture, lettering); spec must define measurable look-match metric and decision rule, variant equal or better in every aspect, Hadi chooses with/without.
  Hadi prompt 2026-12-19 21:11 EST (U1/U2 scored 95, not locked, A/B era; one A/B at a time, workers propose only, taste goes to A/B for Hadi to choose), recorded in source. Same input/version both copies,
  Ravi-only lanes Context=A TestB=B, cross-review by non-maker lane.'
source:
- path: plans/context/video_build/HADI-U1U2-95-ABTEST-20261219-2111.md
  sha: d8174f6a1805c4ad1d9be47c94d12e66debc5471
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
- plans/job_instances/AB-SPEC-U02-noema-R1.files/ab_spec.json
- plans/job_instances/AB-SPEC-U02-noema-R1.files/submit.md
- plans/job_instances/AB-SPEC-U02-noema-R1.md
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
claimed_by: TestB-2225
claimed_at: '2026-12-20T03:27:32+00:00'
done_at: '2026-12-20T03:31:06+00:00'
own_minutes: 3.6
attempts: 0
writer: Noema
reviewer_writer: Ravi
side: noema
run_kind: test
accept_output: false
priority: 3
spec_file: plans/job_instances/AB-SPEC-U02-noema-R1.files/ab_spec.json
hadi_ref: HADI-U1U2-95-ABTEST-20261219-2111
pointer: /unit/beats/11
lead_inbox: inbox_ravi
minted_by: ravi
input_sha: d67d0d0442b879524cadc4ddd3ab680d5b9424f7
flaw_checks: []
flaw_condition: none-recorded
critique:
- pass: 1
  by: unblock2154-critic1
  at: '2026-12-20T03:17:25+00:00'
  verdict: clean
  note: 'pass1: Hadi 21:11 prompt record in source at blob sha, approved/storyboard PDF + STANDARDS pinned, same input_sha both copies, distinct objective per round (U2 restyle R1, U1 restyle R2), spec_file/hadi_ref/pointer
    filled, target note in inbox_ravi, no held_on (input exists now)'
- pass: 2
  by: unblock2154-critic2
  at: '2026-12-20T03:19:30+00:00'
  verdict: clean
  note: 'pass2 distinct critic: paired copy exists same input_sha (R1 d67d0d04, R2 ef351351), Hadi prompt record in source pinned, objective distinct scoped A/B era, deliverable check binds spec variants/metric/decision_rule/hadi_ref/pointer,
    ready_when met, release to CLAIMABLE'
held_since: ''
history:
- 2026-12-20T03:13:09+00:00 PLANNED->PENDING minted
- 2026-12-20T03:20:44+00:00 PENDING->CLAIMABLE inputs ready
- 2026-12-20T03:27:32+00:00 CLAIMABLE->CLAIMED by TestB-2225
- 2026-12-20T03:31:06+00:00 CLAIMED->RUNNING
- 2026-12-20T03:31:06+00:00 RUNNING->SUBMITTED output plans/job_instances/AB-SPEC-U02-noema-R1.files/ab_spec.json
- 2026-12-20T03:34:08+00:00 SUBMITTED->IN_REVIEW side-review yes by TestB-agent
- 2026-12-20T03:46:34+00:00 IN_REVIEW->DONE
maker_run: TestB-2225
held_minutes: 0
hadi_verdict: false
kill_at: '2026-12-20T03:47:32+00:00'
run_by_other_side: ravi-TestB Ravi-only second copy (Hadi 2026-12-19 16:42), claimable 6m
paired_makers:
- TestB
- Production
step_stamps_missing: true
seal_output: plans/job_instances/AB-SPEC-U02-noema-R1.files/ab_spec.json
side_review:
  by: TestB-agent
  verdict: 'yes'
  evidence: 'sampled 5 claims: (1) pointer /unit/beats/11=B021 (2) A current main as-is (3) B restyle-only existing look (4) metric look_match_score sub-scores guards (5) decision B at A+10 no aspect worse
    Hadi chooses; wrong 0/5; cite d8174f6a blob 4153b3a0 checks 2/2'
  at: '2026-12-20T03:34:08+00:00'
side_reviews:
- by: TestB-agent
  verdict: 'yes'
  at: '2026-12-20T03:34:08+00:00'
reviewed_at: '2026-12-20T03:46:34+00:00'
review_wait_minutes: 15.5
review:
  by: ravi-sprint-review-2239
  verdict: 'yes'
  evidence: 'non-maker cross-review maker TestB-2225; checks rerun exit0; sampled 5: (1) pins 3/3 cite d8174f6a1805 4153b3a0079c 024ec7a1c756 (2) variants A main added assets as-is vs B restyle-only U1/U2
    look (3) look_match_score palette line texture lettering sub-scores separate plus guards (4) B gate A+10 no sub-score worse then Hadi with/without choice main unchanged (5) pointer /unit/beats/11 verified
    beats[11]=B021 unit-02 12 beats; 0/5 wrong; session TestB2225 UNCLEAR0 BLOCKED0 SKIP0, partner output not read'
  at: '2026-12-20T03:46:34+00:00'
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
