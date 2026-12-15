---
type_id: JSON-ROOT-JOIN
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: atomic
children: []
own_minutes: 12             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [JSON-STAGE]
inputs: [unit_ids_in_story_order]
output: "root file: video level only (units, music, master, standards, assets, grade)"
lane: dispatcher
reviewer: different-worker
---

# JSON-ROOT-JOIN — PROPOSAL

**Why it exists:** The whole film loads from one root holding the unit order and one include per unit, plus the video-level items (one music track, master loudness, shared assets).

## Purpose
Updates the root so it includes every staged unit file once, in story order, with no inline units or beats, the single music track anchored to openings only, and proves the whole film loads with the expected total duration.

## Inputs
- `unit_ids_in_story_order`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 12 min)
1. (3 min) Write the unit include list in story order from the config; remove any inline unit or stretch include.
2. (3 min) Check music: one track, anchored only to unit/beat openings (C16/C22); shared assets unique (C28 kind present).
3. (3 min) Run the core root check and check_all for the whole film.
4. (3 min) Load proof: scene_load.js on the staging tree; total duration equals the sum of unit durations computed from the unit files.

## Done-check
Root check 0 (C16/C21/C22/C28), check_all exit 0 for the whole film, load proof passes, total duration matches the computed sum.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. STANDARD: units included N/14, total duration, findings 0, staged sha.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-ROOT-JOIN@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-ROOT-JOIN-01 JSON-ROOT-JOIN@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
