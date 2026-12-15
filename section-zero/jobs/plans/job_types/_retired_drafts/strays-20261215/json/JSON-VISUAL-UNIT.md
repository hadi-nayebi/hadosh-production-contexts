---
type_id: JSON-VISUAL-UNIT
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: composite
children: [JSON-SCENE-SPLIT, JSON-BACKGROUND, JSON-ELEMENT-PLACE, JSON-CARRY, JSON-UNIT-CHECK, JSON-STAGE]
own_minutes: 8             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [PDF-FINAL100, JSON-UNIT]
inputs: [unit, approved_pdf, visual_narration, asset_list]
output: "unit-NN.json with scenes, backgrounds and placed elements (no motion yet)"
lane: dispatcher
reviewer: different-worker
---

# JSON-VISUAL-UNIT — PROPOSAL

**Why it exists:** Pictures enter the film as JSON decisions pointing to assets, read from the approved PDF. One parent per unit keeps the visual layer's state visible.

## Purpose
Owns one unit's visual layer from the 100% approved PDF to a staged unit file with scenes, backgrounds and every element placed (appear/leave only; motion is the choreography group). Opens the children in dependency order and closes when the staged file matches the PDF's visual narration.

Children (their time is not counted here): JSON-SCENE-SPLIT, JSON-BACKGROUND, JSON-ELEMENT-PLACE, JSON-CARRY, JSON-UNIT-CHECK, JSON-STAGE.

## Inputs
- `unit`
- `approved_pdf`
- `visual_narration`
- `asset_list`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 8 min)
1. (3 min) Read the approved PDF's visual narration and the asset list from ASSET-EXTRACT; list scenes (by background change) and elements per beat.
2. (3 min) Copy child instances: one JSON-SCENE-SPLIT; one JSON-BACKGROUND per scene; one JSON-ELEMENT-PLACE per element (opens as each asset registers; void needs no asset); one JSON-CARRY; then JSON-UNIT-CHECK and JSON-STAGE.
3. (2 min) When all children are done and reviewed: confirm staged sha and close.

## Done-check
Every scene and element named in the PDF's visual narration exists in the staged unit file; check 0; staged sha confirmed. Frame-against-panel proof belongs to the review group.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. STANDARD: unit, scenes N, backgrounds N/N, elements placed N/M, waiting assets list.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-VISUAL-UNIT@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-VISUAL-UNIT-01 JSON-VISUAL-UNIT@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
