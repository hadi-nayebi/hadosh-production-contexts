---
type_id: JSON-CARRY
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: atomic
children: []
own_minutes: 6             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [JSON-ELEMENT-PLACE]
inputs: [unit, previous_unit_file, next_unit_file]
output: "carry_out / carry_in entries matching across the boundary"
lane: dispatcher
reviewer: different-worker
---

# JSON-CARRY — PROPOSAL

**Why it exists:** Visuals carry from unit to unit. 23% of historical carry work needed redoing, so the contract is its own checked job.

## Purpose
Writes what objects and states one unit hands to the next (`carry_out`) and checks they match the next unit's `carry_in` (and this unit's `carry_in` matches the previous `carry_out`).

## Inputs
- `unit`
- `previous_unit_file`
- `next_unit_file`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 6 min)
1. (2 min) List objects alive at the unit's last beat and their end state (position, colour, visibility).
2. (2 min) Write `carry_out`; compare with the next unit's `carry_in` (and previous unit's `carry_out` with this `carry_in`).
3. (2 min) Core check C23 = 0 on both boundaries; a mismatch on the neighbour opens a fix instance for that unit.

## Done-check
C23 = 0 on both boundaries of this unit, or a fix instance exists for the neighbour.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. MINIMAL: unit, objects carried out N, C23 result both sides.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-CARRY@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-CARRY-01 JSON-CARRY@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
