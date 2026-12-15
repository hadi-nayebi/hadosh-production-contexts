---
type_id: JSON-STAGE
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: atomic
children: []
own_minutes: 6             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [JSON-UNIT-CHECK]
inputs: [unit, unit_file]
output: "unit file landed on sz-next + load proof"
lane: dispatcher
reviewer: different-worker
---

# JSON-STAGE — PROPOSAL

**Why it exists:** Queued is not landed. Historically many rows were 'done' while their change never reached staging.

## Purpose
Lands one checked unit file on staging and proves it: the file at sz-next head has the same sha, and the scene loads in the player.

## Inputs
- `unit`
- `unit_file`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 6 min)
1. (2 min) `python3 plans/context/stage_writer.py enqueue` the unit file (spool != base, hash checked).
2. (2 min) After the pusher lands it: read the sz-next head copy, compare sha with the checked file.
3. (2 min) Load proof: `node plans/context/scene_load.js` on the staging tree loads without error; one warm frame via `tools/render_slot.sh` only when the change is visual.

## Done-check
sz-next head sha = checked file sha; scene_load exit 0. A spool entry alone does not count.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. STANDARD: unit, staged commit, sha match yes/no, load result.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-STAGE@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-STAGE-01 JSON-STAGE@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
