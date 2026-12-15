---
type_id: JSON-BACKGROUND
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: atomic
children: []
own_minutes: 8             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [JSON-SCENE-SPLIT]
inputs: [unit, scene, background_decision]
output: "scene background: asset pointer or none, visible/invisible state, motion track"
lane: dispatcher
reviewer: different-worker
---

# JSON-BACKGROUND — PROPOSAL

**Why it exists:** The most basic visual layer, built first. The void is a decision (no background, or invisible), not an image asset (Hadi 2026-12-14 18:56).

## Purpose
Sets one scene's background decision: the asset pointer (or none), its visible/invisible state, and any background motion (zoom, pan, infinite zoom, 3D camera path) as events anchored to beats inside the scene.

## Inputs
- `unit`
- `scene`
- `background_decision`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 8 min)
1. (2 min) Read the scene's PDF narration; choose pointer or none, and the state.
2. (2 min) If an asset: confirm it is registered in assets/ with path, sha and kind (C28); add its pointer.
3. (2 min) Write motion events as `{anchor, off}` inside the scene only; offsets as `std:` names.
4. (2 min) Core check: C17 (background placement) and C13 (resolved inside container) = 0 for the scene.

## Done-check
Scene has exactly one background decision; pointer resolves (or none); all events resolve inside the scene; check 0.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. MINIMAL: scene, decision (asset id / void), events N.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-BACKGROUND@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-BACKGROUND-01 JSON-BACKGROUND@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
