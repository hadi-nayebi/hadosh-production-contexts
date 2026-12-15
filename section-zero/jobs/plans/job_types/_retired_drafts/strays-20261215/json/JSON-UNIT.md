---
type_id: JSON-UNIT
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: composite
children: [JSON-BEAT, JSON-UNIT-CHECK, JSON-STAGE]
own_minutes: 10             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [TRANSCRIPT-LOCK]
inputs: [unit, locked_transcript, beat_map, previous_unit_file]
output: "plans/context/compartments/unit-NN.json (staged copy on sz-next)"
lane: dispatcher
reviewer: different-worker
---

# JSON-UNIT — PROPOSAL

**Why it exists:** One parent per unit compartment, so the unit's audio layer has one visible state from empty file to staged.

## Purpose
Owns one unit's compartment from the locked transcript to a staged, checked unit file that plays the unit as audio with captions. It creates the empty container itself (the only thing a parent makes), opens one JSON-BEAT child per beat, then the check and staging children, and closes when all of them are done and reviewed.

Children (their time is not counted here): JSON-BEAT, JSON-UNIT-CHECK, JSON-STAGE.

## Inputs
- `unit`
- `locked_transcript`
- `beat_map`
- `previous_unit_file`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 10 min)
1. (2 min) Read the locked transcript and the beat map for the unit; list beats in story order (ids exactly as in the transcript).
2. (3 min) Create the unit file skeleton: `{"schema": "compartments/3", "unit": {id, visual: {}, sfx: [], beats: []}}` with one empty beat entry per beat id, and `carry_in` copied from the previous unit's `carry_out` (or empty for Unit 1). Run the core check: only C24 (beat without audio) may fire.
3. (2 min) Create the child instances by copying their type files: one JSON-BEAT per beat (in parallel), then JSON-UNIT-CHECK, then JSON-STAGE, each with `depends_on_instances` set.
4. (3 min) When every child is done and reviewed: confirm the unit file on sz-next head equals the checked file (sha), update this instance to done.

## Done-check
Unit file exists with every beat of the locked transcript in order; `python3 plans/core/compartments/check_all.py --config plans/context/compartments.config.json --summary` reports 0 findings for this unit; the JSON-STAGE child shows the file landed on sz-next head (same sha). Children's time is not counted here.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. STANDARD: unit, beats built N/N, check findings 0, staged sha. MINIMAL when only waiting on children (say which).
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-UNIT@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-UNIT-01 JSON-UNIT@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
