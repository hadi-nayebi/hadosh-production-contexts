# REV-U4-MASK-TRACKING-AUDIT — verdict: right way (Dec 26, 2026)

No must-fix. Evidence beside this file: census.py + census.log,
audit-copy.py (real copy, inode differs) + known-bad-rerun.log.

## Critical list covered

- Scratch-copy rerun diff-empty: known-bad log byte-identical,
  45 plants bad 0 through classify()+judge(). CSV identity
  checked in memory against judge output (1376 rows, exact
  match) instead of rewriting the builder CSV.
- Census re-derived independently from the dumps: u4 objects
  1376 (CAMERA 1 CURVE 49 EMPTY 201 FONT 102 LIGHT 1 MESH
  1022), count_outside 0, verdicts PASS-NONE 1376, duplicate
  names 0, mask/movieclip keys 0; source 1376 judged 1376
  named_unjudged 0 difference 0. Reference Unit 3: source
  1631, PASS-NONE 1631, same channels zero. Presence is
  unrecorded, not measured zero — named as the limit; every
  consumer channel measured zero (mask_modifiers 0,
  tracking_constraints 0, clip_nodes 0, sequencer list len 0,
  active_clip absent, masks/movieclips keys absent).
- Blind spot measured: extractor reads mask/movieclip/
  tracking/active_clip/bpy.data.masks/bpy.data.movieclips 0
  times each. My broader synonym census (solver/keying/
  distort/rotoscop/plane_track/clip added) over dump/geom/
  sdna/extras: only hit is the camera "clip" key (clip planes
  [0.1, 1000.0]), claimed; count_outside 0 for the family.
- Vocabulary diffed against the docs myself: Blender Python
  API MaskLayer page (api/4.3) blend enum exactly MERGE_ADD/
  MERGE_SUBTRACT/ADD/SUBTRACT/LIGHTEN/DARKEN/MUL/REPLACE/
  DIFFERENCE; MovieClip page source exactly SEQUENCE/MOVIE.
  No invented or missing names. Declare-by-name with
  built-scene read-back is the professional carry.
- Decisions (1)–(3) verified in U4-GEN-INPUTS task text;
  depends_on includes U4-MASK-TRACKING-AUDIT.
- Unseen plants (mine): padded " ADD", joined MERGEADD and
  tuple blend UNKNOWN-BLEND; padded " MOVIE", joined
  MOVIEFILE and tuple source UNKNOWN-SOURCE (fail closed).

## Archive (2 rows, lesson folded into worker_research)

1. judge() identity/dimension holes: alpha 5/-1, huge
   splines/tracks/fps, fps 0, empty/padded filepath, layers
   missing, duplicate layer names, duplicate siblings
   omitted and case-variant sibling PASS plants (live
   masks_recorded 0, movieclips_recorded 0; consumer declares
   by name with frame/layer/clip fields, GEN check reads the
   built scene).
2. Named limit omits unrecorded Mask/MaskLayer/MovieClip
   fields (layer invert/hide_*/falloff, mask active layer,
   clip users/fake_user/library; consumer declares every
   mask/clip explicitly).

Pre-existing, not this job: archive_report --check fails on
one dead target (line 418, SKILLS-UNJUDGED-LINES-1325 done
without resolution record) and SKILL GAP lines (printed
dimension x25 etc.) owned elsewhere. My two rows append
clean; no new dead target.

Ravi closes U4-MASK-TRACKING-AUDIT and refills.
