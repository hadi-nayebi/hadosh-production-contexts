---
type_id: JSON-SCENE-SPLIT
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: atomic
children: []
own_minutes: 9             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [JSON-VISUAL-UNIT]
inputs: [unit, visual_narration]
output: "unit.scenes: beat ranges, each with its background decision slot and grammar bundle"
lane: dispatcher
reviewer: different-worker
---

# JSON-SCENE-SPLIT — PROPOSAL

**Why it exists:** Scene is the middle visual lens between unit (story) and beat (audio): a run of beats sharing one background and the assets/grammar that flip with it. (Depends on Hadi approving the scene layer; until then this writes the unit-level background slot.)

## Purpose
Groups one unit's beats into scenes from the PDF's visual narration, so backgrounds and visual grammar can change together. Scenes never straddle units.

## Inputs
- `unit`
- `visual_narration`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 9 min)
1. (3 min) Mark every beat where the PDF's background or visual grammar changes.
2. (4 min) Write scenes as beat ranges in order, each with an empty background decision and its grammar bundle (camera rig, material, light) from the PDF.
3. (2 min) Check: every beat in exactly one scene, scenes tile the unit with no gap or overlap.

## Done-check
Scenes tile the unit exactly; each scene boundary cites the PDF panel where the change happens.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. MINIMAL: unit, scenes N with beat ranges.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-SCENE-SPLIT@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-SCENE-SPLIT-01 JSON-SCENE-SPLIT@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
