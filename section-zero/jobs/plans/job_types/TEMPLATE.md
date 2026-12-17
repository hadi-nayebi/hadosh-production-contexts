---
# ===== TYPE FIELDS (fixed; an instance never edits these) =====
type_id: GROUP-NAME            # unique, sortable
group: json                    # transcript|pdf|json|asset|ab|review|delivery|ops|system
subgroup: containers           # readiness line or medium inside the group
version: 1
status: draft-for-review       # draft-for-review | agreed | retired
# graduated_version: <n>         # C138: set ONLY when the star ledger calls the type graduated, to the last star round version, with graduated_at: "<round end ISO>"; check_types refuses a missing or unbacked mark (GAPS-2336)
kind: atomic                   # atomic | composite (composite = waits on children; own work only)
children: []                   # composite only: child type_ids
owner: lane                    # lane (side chats) | main (Ravi/Noema-main workers) | adhoc
default_lane: builder          # ROLE, never a team lane name (Noema review 2026-12-15): builder | reviewer | condenser | lead; each lead's lanes.yaml maps roles to its own side chats
ready_when: "<input class that makes an instance claimable>"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "<type-specific exclusions>"
filter_tags: []                # e.g. [json, audio-line, beat, atomic, transcript-ready]
side_chats: ["builder"]        # roles allowed to claim (same role rule; team lane names like context/learning never appear in a catalog type)
inputs: ["<input class>"]
output: "<what exists when done>"
estimated_minutes: 5           # own operations only; children never counted
size_bucket: 5                 # estimate rounded up: 5 | 10 | 20 | 30 | 60 (no type above 60)
kill_at_minutes: 10            # 2 × size_bucket, clock from claimed_at
reviewer: non-maker            # never the maker
review_method: "sample 5 claims from the report; pass only if ≤1/5 wrong, with evidence"
film_or_system: film           # film | system  (v38 credit)
skills_to_load: []
standards_groups: []           # whole standard GROUPS injected at claim: transcript | audio | visual | structure (Hadi 02:05). Never per-job standards; never values in the type
info_flow: ""                  # one stage of: conversation->standards | transcript | transcript->PDF | PDF->assets | assets->JSON | JSON->live | A/B | review | ops  (Noema r1)
compartment: ""                # depth this type WRITES at: video | unit | segment (PDF layer: unit PDF segment) | scene | beat | none (planning/ops). Checker: target_paths must sit at this depth.
deliverables: []               # every output the done-check proves, by kind; GROUP default in <group>/_GROUP.md, type overrides:
                               #   - {kind: file|json_path|asset_manifest|hq_note|standards, path: "<instance-filled>", check: "<command that exits 0>"}
                               #   hq_note checks: python3 plans/core/jobs/note_check.py <note> --instance <instance_id> [--require k,..] [--words k:N] (never bare test -s/grep; check_types W-NOTE)
                               #   every <placeholder> in a check or path is named in instance_fill (check_types W-FILL)
                               #   a deliverable that proves a file the job only READS (not in target_files) carries input: true
hadi_verdict: false            # true for types whose verdict is Hadi's (stamps, A/B pick, final100): review commit needs trailer Hadi-Ref: <message id>, committer = a lead
git_schema:                    # read by commit_check.py in the commit queue (never a hook). DEFAULT below; a type lists only keys it overrides.
  claim:    {commits: [job_file], status: CLAIMABLE->CLAIMED, trailers: [Job-Type, Instance, Lifecycle], requires: [claimed_by]}
  blocked:  {commits: [job_file, inbox_file], status: CLAIMED|RUNNING->BLOCKED, trailers: [Job-Type, Instance, Lifecycle, Held-On], requires: [held_on, blocker_owner]}
  checkpoint: {commits: [job_file], status: RUNNING->RUNNING, only_if: "size_bucket >= 30"}
  submit:   {commits: [job_file, target_files, inbox_file], status: CLAIMED|RUNNING->SUBMITTED, trailers: [Job-Type, Instance, Lifecycle, Film-Delta, System-Delta, Seal-Output, Own-Minutes, Schema-Version, Run-Id], refuses: [target_renamed_or_deleted, reused_inbox_note, json_shape_change, held_minutes_edited, extra_files, missing_targets, json_outside_target_paths, key_add_remove_outside_may_create, illegal_status_jump, orphan_target_edit], timing: "Own-Minutes = submit commit time - claim commit time - held/blocked minutes (computed by checker; a wrong trailer is refused)"}
  review:   {commits: [job_file, inbox_file], status: SUBMITTED|SEALED|IN_REVIEW->DONE|REJECTED, trailers: [Job-Type, Instance, Lifecycle, Seal-Review, Evidence, Run-Id], reviewer: "non_maker (Run-Id != maker_run, not just a different lane name)", on_reject: "same commit creates <id>-R job file"}
  killed:   {commits: [job_file], status: CLAIMED|RUNNING->KILLED, trailers: [Job-Type, Instance, Lifecycle, Kill-Step], refuses: [target_files]}
  reactivate: {commits: [job_file], status: KILLED|ESCALATED->CLAIMABLE, requires: [change_note]}
  invalidate: {commits: [job_file, dependent_job_files], status: "*->INVALIDATED", requires: [source_sha_changed], trailers: [Source-Sha-Old, Source-Sha-New], made_by: "OPS-INSTANCE-CREATE trigger=source-sha (G3): one commit invalidates every transitive dependent of the changed source and mints fresh copies"}
  condense: {commits: [job_file], may_commit: [type_file, LESSONS], status: DONE|REJECTED->CONDENSED, trailers: [Job-Type, Instance, Lifecycle, Lesson], condenser: not_maker}
  conditional: {if_depends_on: "every depends_on_instances is DONE before claim", if_hq_required: "inbox_file in submit", if_create: "may_create_paths only", if_composite: "parent submit after every child DONE; parent writes only its own paths"}
  merge_order: "TEMPLATE git_schema -> <group>/_GROUP.md git_schema -> type git_schema (key git_schema_override accepted as alias)"
  inbox_file: "plans/hq/<lead inbox>/<instance_id>-<kind>.md (create-only, same commit; jobs and comms share muse/sz-jobs)"
