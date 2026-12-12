# ASSET-FLIP: mirror an asset, or flip it (card turn) on screen
Family: EXECUTE single (or a composite step). Output: a row in `EXE-<J>`. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).

## Target
Static mirror **≤ 0:30**; animated flip **≤ 2:00** (no measured rows yet, n=0: log it; first runs set the median).

## Which kind
- **Static mirror** (prop faces the wrong way): `tracks.stretchX = -1` on the node (origin at its centre). If the art has a
  baked shadow/lighting direction, mirror the FILE instead (PIL `ImageOps.mirror` → ASSET-SWAP) so light stays consistent.
- **Animated flip** (card turn, sticker → 3-D "lift and flip"): `turn` keys 0 → 90° on the outgoing face, swap at edge-on
  (the incoming face's `time` starts at that frame, `turn` 90° → 0), eased (`smooth`), swap during camera motion when the
  plan says so (cut on movement). Never both faces > 10 % visible width at once.

## Steps
1. Find the node in YOUR fragment; assert current `stretchX`/`turn` = plan's old value.
2. Script the keys; `why` names the reason (e.g. "faces the tray centre", "sticker becomes 3-D object, D4").
3. Validator; warm PNG at 3 frames: before, edge-on, after (animated) or one frame (static).

## Done when
Faces the right way; at the swap frame both widths ≤ 10 %; no pop (luma step ≤ 1.0 per frame at the swap).

## Worked example (planned, first real run will replace this)
PLN-P041 D4: three stickers turn edge-on at 128.633 s, 3-D boats turn in, staggered 0/2/4 frames (P060 step S6).

## Lessons (edited in place, newest wins)
- (none yet)

## Last step
`sz_job.py job end $J --status done --effective "..." --lesson "ASSET-FLIP: ..."` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch (three-branch model) → stage_writer enqueue on sz-next
