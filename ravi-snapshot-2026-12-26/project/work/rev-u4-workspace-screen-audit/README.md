# REV-U4-WORKSPACE-SCREEN-AUDIT

Verdict: **shortcut** — one must-fix. Census, channels and decisions
(1) are proven; redo scope is exactly the must-fix below.

## Critical list covered

- Scratch-copy rerun (real copy, inode differs): known-bad log
  diff-empty, 38 plants bad 0 through classify()+judge(); run.log and
  rerun.log identical, families.csv 3 rows.
- Own census re-derived from the dumps: u4 top_level_keys 16
  counts_keys 13, families_in_top_level 0 families_in_counts 0;
  source 3 judged 3 named_unjudged 0 difference 0, UNRECORDED 3.
  Reference Unit 3: source 3 UNRECORDED 3, top_level_keys 16.
  Presence is unmeasured, not zero — these datablocks always exist in
  a blend; the blind spot is real and named.
- Blind spot measured: extractor reads workspace 0, window_manager 0,
  bpy.data.workspaces/screens/window_managers 0; its one "screen" hit
  is "move on screen" prose. Broader synonym census (builder patterns
  plus sequencer_scene, use_scene_time_sync, show_fullscreen,
  is_animation_playing, object_mode) over dump/geom/sdna/extras:
  count_outside 0 once the filepath and CRT screen-surround names are
  claimed.
- Decisions (1)–(3) verified in U4-GEN-INPUTS; depends_on includes
  the audit.
- Unseen plants: padded/tuple kind UNKNOWN-KIND; use_filter_by_owner
  int NONFINITE; blank recorded name NONFINITE (fail closed).

## MUST-FIX (c — feeds the GEN check vocabulary)

The claimed field vocabulary is not the Blender 4.3 struct — the
version we run (4.3.2). Diffed myself against the api/4.3 pages
(fetched Dec 26 2026):

- `Screen.scene` ("never None") does not exist in 4.3. It is the
  Blender 2.79 field, removed in 2.8 (scene moved to Window). The
  4.3 Screen fields are areas, is_animation_playing, is_scrubbing,
  is_temporary, show_fullscreen, show_statusbar, use_follow and
  use_play_*.
- `WorkSpace.sequencer_scene` and `WorkSpace.use_scene_time_sync`
  are absent from the 4.3 WorkSpace page (fields: active_addon,
  asset_library_reference, object_mode, owner_ids, screens, tools,
  use_filter_by_owner, use_pin_scene).

judge() judges screen scene, and decisions (2)/(3) written into
U4-GEN-INPUTS declare sequencer_scene, use_scene_time_sync and every
screen's scene — a GEN check reading those attributes on the built
scene raises AttributeError mid-session in Blender 4.3.2, the same
class as the viewlayer and armature vocabulary shortcuts. Redo scope
exactly: judge/README/decisions corrected to the 4.3 field sets
(screen scene and the two workspace fields dropped or replaced by
the real 4.3 fields, named), known-bad plants for the corrected
vocabulary; census, channels and decision (1) already proven — do
not redo those.

## Archive

2 rows appended, lesson folded into worker_research same hour —
(1) judge() identity holes: case-variant sibling, duplicate siblings
omitted, huge users, areas 0, duplicate screen entries, nonsense
object_mode PASS plants (live families recorded 0, consumer declares
every workspace/screen by name, GEN check reads built scene);
(2) named limit omits unrecorded Screen/WorkSpace fields
is_scrubbing/is_temporary/show_statusbar/use_follow/use_play_*/
active_addon/tools (consumer declares every workspace/screen
explicitly). archive_report.py --check: my rows valid; one
pre-existing dead target (line 418, SKILLS-UNJUDGED-LINES-1325 done
without resolution record) and pre-existing SKILL GAP lines
(printed-dimension x25 etc.) owned elsewhere.

Ravi registers the redo and refills.