# ===== INSTANCE FIELDS (empty in the type; filled by OPS-INSTANCE-CREATE) =====
instance_id: ""                # <TYPE>-<unit>-<seg/beat/scene>-<n>[-R]
type_version: ""
lifecycle: ""                  # PLANNED|PENDING|HELD|FROZEN|CLAIMABLE|CLAIMED|RUNNING|BLOCKED|SUBMITTED|SEALED|IN_REVIEW|DONE|REJECTED|ESCALATED|KILLED|INVALIDATED|CANCELLED|CONDENSED
held_on: ""                    # exact missing input when HELD/BLOCKED
objective: ""                  # one sentence: what this instance changes
source: []                     # [{path, sha}] locked inputs; a sha change → INVALIDATED
scope: {video: "", unit: "", segment: "", scene: "", beat: ""}
target_files: []               # every file the commit must touch, and nothing else
target_paths: []               # JSON pointers the job may change
may_create_paths: []           # CREATE types only
depends_on_instances: []
parent_instance: ""
redo_of: ""                    # set on -R and reactivated copies
deadline: ""
claimed_by: ""
maker_run: ""                  # runtime run id of the maker, written at submit = trailer Run-Id; reviews must differ
held_since: ""
held_minutes: 0                # queue-measured only; changes only on a commit leaving BLOCKED/HELD
claimed_at: ""
done_at: ""
own_minutes: ""
attempts: 0
run_kind: ""                   # test|production (D21, Hadi 2026-12-16 03:13): set at mint; empty = test. production = a graduated type's remaining instance for this video, picked only by a lane_wake --run-kind production lane (type must be graduated, version not a post-graduation bump); test lanes never pick it
---

# <TYPE_ID> — <title>

## 1. Start
What this job is, its objective, and the instance fields it receives. If any `source` path is missing or its sha differs, do not start: set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
Files to read, in order; research to do; skills to load. Nothing outside this list is needed.

## 3. Steps (timed; stamp each step's start time in the job file)
1. Verify the claim (0 min): lane_wake already claimed this instance (the picker is the only claimer); confirm `claimed_by` = you and sources present at their sha, else HELD as in §1. Never claim again.
2. … typed steps, each line ending with its minute target "(N min)"; estimated_minutes = the sum of these (check_types W-EST) …
n. Seal: write the submit record `plans/job_instances/<instance_id>.files/submit.md` (instance, result, checks; evidence the deliverable checks read, not a message) → final commit with the stamp below → readback at remote head. The worker posts nothing else: review and communication are the side-chat agent's (OPS-LANE-RESPOND), Hadi and cross-lead review are the lead's.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly the job file + `target_files` + the submit record (git_schema submit; the job file and record need not be listed in target_files); JSON diff stays inside `target_paths` (+ `may_create_paths` for CREATE). FILL/LINK add or remove no keys.
- Type-specific checks with commands and expected results.

## 5. Report + git stamp
Subject: `<instance_id> <one-line change>`
Trailers: `Job-Type: <type_id>@v<version>` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at `kill_at_minutes`: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no (decided by the side-chat agent, never the worker) → the engine mints `<id>-R` for a different worker with the attempt trail linked. Second failure → ESCALATED to the lead (type vs input).

## 7. Layers (fixed; check_types W-LAYER refuses a worker-role type that crosses them)
Worker: the steps above, checks, seal, one commit, TLDR with `actions:`. Side-chat agent: verify, first review, decide accept/blocked/rerun, redo/reactivate, team + HQ posts. Lead: mint, priority, cross-lead review, stars, type fixes, Hadi. Why: the worker holds one job's context; the agent is a different session that can judge it and sees the team channels; the lead sees both sides and the plan.
