---
type_id: JSON-CAPTION
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: atomic
children: []
own_minutes: 5             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [JSON-BEAT-AUDIO]
inputs: [unit, beat]
output: "beat caption entries anchored to words"
lane: dispatcher
reviewer: different-worker
---

# JSON-CAPTION — PROPOSAL

**Why it exists:** Captions follow the words, never fixed times. Unit 7 captions were measured too fast on 10 of 13 beats, so reading speed is checked here.

## Purpose
Splits one beat's text into caption chunks, each anchored to its first and last word (pointers, not numbers), and checks reading speed.

## Inputs
- `unit`
- `beat`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 5 min)
1. (2 min) Chunk the beat text at phrase boundaries (dyslexia-friendly: short lines, no orphan words).
2. (2 min) Anchor each chunk start/end to `{word, edge, off}` pointers with named `std:` offsets.
3. (1 min) Measure characters per second per chunk against the caption reading-speed standard; too fast → re-chunk.

## Done-check
Every word of the beat is in exactly one chunk; every chunk is anchored by pointers; core check 0 for this beat; reading speed within the standard.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. MINIMAL: beat, chunks N, slowest/fastest chars per second.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-CAPTION@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-CAPTION-01 JSON-CAPTION@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
