---
type_id: JSON-BEAT-SHELL
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: atomic
children: []
own_minutes: 5             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [JSON-UNIT]
inputs: [unit, beat, transcript_line]
output: "beat entry: id, src, text, lead/tail, pause_after_s"
lane: dispatcher
reviewer: different-worker
---

# JSON-BEAT-SHELL — PROPOSAL

**Why it exists:** The closed container everything in a beat anchors to. Pauses are values, never gaps in a timeline.

## Purpose
Fills one beat's container: id, `src` (the locked transcript file and line), the exact transcript text, lead and tail values, and `pause_after_s`. No film time is stored.

## Inputs
- `unit`
- `beat`
- `transcript_line`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 5 min)
1. (1 min) Copy the transcript line verbatim from the locked transcript (character for character).
2. (2 min) Set `src` to the locked transcript path + line; set lead/tail and `pause_after_s` from the unit's standards (or the PDF's visual narration if it already exists for this unit).
3. (2 min) Run the core check; findings for this beat other than C24 (audio not yet attached) = fix before done.

## Done-check
Beat text equals the locked transcript line byte for byte; `src` present (missing `src` is a validator error); core check shows no finding for this beat except C24.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. MINIMAL: beat id, pause value, check result.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-BEAT-SHELL@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-BEAT-SHELL-01 JSON-BEAT-SHELL@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
