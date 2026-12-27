# U4-MASK-TRACKING-AUDIT (Dec 26, 2026)

Read-only census of mask, movie-clip and tracking datablock state
recorded in the Unit 4 dump, against the locked Unit 3 source
through the same judge. No Blender, spec, pins or delivery touched.

Method: evidence-first, re-derived from the dump (worker_research);
vocabulary diffed against the Blender Python API MovieClip and
MaskLayer pages fetched Dec 26, 2026 — MovieClip source enum
SEQUENCE/MOVIE, filepath never None, fps float, frame fields int;
MaskLayer blend enum MERGE_ADD/MERGE_SUBTRACT/ADD/SUBTRACT/
LIGHTEN/DARKEN/MUL/REPLACE/DIFFERENCE, alpha float, name never
None. Declare-by-name with built-scene read-back is the carry, the
same professional shape as the other datablock audits.

## Known-bad first

KNOWN-BAD PASS plants 45 bad 0 through classify()+judge():
duplicate, blank, whitespace and padded owner NONFINITE;
lowercase, plural, list and missing owner kind UNKNOWN-OWNER;
unnamed mask or movieclip UNRECORDED; lowercase, invented and
list layer blend UNKNOWN-BLEND; NaN, inf, bool and string alpha
NONFINITE; negative and fractional spline count NONFINITE;
mask frame_end before frame_start FAIL-RANGE; lowercase,
invented and list clip source UNKNOWN-SOURCE; None and list
filepath NONFINITE; NaN, inf and bool fps NONFINITE, negative
fps FAIL-RANGE; negative frame_duration FAIL-RANGE; fractional
duration, string frame_start, negative and string track count
and int use_proxy NONFINITE.

## Census

- u4 source 1376 judged 1376 named_unjudged 0 difference 0;
  verdicts PASS-NONE 1376; owner kinds CAMERA 1, CURVE 49,
  EMPTY 201, FONT 102, LIGHT 1, MESH 1022, count_outside 0.
- masks_recorded 0, movieclips_recorded 0, tracks_recorded 0.
  No masks or movieclips family is recorded: top_level_keys 16,
  counts_keys 13, masks_key 0, movieclips_key 0.
- field_synonyms claimed_marker_key 1 count_outside 0 across
  dump, geom, sdna and extras; the one marker hit is the
  scene.markers key (timeline beat markers, not tracking
  markers). Extractor reads bpy.data.masks 0,
  bpy.data.movieclips 0, mask 0, movieclip 0, tracking 0,
  active_clip 0 — the whole family is a blind spot: an orphan
  mask or movieclip datablock, and every layer, spline, track
  and marker inside one, would be invisible.
- Second channels agree zero: modifiers BEVEL 253 and
  WEIGHTED_NORMAL 253, mask_modifiers 0; constraints none,
  tracking_constraints 0; compositor nodes
  CompositorNodeComposite, CompositorNodeMixRGB,
  CompositorNodeRLayers, clip_nodes 0; sequencer_strips 0;
  active_clip_recorded 0.
- mask_tracking_csv_rows 1376; rerun diff-empty, CSV
  byte-identical.
- Locked Unit 3 reference, same judge: source 1631 judged 1631
  named_unjudged 0 difference 0, PASS-NONE 1631,
  masks_recorded 0, movieclips_recorded 0, same modifier pair,
  tracking_constraints 0, clip_nodes 0, sequencer_strips 0.

## Decisions written into U4-GEN-INPUTS

1. GEN masks declared by name with frame range, every layer by
   name with blend, alpha and spline count, or zero by
   declaration; GEN check reads bpy.data.masks from the built
   scene re-proving zero bad verdicts.
2. GEN movieclips declared by name with source, filepath, fps,
   frame_duration, frame_offset, frame_start, track count and
   use_proxy, or zero by declaration; declared filepath must
   exist; GEN check reads bpy.data.movieclips from the built
   scene re-proving zero bad verdicts; tracking tracks and
   markers declared by clip and name or zero.
3. A mask modifier, tracking constraint, clip or mask
   compositor node, MASK or MOVIECLIP sequencer strip, or
   scene active_clip without a declared mask or movieclip (or
   vice versa) refused by name.

## Named limits

Mask layers, splines and points, layer falloff, hide and parent,
clip size, display_aspect, colorspace, proxy and grease pencil,
tracking objects, tracks, markers, camera solve and
stabilization state are absent from every dump and judged on
plants only; an orphan mask or movieclip in the source blend is
unmeasured by design (no Blender). Presence is therefore not
measured zero the way object-type families are; it is unrecorded,
with every consumer channel measured zero.
