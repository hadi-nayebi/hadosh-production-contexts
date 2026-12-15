---
type_id: JSON-ELEMENT-PLACE
group: json
version: 1
status: PROPOSAL            # drafted by Ravi 2026-12-15; Noema reviews; not in use until Hadi approves the plan
kind: atomic
children: []
own_minutes: 8             # target own execution, excluding children and waits; measured from claimed_at/done_at
depends_on: [JSON-SCENE-SPLIT, ASSET-REGISTER]
inputs: [unit, beat_or_scene, asset_id, panel_ref]
output: "one layer entry: asset pointer, layer, position, appear/leave anchors"
lane: dispatcher
reviewer: different-worker
---

# JSON-ELEMENT-PLACE — PROPOSAL

**Why it exists:** Hadi: elements are added one per job. Placement is separate from motion, so the picture can be checked before choreography.

## Purpose
Places one registered asset in one beat (or across a scene): its pointer, layer order, frame position and size from the PDF panel, and when it appears and leaves, anchored to words. Adds the asset pointer to the unit or video registry if it is not there yet.

## Inputs
- `unit`
- `beat_or_scene`
- `asset_id`
- `panel_ref`

The instance front matter names the unit (and beat / scene / asset where the type needs it). Everything else comes from this file.

## Steps (own time 8 min)
1. (2 min) Confirm the asset is registered (path, sha, kind); add its pointer to the unit registry, or the video registry if another unit already uses it.
2. (3 min) Write the layer: role/order per the profile, position and size from the PDF panel.
3. (2 min) Anchor appear/leave to words with `std:` offsets (land-on-word, cut-on-word).
4. (1 min) Core + profile check for this beat: 0.

## Done-check
Layer exists, pointer resolves, anchors resolve inside the beat/scene, check 0, position cites the PDF panel.

## Report
Tier rule: MINIMAL = nothing changed (say why), STANDARD = normal, FULL = heavy run. MINIMAL: element id, beat, panel ref.
Every report states own minutes from `claimed_at` → `done_at`.

## Communication
- End of run: one team mailbox message, `python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows <instance_id> --needs-main <yes|no> --body "<change + evidence>"`, included in the same commit as the work.
- `needs_main: yes` only when a Hadi decision, a live push or a Noema answer is required.
- Staging is written only through `plans/context/stage_writer.py enqueue`. Never edit live or the scene JSON on the live branch.

## Git stamp
`<instance_id> JSON-ELEMENT-PLACE@v1 <status> · <one-line change> · own <m> min`

Example: `U06-JSON-ELEMENT-PLACE-01 JSON-ELEMENT-PLACE@v1 done · <what changed> · own 5 min`. Commit through `plans/context/jobcommit.py` (enqueued for the single pusher); the instance file and the end-of-run message go in the same commit. `claimed_at` and `done_at` are stamped from the New York clock at write.
