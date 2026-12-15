---
# ===== TYPE FIELDS (fixed; an instance never edits these) =====
type_id: GROUP-NAME            # unique, sortable
group: json                    # transcript|pdf|json|asset|ab|review|delivery|ops|system
subgroup: containers           # readiness line or medium inside the group
version: 1
status: draft-for-review       # draft-for-review | agreed | retired
kind: atomic                   # atomic | composite (composite = waits on children; own work only)
children: []                   # composite only: child type_ids
owner: lane                    # lane (side chats) | main (Ravi/Noema-main workers) | adhoc
default_lane: dispatcher       # lane that normally claims it
ready_when: "<input class that makes an instance claimable>"
pick_when: "lifecycle CLAIMABLE, sources present at sha, not FROZEN, no other claim on the same scope"
do_not_pick_when: "<type-specific exclusions>"
filter_tags: []                # e.g. [json, audio-line, beat, atomic, transcript-ready]
side_chats: []                 # lanes allowed to claim
inputs: ["<input class>"]
output: "<what exists when done>"
estimated_minutes: 5           # own operations only; children never counted
size_bucket: 5                 # estimate rounded up: 5 | 10 | 20 | 30 | 60 (no type above 60)
kill_at_minutes: 10            # 2 × size_bucket, clock from claimed_at
reviewer: non-maker            # never the maker
review_method: "sample 5 claims from the report; pass only if ≤1/5 wrong, with evidence"
film_or_system: film           # film | system  (v38 credit)
skills_to_load: []
requires_standards: []         # keys into video.json standards{} (e.g. visual_creation, rig, lettering); injected at claim. Type names KEYS only, never values (types are video-agnostic)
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
claimed_at: ""
done_at: ""
own_minutes: ""
attempts: 0
---

# <TYPE_ID> — <title>

## 1. Start
What this job is, its objective, and the instance fields it receives. If any `source` path is missing or its sha differs, do not start: set `lifecycle: HELD`, `held_on: <exact input>`, seal a BLOCKED note, take other claimable work.

## 2. Context gathering (before any change)
Files to read, in order; research to do; skills to load. Nothing outside this list is needed.

## 3. Steps (timed; stamp each step's start time in the job file)
1. Claim: fresh-head check (CLAIMABLE, unclaimed, sources present, not FROZEN) → write `claimed_by`, `claimed_at` → commit before work.
2. … typed steps with minute targets …
n. Seal: final commit with the stamp below → readback at remote head → one-line note to the lead inbox.

## 4. Done-check (deterministic, against this instance's front matter)
- Commit touches exactly `target_files`; JSON diff stays inside `target_paths` (+ `may_create_paths` for CREATE). FILL/LINK add or remove no keys.
- Type-specific checks with commands and expected results.

## 5. Report + git stamp
Subject: `<instance_id> <one-line change>`
Trailers: `Job-Type: <type_id>@v<version>` · `Lifecycle: SUBMITTED` · `Film-Delta: <none|what>` · `System-Delta: <none|what>` · `Seal-Output: <path>` · `Seal-Review: pending` · `Own-Minutes: <m>` · `Schema-Version: 1`

## 6. Failure
- Checker refusal: fix once with the same worker; second refusal → FAILED with cause.
- Kill at `kill_at_minutes`: stop, never merge partial work; OPS-QUEUE-REPAIR finds the step and cause, something changes, then reactivate (never unchanged). Killed twice → ESCALATED.
- Review no → REJECTED, `<id>-R` for a different worker. Second failure → ESCALATED (type vs input).
