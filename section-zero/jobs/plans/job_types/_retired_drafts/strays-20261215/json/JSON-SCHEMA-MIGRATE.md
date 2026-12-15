---
type_id: JSON-SCHEMA-MIGRATE
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: atomic
children: []
own_minutes: 15             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [HADI-SCHEMA-APPROVAL]
inputs: [unit, unit_file, schema_change_spec]
output: "unit file in the new schema + identity proof"
lane: dispatcher
reviewer: different-worker
---

# JSON-SCHEMA-MIGRATE — PROPOSAL

**Why it exists:** Schema changes (for example wrapping beats into scenes) must not change the film. 64% of historical migration first passes failed, so the identity proof is part of the job, not a later review.

## Purpose
Applies one agreed schema change to one unit file and proves the film is identical: same beat opens, same durations, same resolved event times.

## Inputs
- `unit`
- `unit_file`
- `schema_change_spec`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 15 min)
1. (3 min) Snapshot resolved times of the current file (beat opens, durations, every event) with the core resolver.
2. (5 min) Apply the change with the converter for that change (e.g. `plans/context/to_compartments3.py` for compartments/3); never by hand-editing many fields.
3. (4 min) Resolve the new file; diff against the snapshot: max |dt| must be 0 (or each difference explained by the spec).
4. (3 min) Core + profile check 0.

## Done-check
Identity diff max |dt| = 0 (or every difference is listed and covered by the spec); check 0. Runs only after Hadi approves the schema change.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. STANDARD: unit, change, identity max |dt|, findings 0.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-SCHEMA-MIGRATE@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-SCHEMA-MIGRATE-01 JSON-SCHEMA-MIGRATE@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
