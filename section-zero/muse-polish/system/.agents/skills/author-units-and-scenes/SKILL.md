---
name: author-units-and-scenes
description: Mount a Section Zero unit, add a scene, populate it with beats, or check ownership across the Muse root manifest and unit files.
---

# Author units and scenes

Work from `section-zero/muse-polish/system/`. Trace the scene URL the player actually receives. The reviewed entry is `scenes/section-zero-b001-035.final.json`. Its historical filename understates its contents. Follow its active `$include` pointers. The archived chunks and `_chunkmap.json` do not drive playback.

## Read the structure

The current compiler expands arrays in place and merges object maps by key. The expanded `beats` array defines playback order. Unit and scene `beats` each name **two inclusive endpoints**, even for one beat. Each beat carries `unit` and `scene_id`. A scene must span a contiguous run inside its unit. Numeric labels and the order of the scene descriptions cannot reorder playback.

The first four unit files contain parallel sections. Keep their references consistent in the same edit. In U04, the scene `U3-S6` cites the original PDF and contains B036. Its playback owner is `U04`. Preserve that mapping when editing.

## Mount a new unit

1. Choose an unused stable unit ID and file path. Search the expanded film for duplicate IDs. Identify the two neighbors, their camera poses and motion, carried objects, sound tails and expected duration change. Save a [before snapshot](../verify-video-edits/SKILL.md).
2. Create a file beside `scenes/section-zero/unit-04.json`. This small exercise uses a single scene with a visible, silent two-beat marker. Use it only on a disposable copy. For the exercise, place the new unit after U04 and before U05. Replace the example IDs, source and staging with the approved material for production.

```json
{
  "unit": [{"id":"UX","name":"Timing test","beats":["X1","X2"]}],
  "scenes": [{
    "id":"UX-S1","unit":"UX","title":"Marker hold","beats":["X1","X2"],
    "visual":{"nodes":[{
      "id":"ux-marker","type":"group","box":[620,340,40,40],
      "style":{"background":"#dfab54","borderRadius":"50%"},
      "time":[0,["@X2","beat_end"]],"children":[]
    }]}
  }],
  "beats": [
    {"id":"X1","unit":"UX","scene_id":"UX-S1","timing":{"hold_s":0.5}},
    {"id":"X2","unit":"UX","scene_id":"UX-S1","timing":{"hold_s":0.5}}
  ],
  "audio_runs": {"audio-ux":[]},
  "assets": {}, "signals": {}, "cues": {}, "tracks": {}
}
```

3. For a file named `unit-x.json`, add the following entries to the root. Each row refers to an existing container. Insert array items in the intended position. Append map pointers to their existing `$include` lists. Keep all other entries.

| Root container | Entry |
| --- | --- |
| `units` | `{"$include":"section-zero/unit-x.json#/unit"}` |
| `scenes` | `{"$include":"section-zero/unit-x.json#/scenes"}` |
| `beats` | `{"$include":"section-zero/unit-x.json#/beats"}` |
| `audio` | `{"$include":"section-zero/unit-x.json#/audio_runs/audio-ux"}` |
| `assets.$include` | `"section-zero/unit-x.json#/assets"` |
| `signals.$include` | `"section-zero/unit-x.json#/signals"` |
| `cues.$include` | `"section-zero/unit-x.json#/cues"` |
| `tracks.$include` | `"section-zero/unit-x.json#/tracks"` |

4. Include any additional maps actually used, such as `spaces`. An array pointer must select an array. A map pointer must select an object with unique keys. Include each run once. New local layers belong in `visual.nodes`. Existing legacy `nodes` blocks are explicitly mounted inside the root picture tree. Copying such a block into a new file alone does not mount it.
5. Resolve again. The example adds one unit, one scene, two beats and 1.000 s. The marker spans the join at 0.500 s. Check its appearance, then remove the exercise from the working copy. Recheck the actual production edit separately.

## Add a scene inside a mounted unit

Insert a scene record in `scenes` and its ordered records in `beats`. For one beat use `["X1","X1"]`. For more, set the second endpoint to the last new ID. Shorten any former owner’s range and extend the unit endpoints only when its outer boundaries change. Splitting the middle of a scene requires two remaining contiguous ranges with distinct IDs or a revised placement.

Put a shared background, camera or prop on the narrowest parent spanning its use. Scene times are relative to scene start. An anchor such as `["@X2","beat_end"]` follows X2. A scene cannot anchor outside itself. Preserve each object's identity, the camera's position, heading, velocity and lighting across both joins. Declare the actual source and purpose of production layers.

Populate the scene using [beat edits](../edit-video-beats/SKILL.md), [audio and timing](../align-beat-narration/SKILL.md) and [assets](../manage-scene-assets/SKILL.md). Reuse mounted runs and maps. Verify the new unit in context and check neighboring units after the expected time shift.
