Load first: plans/CONTEXT_HUB.md

# ASSET-FROM-PANEL — assets sourced from stamped unit-PDF panels (PIPELINE v2, Hadi 2026-12-13 07:09)

Row id: `ASSET-UNN-<NAME>` · family ASSET · tier T1 · branch muse/sz-next · one row per distinct object/look (not per panel).

## When a row may exist
- Only for a unit whose PDF visuals Hadi has STAMPED (Units 1–4 as of 2026-12-13). No stamp → no ASSET row.
- Only where the stamped panel shows something the film lacks (panel marked `NEW VISUAL (not yet in film)` or film below the panel), and no existing asset already matches it (search `system/scenes/assets/` first; reuse wins).

## Row front matter
`target_file:` the asset dir `section-zero/muse-polish/system/scenes/assets/unit-NN/<name>/` · `measurable:` asset files land through stage_writer + a different fresh worker judges the still vs the panel MATCH · body names: panel ids + PDF version, the APPLY row(s) it feeds, what to build.

## Steps
1. Read the panel(s) (`units/unit-NN/panels_vX/`, `desc_vX.json` → `moves`), the locked transcript lines they carry, and the film frames at that time.
2. Write the spec in the row: object, materials/look (house look rules: die-cut cream-edge stickers 1D; 2D lifts into 3D; refined glass/ceramic ~B036+; inside the computer = dark void, lit 3D tubes + cones, no 2D fans, no flat planes — Hadi 03:47), size relative to neighbours, camera angle of the panel.
3. Record any image prompt in `units/unit-NN/PROMPTS.md` before the call. Blender: `~/workspace/tools/blender-4.2.23-linux-x64/blender --disable-autoexec`, ALWAYS via `tools/render_slot.sh` (heavy lane, chunks ≤120 s).
4. Asset only. Placement, timing, speed, camera stay in JSON (the APPLY row). Transparent background for sprites/clips.
5. Land with `stage_writer.py enqueue <ID> --root <worktree> --base-from <pristine> ...`; no GitHub calls.
6. A different fresh worker renders one still with the asset in place (fast lane) and writes MATCH / OFF vs the panel into the row. OFF = `<id>-R` with the cause.
7. Flip the APPLY row's `waiting_for` off this asset; one jobcommit under the row id.
