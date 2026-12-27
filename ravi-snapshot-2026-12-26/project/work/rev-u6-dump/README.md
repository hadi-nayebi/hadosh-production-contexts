# REV-U6-DUMP — verdict: right way

Reviewed U6-DUMP (`work/u6-dump/README.md`): extract of the watched v5g
reference plus evaluated every-frame dump `unit6-build/dump/v5g.*`.
No MUST-FIX. Critical list (dump job type, unit-upgrade skill) covered below;
evidence in this folder: `check.log`, `probe.log`, `derive-rerun.log`,
`extra-keys.log`, `source-flags.log`.

## Independent reruns (from PROJ, heavy steps under cpulock)

- Acceptance rerun: `python3 unit2-build/check_dump.py unit6-build/dump v5g --frames 2346 --sha ba0ea40b57107945fb393d0e44c7dd88a253a76d6b8dc5490d1daff7dd7d0652 --inv unit6-build/dump/dump-v5g.json`
  → `CHECK_DUMP v5g PASS`.
- Derive rerun: `python3 unit6-build/derive_build_objects.py` → same
  `DERIVE OK keep=501 items=500 camera=1 collections=10 grid_pieces_excluded=10766 frames=[1, 2346]`;
  output byte-identical to the builder's (diff empty, SHA-256
  `6fc21f245c1f5ded788a019c3d1f9fdb81ffc0c66f0e2f201970209606d2645e` both).
  Keep list is script-derived from the reviewed inventory cross-checked
  against scene-keys, never hand-typed.
- Hostile probes (`probe.log`), each FAIL rc=1 by name: wrong SHA
  (`FAIL reference hash … expected 0000…`), wrong frames 2345
  (`FAIL n_frames 2346 != 2345` + per-file shape FAILs), missing inventory
  (`FAIL inventory dump unreadable … nope.json`). Unseen plants beyond the
  builder's set: uppercase SHA refused by name; wrong-shape inventory
  (eval header as `--inv`) `FAIL inventory dump has no objects`;
  `--frames 2346.0` fails closed rc=1 with a traceback (ARCHIVE below).

## Census and identity (`check_rev.py`, `check.log`: REVCHECK ALL PASS)

- Keep-list census from scene-keys identity, independent of the inventory's
  drawn claim: 11267 objects = 10766 Origin-grid pieces + 501 non-grid;
  keep set == non-grid set exactly (symdiff 0), items == keep − camera
  (500), no object in more than one collection, grid pieces only in
  `Origin grid`. So no drawn item dropped and no grid piece kept; the
  10766 exclusion is MF1/MF2 by design (one kit grid asset replaces them).
- Source SHA-256 `9a607a80c86ff9dd0c1cb03eacb0d2cb534e106aba83726fd71e528aef53a382`
  unchanged (recomputed; also before/after the flags session below).
  Extract SHA-256 `ba0ea40b…d0652` equals dump header sha256_before/after.
- Header: frames [1, 2346], n_frames 2346, keys 617, channels 374,
  not_evaluated [], unreadable {}, late_keys {}, look_mode auto,
  eval_mode depsgraph, camera key present. Inventory dump identity:
  501 objects == keep set, 10 collections, none hide_render.
- Drawn-vs-presence: every one of the 500 inventory items has a dump key;
  all 324017 drawn item-frames (inventory drawn spans) are present
  (pres=1) in the dump; camera present 2346/2346. Presence is all-1
  (1447482 cells): nothing is hide_render in this scene, so absence is
  carried by alpha/scale (col/mw), which spec fill must read — presence
  alone does not prove drawn. Full finite scan of mw/col/ch: PASS.
- Keys 617 = 501 objects + 116 `<name>#2` instance-duplicate keys, every
  base in keep, matrices identical to base on every frame
  (`extra-keys.log`); the compare consumer handles `#2` keys. ARCHIVE
  lesson recorded (below) since the builder README left this unexplained.

## Named limits — disposition: accepted, no source read owed beyond this

Judged by reading the source itself, read-only under blender.lock
(`read_source_flags.py`, `source-flags.log`; source SHA unchanged):

- Collection render-hide / view-layer exclude: all 11 source collections
  hide_render=false, hide_viewport=false; one view layer, every
  layer-collection exclude=false; no collection or scene animation
  (no F-curves/NLA/drivers), so flags cannot change over time. The
  extract's visible recreated collections in one view layer therefore
  match the source exactly; object-level presence is the whole truth.
  Spec fill may treat collection visibility as proven visible.
- Look defaults: source view_settings Standard / look None / exposure 0.0 /
  gamma 1.0, display sRGB — identical to the extract's factory defaults
  (dump-v5g scene record). Nothing is lost. Markers (10, no camera
  binding) are not in the extract but are recorded in scene-keys.json;
  use_compositing/use_sequencer are true in the source with no node tree
  or strips (scene-keys compositor/sequencer false), so no picture route
  is dropped.

## Triage

MUST-FIX: none. The dump is the evaluated every-frame reference spec fill
consumes; identity, frames, SHA pinning and acceptance all re-proven, and
both named limits resolve to "source equals extract" on direct read.

ARCHIVE (dispositions in review-archive.jsonl):
1. Builder README does not explain keys 617 vs objects 501 (116 `#2`
   duplicates). No consumer misreads it (compare handles `#2`; matrices
   identical). Lesson added to section_zero_unit_upgrade Dump section.
2. `check_dump --frames 2346.0` traceback instead of refusal by name.
   Fails closed rc=1; no consumer passes a non-integer (skill command
   form is integer). Dropped.
