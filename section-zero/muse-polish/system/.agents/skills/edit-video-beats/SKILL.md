---
name: edit-video-beats
description: Insert, replace, split, delete, reorder or transfer a Section Zero beat while preserving voice, transitions, camera and adjacent content in Muse JSON.
---

# Edit video beats

Work from `section-zero/muse-polish/system/`. Use [unit ownership](../author-units-and-scenes/SKILL.md) and take a [before snapshot](../verify-video-edits/SKILL.md). Keep the original source untouched while trying the replacement. Name the expected change in duration and the earliest and latest affected joins.

## Trace what the viewer gets

Find the beat ID in the active include chain. Inspect its scene endpoints, unit endpoints, `written`, `words`, `timing`, `visual.nodes`, the unit's `audio_runs`, and every reference in signals, music, A/B regions, story and the root picture tree. Find nodes by ID as well as by beat. Some shared props use a source time window without a beat reference.

| Timing form | Behavior |
| --- | --- |
| `{"src":[10,12]}` | Plays two seconds of the shared picture tree from source time 10. These are source seconds. Keep the source window on a pure move. |
| `{"hold_s":1}` | One second without the legacy picture. Supply local or parent visuals for continuity. |
| `{"lead_s":0.2,"tail_s":0.3}` | Length follows the longest available take plus padding. Requires one narration clip with voices. Draw the picture with local or parent nodes. |

Use one form. A `pause_after_s` value adds time. On a source window the picture clock holds at its end. Check the end pose, including any layer that expires at that exact boundary. Avoid hand-editing derived film starts and ends.

## Choose the operation

- **Insert or replace.** Splice into the ordered beat array. Set the owning IDs. Keep the old ID for the same editorial role, otherwise give the new beats fresh IDs and redirect incoming references by meaning. Record actual words, source and purpose. Register the [take](../align-beat-narration/SKILL.md) and [art](../manage-scene-assets/SKILL.md). A pause between lines can often be expressed with one timing value.
- **Split.** Replace one entry with two. Partition the source window, transcript, word IDs, audio ranges, nodes and local keys. Subtract the cut offset from second-half local times. Put shared motion on the enclosing scene if it spans both halves. Retain the original tail once. Route incoming start cues to the first part and exit cues to the last. Move the scene or unit endpoint if the old beat ended it.
- **Delete.** Remove owned clips and effects, repair both endpoints and handle incoming references before retiring a signal or asset. If this empties a scene, remove or replace its record and resolve its carries. In a B007 deletion trial, removing two pulse definitions left five visual consumers. Trace them, preserve any still needed by B008 and inspect its entry. A compiled timeline can contain unresolved visual references.
- **Reorder.** Move array entries without renumbering unrelated IDs. Rebuild the affected join keys in actual playback order. A B043/B044 swap left a glow at opacity 0 instead of 0.18 even though the sequence resolved. Check pre-roll, overlapping motion, visual focus and word accents.
- **Transfer.** Move the full record to the destination position and set `scene_id`. Repair both scene ranges and all affected start, end and internal join anchors. For a cross-unit transfer, also update `unit`, both unit ranges, audio ownership, private assets and mounted references. Keep shared resources available to every consumer. In a trial moving B043 after B046, its three glow keys moved from U4-S3 to U4-S4 before B047's keys. Its narration followed its beat ID. Review the new camera path at the old gap and the new joins.

## Worked split of B047

This is a timing experiment against the U04 source at `12b3cd2`. Check the actual take and listen for a suitable cut before editing a film. For this take, the measured quiet interval at −35 dB for at least 50 ms spans file seconds 1.37425 to 1.600688. Choose 1.490 s **in the WAV** as a test seam. The take begins 0.430 s after the beat starts, so the beat cut is 1.920 s. Never copy a file time directly into the picture clock. The first part keeps B047. The second becomes B047.1.

1. Split `[315.383380,320.957463]` at beat-local 1.920 s into `[315.383380,317.303380]` and `[317.303380,320.957463]`. Both belong to U4-S4. End that scene at B047.1. Confirm by ear that the seam falls between sentences before assigning the first question to B047 and the remaining sentence to B047.1.
2. Leave the entry pulse at B047. Re-anchor the three scene-node ends and exit fades to B047.1. The old 4.974 and 5.074 offsets become 3.054 and 3.154. Inspect any unit-level or legacy picture that spans the cut.
3. The take starts 0.430 s into the beat (`at` 0.510 minus file speech onset 0.080). The file cut is 1.490 s. For this exact take, the following independent clip objects reproduce the two contiguous ranges. The second `at` is a synchronization reference to the original recording's onset, computed as 0.080 minus 1.490. Its played audio begins at the new beat boundary. With two distinct recordings, measure both afresh.

```json
[
  {"id":"voice-b047","beat":"B047","asset":"ravi-b047","gain":0.7621,
   "at":0.51,"len":1.49,"voices":{"ravi":{"asset":"ravi-b047","len":1.49}}},
  {"id":"voice-b047-pt2","beat":"B047.1","asset":"ravi-b047","gain":0.7621,
   "at":-1.41,"sourceStart":1.49,"voices":{"ravi":{"asset":"ravi-b047","sourceStart":1.49}}}
]
```

Use independent voice maps. Retain every available mode and its own measured trim. An override can inherit the source offset while ignoring the base clip's length. Check both selected windows. The control split keeps B048 at 332.268130 s. Adding 1.770 s after the first part moves B048 to 334.038130 s. The original file tail extends 0.164250 s into the next beat, so listen for overlap at both joins. These checks cover timing only.

Run [verification](../verify-video-edits/SKILL.md). Compare in beat-local time, including both sides of the edit and the unchanged material after it.
