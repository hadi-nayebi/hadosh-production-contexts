# U4-WORKSPACE-SCREEN-AUDIT

Read-only census of workspace, screen and window-manager datablock state
recorded in `unit4-build/dump/dump-v3.json`, judged against the locked
Unit 3 source through the same judge. Vocabulary from the Blender Python
API 4.3 BlendData, WorkSpace and Screen pages (fetched Dec 26 2026;
we run 4.3.2): workspaces, screens and window_managers are bpy.data
collections. WorkSpace fields are active_addon,
asset_library_reference, object_mode, owner_ids, screens, tools,
use_filter_by_owner and use_pin_scene. Screen fields are areas,
is_animation_playing, is_scrubbing, is_temporary, show_fullscreen,
show_statusbar, use_follow and the use_play_* booleans. Screen has
no scene field in 4.3 (removed in 2.8; scene lives on Window) and
WorkSpace has no sequencer_scene or use_scene_time_sync; any field
outside the 4.3 set refuses UNKNOWN-FIELD by name (redo
U4-WORKSPACE-SCREEN-AUDIT-2, evidence
work/u4-workspace-screen-audit-2/).

## Known-bad first

KNOWN-BAD PASS plants 45 bad 0 through classify()+judge(): duplicate,
blank, whitespace, padded, None and list names NONFINITE; NaN, inf,
bool, string, negative and fractional users NONFINITE; int and string
use_pin_scene, blank and None object_mode,
string screens and blank or None screen entries NONFINITE; NaN,
negative, bool and string areas, int show_fullscreen and
show_statusbar, string is_animation_playing and use_follow
NONFINITE; invented scene, sequencer_scene, use_scene_time_sync and
use_play_bogus_editors fields UNKNOWN-FIELD; plural,
uppercase, hyphenated and joined kind spellings UNKNOWN-KIND.

## Census

u4 source 3 judged 3 named_unjudged 0 difference 0; verdicts
UNRECORDED 3. top_level_keys 16 counts_keys 13, families_in_top_level 0
families_in_counts 0, workspaces_recorded 0 screens_recorded 0
window_managers_recorded 0. The synonym census across dump, geom, sdna
and extras claims only the source filepath (workspace 1 per file) and
the CRT screen surround object and action names (screen 4 in dump,
screen 3 in geom, screen 4 in sdna); field_synonyms count_outside 0.
The extractor reads workspace 0, window_manager 0, bpy.data.workspaces
0 and bpy.data.screens 0 times (screen 1 is an unrelated word).
families_csv_rows 3. Locked Unit 3 reference, same judge:
reference_u3 source 3 judged 3 named_unjudged 0 difference 0, verdicts
UNRECORDED 3, reference_u3_top_level_keys 16 families_in_top_level 0.
Re-run diff-empty, CSV byte-identical.

## Finding

Workspace, screen and window-manager state is a total blind spot in
dump-v3: no family is recorded, so the source blend's workspace set,
screen layouts, pinned scenes, object modes and active window state
are all invisible. Unlike a zero-count family, these datablocks always
exist in a blend file, so presence is unmeasured, not zero. The one
film-relevant risk is use_pin_scene: a workspace with a pinned scene
switches the active scene when activated, so an undeclared pinned
workspace could change what a later open or build session renders.

## Decisions in U4-GEN-INPUTS

(1) GEN workspaces, screens and window managers declared by name, or
the factory-default set declared by name; GEN check reads
bpy.data.workspaces, bpy.data.screens and bpy.data.window_managers
from the built scene re-proving zero NONFINITE and UNKNOWN-KIND, an
undeclared extra refused by name. (2) Every workspace declared with
its 4.3 fields (active_addon, asset_library_reference, object_mode,
owner_ids, screens, tools, use_filter_by_owner, use_pin_scene);
use_pin_scene True only with the pinned scene declared and equal to
the GEN scene, or dropped by name. (3) Every screen declared with
its 4.3 fields (area count, show_statusbar, use_follow, use_play_*
and the readonly booleans) or dropped by name; a screen carries no
scene in 4.3, so no screen-scene declaration exists.

## Named limits

Workspace and screen names, counts, layouts, areas, pinned scenes,
object modes and window state are absent from every dump, judged on
plants only; the object_mode enum set, owner_ids and tools content,
area types and regions, and window size and position are unjudged; the source blend's actual workspace set is
unmeasured by design (no Blender). Read-only throughout: no Blender,
spec, pins or delivery.
