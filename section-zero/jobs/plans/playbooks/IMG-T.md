# IMG-T: typeset / 2D image asset (sign, plaque, label, card)
Family: FIX. Output: `EXE-<J>` + the asset file(s). Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).

## Expected duration
No verified rows yet (STATS.md has no IMG-T). Approximate past job: ~20 min incl. live check (LANGUAGE MODELS sign,
16:58–17:20, approx). Log yours precisely so the median exists.

## Scope
Run only your execution-list row(s) from the PLAN, exactly as written; record the plan's effectiveness metric if the row
asks you to. Anything you cannot do as written: stop that row and write why to PLAN (deviation), never improvise.

## Inputs
Text (exact, from the Doc/plan), style source (an existing asset to match: font, colour, material per the material
progression rule: 1D = flat sticker print, 2D/3D = object), size in scene px, where it sits (node id).

## Steps
1. Job start + worktree. Find the style reference asset and measure it (font size, colours, padding) with PIL.
2. Make the image with a script (PIL or SVG→PNG via the venv), at 2× the on-screen size, transparent background,
   premultiplied-safe edges; save as WebP lossless or PNG under `system/scenes/assets/opening/muse/<stretch>/<J>-<name>.png`.
3. Register it in YOUR fragment `assets` (`{"<id>": {"src": "assets/opening/muse/<stretch>/...", "w":..,"h":..,"sha256":..}}`)
   and point the node at it (JSON-1 style edit). Never overwrite a shared asset file in place.
4. Validator; warm PNG frame; zoom crop at 100 % and at phone size (412 px wide) for legibility; compare with the reference side by side.

## Verification before done
Text spelled exactly as the instruction; legible at 412×915; matches the material stage; contrast ≥ 4.5:1 against its
background over the whole time it is on screen (measure on frames).

## Worked example (real, approx)
LANGUAGE MODELS sign (B007): 2 images remade to match the old sign art, JSON boxes updated, live check (v2), ~20 min.

## Lessons (edited in place, newest wins)
- (none yet)

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "IMG-T: ..." --deliverable <Drive link>` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch (three-branch model) → stage_writer enqueue on sz-next
