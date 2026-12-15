---
type_id: JSON-BEAT
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: composite
children: [JSON-BEAT-SHELL, JSON-BEAT-AUDIO, JSON-CAPTION]
own_minutes: 3             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [JSON-UNIT]
inputs: [unit, beat, transcript_line]
output: "one complete beat entry inside unit-NN.json"
lane: dispatcher
reviewer: different-worker
---

# JSON-BEAT — PROPOSAL

**Why it exists:** Hadi: beat jobs nest smaller jobs. One parent per beat keeps each beat's state visible and lets all beats of a unit run in parallel.

## Purpose
Owns one beat: opens its shell, audio and caption children in that order, and closes when the beat passes the core check on its own.

Children (their time is not counted here): JSON-BEAT-SHELL, JSON-BEAT-AUDIO, JSON-CAPTION.

## Inputs
- `unit`
- `beat`
- `transcript_line`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 3 min)
1. (1 min) Copy the three child type files as instances for this beat, chained shell → audio → caption.
2. (2 min) When the children are done: run the core check on the unit file and filter findings to this beat id; 0 findings for the beat → done.

## Done-check
`python3 plans/core/compartments/compartments_core.py check <unit_file> --standards plans/context/standards/TIMING_STANDARDS.json` shows 0 findings whose beat is this beat.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. MINIMAL unless something failed: beat id, children done 3/3, findings 0.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-BEAT@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-BEAT-01 JSON-BEAT@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
