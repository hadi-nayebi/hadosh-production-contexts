# ASSET-SWAP: point existing nodes at a better asset (same role, same place)
Family: EXECUTE single (or a composite step). Output: a row in `EXE-<J>`. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).

## Target
Edit **≤ 0:40** (measured median 0:37, n=2: 0:14 for 9 re-points, ~1:00 for views + runabout). Self-check: warm PNG
before/after at 2 frames (8 s hold).

## Inputs
Old asset id, new file (or new asset id), the nodes that use it (grep), size/anchor of old vs new (must match or the
plan gives the new box).

## Steps
1. ASSET-ADD the new file if it isn't registered (same fragment).
2. `grep -n '"<old-id>"'` in root + fragments: every reference listed in the EXE row.
3. Script: for each node, assert `image == <old-id>`, set `<new-id>`; keep box/origin unless the plan says otherwise.
   Shadows/masks that belong to the old art swap in the same edit.
4. If nothing references the old id now: ASSET-REMOVE step 3 (manifest clean-up).
5. Validator; warm PNG before/after at first appearance + one moving frame; check edge/halo and size match.

## Done when
No reference to the old id remains (unless the plan keeps one), validator 0/0/0, frames show the new art aligned.

## Worked example (real)
v16 e98bb61, 21:13–21:14 (0:14): `apply_sticker.py` re-pointed 9 print layers to the die-cut stickers, 9 shadows, hid
6 slips. Found by the next check: galleon print halo (42 s), fixed in the art, not the JSON.

## Lessons (edited in place, newest wins)
- Swap the shadow with the art in the same edit; a new silhouette with the old shadow reads as a ghost.

## Last step
`sz_job.py job end $J --status done --effective "..." --lesson "ASSET-SWAP: ..."` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch (three-branch model) → stage_writer enqueue on sz-next
