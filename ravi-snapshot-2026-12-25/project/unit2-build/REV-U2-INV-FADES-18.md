# REV-U2-INV-FADES-18 — review of U2-INV-FADES-18

Reviewer: review worker 80599016 · 2026-12-25 05:29–05:37 EST · no Blender, no full CI; every command under cpu.lock nice 15.

## Verdict: **right way** (analysis and data file). One flagged defect outside the builder's method: its inventory row edits were overwritten by a concurrent writer (redo job registered).

## Independent checks

1. **Blend reader reads the real keys** (`blendread.py` on `scratch/fix1-raw.blend`, reference SHA unchanged `c4b010e9…`):
   - 1,886 F-curves read — the known FIX1/FINAL curve total.
   - Exactly one `nodes["Mix"].inputs[0].default_value` path in the whole file (no material Mix collision).
   - Key-count distribution of every `color` / `hide_render` / `hide_viewport` curve equals the independent Blender dump exactly: (color 2 keys ×518, 4 keys ×76; hide_render 518/76; hide_viewport 259/38).
   - Fac: 326 keys = dump nkeys; max 0.99772805 = dump vmax; first (50, 0) / last (2457, 0) = dump v_first/v_last; all frames integer.
   - Fac vs dissolve.py smoothstep rule on all 18 intervals: worst |Δ| 3.0e-8 (float32). Zero keys outside the 18 intervals.
2. **Layer-difference reasoning holds** (`dump-FIX1.json`, `dissolve.py` source):
   - dissolve.py: live excludes `Dissolve | linked surfaces` (copies), `Under the prints` excludes `Printed surfaces` (the 297 originals); everything else is in both layers.
   - All 297 copy/original pairs: identical parent, parent type, local loc/rot/scale, materials, mat_link, constraints, modifiers, holdout, cycles visibility, mesh data (0 mismatches). Originals carry only color + hide_render curves; copies only color + hide_render + hide_viewport — no transform animation on either, so motion is on the shared parents and the builder's use of the original's world scale for the copy is valid.
   - 114 actor materials: node types only AddShader, BsdfDiffuse, Emission, OutputMaterial; no node groups; no Object Info / Attribute — Cycles never reads object colour, so colour alpha cannot differ between layers. 8 materials are animated but shared by both layers.
   - `differing_objects_outside_members` = 0 on every interval.
3. **Shipped FINAL showed no dissolve in the leftover intervals** (one ffmpeg extract, `scratch/rev-fades18/sheet.png`, FINAL frames 418, 440, 1290, 1462):
   - f440 (interval 419–455; a dissolve would have Fac ≈ 0.66 there): cards are mid-shrink and fully opaque.
   - f1290 (1273–1305, Fac would be ≈ 0.55): cards shrinking, opaque.
   - f1462 (walnut, the real fade): roll parts drawn, consistent with the colour-alpha ramp; picture positive control only (data is the proof).
   - Matches the data route: the fast renderer that drew FINAL reads per-object color[3], which is flat 1.0 on every leftover-interval original.
4. **Classification**: 1 real fade (1453–1468, 29/29 originals with alpha ramp), 16 leftovers, 1 no-visible-change (1679–1696, 0 difference frames). 1727–1752 differs on 1 frame at Fac 0.0047 — negligible, correctly noted.

Method sources: Blender file format / SDNA (developer.blender.org blend_file docs); Blender Manual View Layers (exclude per layer) and Mix node (Fac blends Image 1→2); measured-curve rule from REV-U2-FADES (worker_review Lessons).

## Defect found (flag + redo job, not the builder's method)

`unit2-inventory/INVENTORY-DRAFT.md/.json` rows I26 and U2-58 **no longer contain the FADES-18 correction**. The builder's text is in `INVENTORY-DRAFT.pre-inv-u2.md.bak` (10:28 UTC), but INV-U2 wrote both files at 10:29:27 UTC from an older in-memory copy: a lost update. Live rows now only say "SUPERSEDED-BY U2-INV-FADES-18" without the result. `spec/fades18.json` and `compare-intended-fac.json` are intact and are the build's real inputs.

Registered **U2-INV-ROWS-REAPPLY** (build, 3 min, after REV-INV-U2 so the file is not changed under a running review): merge the FADES-18 text for I26/U2-58 from the .bak into the live rows, keeping INV-U2's other edits, under a file lock with re-read-before-write.

## Flags (no redo)
- Words are whisper timings (±5 frames), as stated.
- The 16 leftovers are "intended" only in the sense that FINAL (what Hadi watched) never showed them; Hadi has never seen the two-layer Cycles version.
