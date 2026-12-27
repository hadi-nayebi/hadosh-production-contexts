# U4-DUMP-EXTRAS — Unit 4 extras/geometry agreement (Dec 26, 2026)

Adapted the Unit 3 extras steps to Unit 4. The readers are generic and parameterised,
so no reader was copied or edited: `unit3-build/sdna_u3.py`, `unit3-build/dump_u3_extras.py`,
`unit3-build/dump_u3_geometry.py`, `unit3-build/compare_extras2.py`. New session script:
`unit4-build/run_u4_extras.sh` (plain steps outside the lock; the two Blender processes
sequential inside one `render-slot/blender.lock` hold, bounded `flock -w 600` wait).
Reference `unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend`, SHA-256
`e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901` before and after
(hash-gated in the script; read-only, never saves, no render). Session log:
`unit4-build/proof/u4-extras-session.log` (final run 09:06:46–09:08:36 UTC, 1m50s;
an earlier run at 09:04 left the SDNA scratch decompression in the dump dir, cleanup
added to the script and the session re-run so outputs come from the final script;
`scratch present False` in verify.log).

## Tray surface

Named from the accepted inventory `unit4-build/dump/dump-v3.json`: the only tray MESH is
`B008 | Tray • fluted stoneware` (560 verts / 522 faces, visible, parent `B008 | Tray • drop`
EMPTY) — the same surface name as Unit 3. Extracted surface: 560 verts, 1116 tris
(SDNA fan triangulation agrees exactly with the Blender polygon fan, per compare_extras2).

## Outputs (`unit4-build/dump/`)

- `sdna-v3.json` — SDNA extraction (objects 1376, meshes 1022, strips 0, tray surface).
- `extras-v3.json` — Blender extras: frames 1–1962, fps 30, 19 arrows
  (Arrowhead ×16, History/Size/Speed | Arrow), 5 tethers (B035 | Copper line,
  Leader thread | carrack/houseboat, Leader | carrack/houseboat),
  missing `Tether.A`/`Tether.B` (lines are keyed, as in Unit 3).
- `geom-v3.json` — Blender geometry dump (objects 1376, meshes 1022, strips 0).
- `deps-v3.json` — dependency census (libraries 0, files 7, scripts 6).
- `extras2-agree.json` — agreement verdict (below).

## Agreement: PASS

`compare_extras2.py sdna-v3.json geom-v3.json dump-v3.json extras2-agree.json` →
`EXTRAS2 AGREE`: objects 1376, meshes 1022, strips 0, dump_build_objects 1376.
Evaluated bbox differs from base on 8 meshes, each with a named cause (fill must use
the evaluated value for them): B002 turning leaf 1/2/3 (`shape_key:Curl 09=1.0`),
Dictionary Left/Right signatures + typeset leaves (`shape_key:Pressed together=1.0`),
Direction | head (`modifier:Roundover`, `modifier:Surface normals`).
Modifier type pairs one-to-one: 24=BEVEL, 54=WEIGHTED_NORMAL.
Scene: CYCLES, use_nodes, frames 1–1962, frame_current 1957, fps 30,
sequencer present, 0 strips, 0 sound datablocks.

Derived numbers: from PROJ `python3 work/u4-dump-extras/verify.py` (log `verify.log`,
re-run right before code-done).

## Known-bads (reader disagreement stops by name)

Extras2 self-test first: from PROJ `python3 unit3-build/test_dump_extras2.py` →
311 checks, 0 FAIL (`test-extras2.log`, also step 0 of the session).
Own plants on copies (live files untouched): from PROJ `python3 work/u4-dump-extras/probe.py`
→ PROBE ALL PASS (`probe.log`): honest AGREE rc0; SDNA rot plant, geometry surface-vert
plant, empty surfaces, missing geom mesh, and `--sdna-only --frames 4084` each FAIL rc1
by name and leave no agree file standing.

## Named limits

- `extras-v3.json` `note` field still says "v6 lines are keyed" — the generic reader's
  hard-coded note; the data is Unit 4 v3 (source path and frames 1–1962 in the same file).
  Not edited: changing the reader would stale Unit 3 pins/manifests that bind it.
- Geometry dump `dirty_before=True`: the loaded reference is dirty in memory (drivers);
  nothing is saved and the SHA is unchanged before/after.
- The 10 unreadable channels (NaN f1865–1962, `work/u4-dump-accept`) are not read here:
  extras records evaluated matrices of arrow/tether objects only; SDNA/geometry read
  stored data. Spec fill must still not read those channels from f1865 on.
- Story order: nothing on screen changes; the Z axis is first introduced in Unit 4.
  Unit 4 spec fill is unblocked on extras/geometry once this passes review.
