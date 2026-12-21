---
name: manage-scene-assets
description: Add or replace Section Zero artwork, bind a motion node, or trace shared visual assets across Muse units. Use for asset scope, registration, hashes and object continuity.
---

# Add or replace artwork

Work from `section-zero/muse-polish/system/`. For voice takes use [align-beat-narration](../align-beat-narration/SKILL.md).

## Find the owner first

1. Trace `scenes/section-zero-b001-035.final.json` through its `$include` pointers. For example, `section-zero/unit-04.json#/assets` merges the file's `assets` map into the film registry. Both include paths and media paths resolve from `scenes/`. Asset IDs must be unique across the expanded film.
2. Search all loaded fragments for the ID and its path. Check image nodes, masks, frame sequences, views, object states, variants and the legacy `root` tree. A beat's written description may refer to a shared node drawn elsewhere. Identify the node that actually paints the image.
3. Decide which consumers should change. For a private replacement, keep the existing ID and update its path and digest. For one use of a shared image, register a fresh ID and change only the intended binding. For an approved change to every appearance, update the shared declaration once and verify every consumer.

**Example from B048.** Unit 04 declares `computer-void`. The `b048-screen-void` image under `nodes["film.b046-050"]` → `b048-group` uses it. So does Unit 05's `u5-unit-void`. To change only the screen during entry, register `u04-screen-void-alt` in Unit 04, then change only the screen image's `asset`. Preserve its group, clock, box and opacity keys. Leave the original bytes and ID available for Unit 05. Match the appearance at the B048/B049 handoff or provide a local transition that restores it.

## Register and place a new image

Put the approved bytes at a distinct path. For example, with `scenes/assets/unit-04/marker.png` present, run this from the working directory to print a registry entry with the actual digest.

```sh
python3 - <<'PY'
import hashlib, json, pathlib
src = "assets/unit-04/marker.png"
data = (pathlib.Path("scenes") / src).read_bytes()
print(json.dumps({"u04-marker": {"src": src, "sha256": hashlib.sha256(data).hexdigest()}}))
PY
```

Merge the entry into the unit's existing `assets` map. Add this sample node to the intended beat's `visual.nodes` array. Adapt the placement, timing, rationale and source to the approved artwork. The example uses a 1280 × 720 canvas and a beat at least 1.2 seconds long.

```json
{
  "id": "u04-marker-enter",
  "type": "image",
  "asset": "u04-marker",
  "box": [560, 280, 160, 160],
  "time": [0, 1.2],
  "tracks": {
    "opacity": [[0, 0], [0.2, 1, "smooth"], [1, 1], [1.2, 0, "smooth"]],
    "y": [[0, 292], [0.2, 280, "smooth"]]
  },
  "src": "assets/unit-04/marker.png",
  "why": "Brief marker at the center of the tray"
}
```

Beat nodes use local seconds. On an ordinary unanchored image, x and y keys replace the box coordinates. The example rises 12 pixels to y = 280. The interval excludes its end. A held object can live once on the scene or unit with an explicit entrance and exit. Keep inherited source clocks on existing legacy nodes. Place motion in JSON and preserve shadow, registration point, scale and draw order.

## Preserve shared identity

For a registered object, use `object_id` and an optional `object_state`. Omit `asset` from that node. Follow the root `objects` entry to the default asset or named state. For a new approved pose, bind a distinct state of that same identity. Check `baked_into` consumers and regenerate affected stills from the updated artwork before recording the new source digest. A hash edit alone cannot update the pixels.

## Verify isolation

Reload with a cold cache. Confirm the resolved key, case-sensitive URL, decoded dimensions, transparency and byte digest. Compare the entry, settled pose, exit and adjacent beats at desktop and phone widths. For the B048 example, confirm the Unit 05 URL and digest are unchanged and watch the camera through the screen. Run [verify-video-edits](../verify-video-edits/SKILL.md) and record any checks still pending.
