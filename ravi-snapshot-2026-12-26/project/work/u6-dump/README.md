# Unit 6 evaluated dump (U6-DUMP)

Reference: the scene Hadi watched as Unit 6 v5b, last scene of that chain
`unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend`, SHA-256
`9a607a80c86ff9dd0c1cb03eacb0d2cb534e106aba83726fd71e528aef53a382`, unchanged
before and after the session (`session.log`, `counts.log`). Inputs and the
must-fix findings are in `work/u6-gen-inputs/README.md`.

## What was made

The source holds 11267 objects: 10766 Origin grid pieces, the camera, and
500 drawn scene items (`counts.log`). The grid pieces are replaced in GEN by
one kit grid asset (MF1/MF2), so only the build items are extracted, the
Unit 5 pattern. The keep list is derived by script, never hand-typed, from
the reviewed inventory cross-checked against the scene key dump, and stored
beside the extract: from PROJ `python3 unit6-build/derive_build_objects.py`
prints `derive.log` and writes `unit6-build/ref/build-objects.json`
(keep 501 = items 500 + camera, collections 10, frames [1, 2346]).

One Blender session under `render-slot/blender.lock`
(`unit6-build/run_u6_dump.sh`, log `session.log`): extract by append into
`unit6-build/ref/u6-v5g-build-ref.blend` (SHA-256
`ba0ea40b57107945fb393d0e44c7dd88a253a76d6b8dc5490d1daff7dd7d0652`, extra
dependency objects 0), build-method dump to `unit6-build/dump/dump-v5g.json`,
then the evaluated every-frame dump `unit6-build/dump/v5g.*` with
`--look auto`: keys 617, channels 374, n_frames 2346, not_evaluated 0
(`counts.log`).

Acceptance, plain Python: from PROJ `python3 unit2-build/check_dump.py unit6-build/dump v5g --frames 2346 --sha ba0ea40b57107945fb393d0e44c7dd88a253a76d6b8dc5490d1daff7dd7d0652 --inv unit6-build/dump/dump-v5g.json`
prints `accept.log`: CHECK_DUMP v5g PASS. Hostile probes (`probe.log`):
wrong SHA, wrong frame count and a missing inventory file each FAIL by name.
Counts: from PROJ `python3 work/u6-dump/counts.py` prints `counts.log`.

## Named limits

- Collection render-hide: collections are recreated by name with their
  members, visible, in one view layer. The source collection hide_render
  and view-layer exclude flags were not recorded in the scene key dump and
  are not carried, so presence in this dump is object-level. No consumer
  yet reads collection hiding from this dump; the spec fill must not treat
  collection visibility as proven. Disposition: REV-U6-DUMP judges whether
  a source read of the flags is owed before spec fill.
- Look defaults: view transform is set from the source record; exposure,
  gamma, look and other render settings are factory defaults, and timeline
  markers are not carried. The `--look auto` channels are the animated
  node-tree values of the extracted objects themselves. Disposition:
  REV-U6-DUMP, same judgment as above.
- Grid: the 10766 grid pieces are absent by design (MF1/MF2 replace them);
  this dump says nothing about grid presence or shape.
- The earlier whole-file attempt and its measured failure are kept in
  `whole-file-attempt-session.log` and `work/u6-gen-inputs/README.md`.
  Pixel equality between the watched movie and this scene is not proven
  there and is not claimed here.
