---
type_id: JSON-UNIT-CHECK
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: atomic
children: []
own_minutes: 6             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [JSON-BEAT, JSON-VISUAL-UNIT]
inputs: [unit, unit_file]
output: "check log + fix list (or 0 findings)"
lane: reviews
reviewer: different-worker
---

# JSON-UNIT-CHECK — PROPOSAL

**Why it exists:** Every timing is deterministically checkable, so a unit is only done at 0 findings. Done by a worker other than the maker.

## Purpose
Runs the generic core and the Section Zero profile validator over one unit file, fixes small findings directly, and opens one fix instance per remaining finding class until 0. Used after the audio fill and again after each visual fill.

## Inputs
- `unit`
- `unit_file`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 6 min)
1. (2 min) Run `python3 plans/core/compartments/compartments_core.py check <unit_file> --standards plans/context/standards/TIMING_STANDARDS.json` and `python3 plans/context/validate_visual_compartments.py <unit_file>`; save the JSON lines.
2. (3 min) Group findings by check id. A finding fixable in under 2 minutes (wrong pointer name, missing `src`) is fixed now; each other class becomes one fix instance of the type that owns that field (e.g. a C02 goes back to JSON-BEAT-AUDIO).
3. (1 min) Re-run both; record the final count.

## Done-check
Both checks report 0 findings for this unit, or every remaining class has an open fix instance with its check id.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. STANDARD: unit, findings before → after, fix instances opened.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-UNIT-CHECK@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-UNIT-CHECK-01 JSON-UNIT-CHECK@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
