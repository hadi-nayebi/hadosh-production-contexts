# U4-WORKSPACE-SCREEN-AUDIT-2

Redo of the shortcut verdict in REV-U4-WORKSPACE-SCREEN-AUDIT.
Census, channels and decision (1) were proven and are not redone;
this redo corrects only the field vocabulary to Blender 4.3.

## Must-fix closed

Field sets diffed against the api/4.3 WorkSpace and Screen pages
(docs.blender.org/api/4.3, fetched Dec 26 2026; we run 4.3.2):
workspace_fields 8 (active_addon, asset_library_reference,
object_mode, owner_ids, screens, tools, use_filter_by_owner,
use_pin_scene); screen_fields 16 (areas, is_animation_playing,
is_scrubbing, is_temporary, show_fullscreen, show_statusbar,
use_follow, use_play_3d_editors, use_play_animation_editors,
use_play_clip_editors, use_play_image_editors,
use_play_node_editors, use_play_properties_editors,
use_play_sequence_editors, use_play_spreadsheet_editors,
use_play_top_left_3d_editor); screen_bools 15; invented_in_sets [].
Screen has no scene field in 4.3 and WorkSpace has no
sequencer_scene or use_scene_time_sync. judge() in
work/u4-workspace-screen-audit/audit.py now refuses any field
outside the 4.3 set UNKNOWN-FIELD by name; the audit README wording
is corrected to the same sets.

## Known-bad first

KNOWN-BAD PASS plants 45 bad 0 through classify()+judge(), including
invented scene, sequencer_scene, use_scene_time_sync and
use_play_bogus_editors plants UNKNOWN-FIELD, bogus
asset_library_reference, negative active_addon and string tools
NONFINITE, int show_statusbar and string use_follow NONFINITE,
beside the original duplicate, blank, NaN-users, non-bool pin and
unknown-kind plants.

## Live re-run unchanged

source 3 judged 3 named_unjudged 0 difference 0, UNRECORDED 3,
top_level_keys 16 counts_keys 13, workspaces_recorded 0
screens_recorded 0 window_managers_recorded 0, count_outside 0,
reference_u3 source 3 UNRECORDED 3, families_csv_rows 3. Run log
identical to the before copy, rerun diff-empty, families.csv
byte-identical to the before copy.

## Decisions corrected in U4-GEN-INPUTS

Decision (1) stands. Decision (2): every workspace declared with
its 4.3 fields named above; use_pin_scene True only with the
pinned scene declared equal to the GEN scene or dropped by name.
Decision (3): every screen declared with its 4.3 fields (area
count, show_statusbar, use_follow, use_play_* and the readonly
booleans) or dropped by name; a screen carries no scene in 4.3, so
no screen-scene declaration exists. Correction note appended to
U4-GEN-INPUTS and depends_on includes this redo, so the GEN check
vocabulary inherits the 4.3 sets.

## Named limits

Names, counts, layouts, areas, pinned scenes, object modes and
window state absent from every dump, judged on plants only;
object_mode enum set, owner_ids and tools content, area types and
regions, window size and position unjudged; source blend workspace
set unmeasured by design (no Blender). Read-only throughout: no
Blender, spec, pins or delivery.
