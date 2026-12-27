# REV-U4-WORKSPACE-SCREEN-AUDIT-2

Verdict: **right way** — no must-fix. The round-1 must-fix
(invented Screen.scene, WorkSpace.sequencer_scene/use_scene_time_sync
in the claimed vocabulary and GEN decisions) is closed.

## Critical list covered

- Scratch-copy reruns diff-empty (real copy, inode differs, csv
  redirected to scratch): known-bad log (45 plants bad 0 through
  classify()+judge(), incl. invented scene/sequencer_scene/
  use_scene_time_sync UNKNOWN-FIELD), run log and families.csv
  byte-identical to the builder's and the before copies.
- Census re-derived independently (census.py/census.log): u4
  top_level_keys 16 counts_keys 13, families present none; source 3
  judged 3 named_unjudged 0 difference 0, UNRECORDED 3. Reference
  Unit 3: source 3 UNRECORDED 3, top_level_keys 16. Presence
  unmeasured, not zero, as claimed.
- Vocabulary diffed against the doc myself: workspace_fields 8,
  screen_fields 16, screen_bools 15, invented_in_sets []. The
  current-API WorkSpace page carries sequencer_scene and
  use_scene_time_sync, but both landed in Blender 5.0 (sequencer
  scene per workspace, scene time sync), so they are absent from
  4.3.2 as the redo claims; ONLINE_ESSENTIALS is likewise a 5.2
  asset-library value and the judge refuses it NONFINITE, correct
  for 4.3. Declare-by-name with built-scene read-back is the
  professional carry.
- Broader synonym census (12 patterns incl. sequencer_scene,
  use_scene_time_sync, show_statusbar, is_scrubbing,
  asset_library_reference, active_addon, owner_ids, use_play_)
  over dump/geom/sdna/extras: count_outside 0 once the filepath and
  CRT screen-surround names are claimed.
- Decisions corrected in U4-GEN-INPUTS: decision (2) declares the
  8 workspace fields, decision (3) the screen 4.3 fields with no
  screen-scene declaration, correction note names the three
  invented fields; depends_on includes the redo.
- Unseen plants: padded/case/joined field spellings UNKNOWN-FIELD;
  padded 'scene ' UNKNOWN-FIELD; window_manager windows field
  UNKNOWN-FIELD; tuple kind UNKNOWN-KIND (fail closed).

## Archive

1 row appended, archive_report.py --check rc 0, lesson folded into
worker_research same hour — judge() active_addon -1 NONFINITE
though the api range is unbounded, unrecorded row with invented
field reads UNRECORDED before UNKNOWN-FIELD, areas 0 and nonsense
object_mode PASS plants (live families recorded 0, consumer
declares every workspace/screen by name, GEN check reads built
scene). Pre-existing SKILL GAP lines still print
(printed-dimension x25 etc.), owned elsewhere.

Ravi closes and refills.
