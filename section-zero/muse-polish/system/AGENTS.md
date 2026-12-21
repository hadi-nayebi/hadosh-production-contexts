# Editing the Section Zero film

Start here for changes inside this directory. Work from `section-zero/muse-polish/system/`. Read the skill for the operation and the verification skill. Use the approved source for the passage and follow the owning branch's review process.

| Operation | Instructions |
| --- | --- |
| Mount a unit, add a scene, assign its beats | [Author units and scenes](.agents/skills/author-units-and-scenes/SKILL.md) |
| Insert, replace, split, remove, reorder or transfer beats | [Edit video beats](.agents/skills/edit-video-beats/SKILL.md) |
| Add narration, extract word times, synchronize motion | [Align beat narration](.agents/skills/align-beat-narration/SKILL.md) |
| Add or replace artwork, preserve shared objects | [Manage scene assets](.agents/skills/manage-scene-assets/SKILL.md) |
| Check dependencies, timing, playback and isolation | [Verify video edits](.agents/skills/verify-video-edits/SKILL.md) |

## What counts as a contained edit

Change the affected JSON, the intended assets, or both. Replacing one beat with two is valid. Keep changes together so one revert restores the original. Rewiring the two affected joins is part of a move. A longer beat may shift later playback by its duration delta. Unrelated words, relative cue times, assets, camera motion and scene behavior must survive.

Keep film decisions out of the generic player. When a capability is genuinely missing, describe it separately and keep the existing film playable. Never patch a render. Preserve the continuous camera and recognizable objects across every boundary. A structural check alone cannot certify the picture or sound.

Follow the active manifest. The first four runtime units use one file each. Later material can still use fragments. Distinguish the playback unit ID from the PDF source label. Preserve both. Approval of an editing procedure gives no permission to change locked footage, generate narration, merge or publish.
