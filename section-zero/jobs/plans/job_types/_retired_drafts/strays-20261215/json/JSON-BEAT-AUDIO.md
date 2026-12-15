---
type_id: JSON-BEAT-AUDIO
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: atomic
children: []
own_minutes: 4             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [JSON-BEAT-SHELL, AUD-TAKE, AUD-WORDS]
inputs: [unit, beat, take_file, word_table]
output: "beat.audio: take path, sha, take_dur, words inline"
lane: dispatcher
reviewer: different-worker
---

# JSON-BEAT-AUDIO — PROPOSAL

**Why it exists:** Audio is the only stored time source. When a take is swapped, every visual re-times by calculation.

## Purpose
Attaches one beat's take (Ravi TTS until the final run, or a placeholder of the right length) with its sha, duration and the word table INLINE in the beat's audio block.

## Inputs
- `unit`
- `beat`
- `take_file`
- `word_table`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 4 min)
1. (2 min) Write the take block with `plans/context/visual_audio_block.py` (take path, sha, take_dur, words inline). Never a separate onset file.
2. (2 min) Run the core check: C02/C03 (words past the take), C18 (audio placement), C19 (word table from another take) must be 0 for this beat.

## Done-check
Beat audio block present, word table sha = take sha, C02/C03/C18/C19/C24 = 0 for this beat.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. MINIMAL: beat, take sha (8 chars), take_dur, check result.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-BEAT-AUDIO@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-BEAT-AUDIO-01 JSON-BEAT-AUDIO@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
