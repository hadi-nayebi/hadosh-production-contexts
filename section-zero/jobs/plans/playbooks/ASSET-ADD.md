# ASSET-ADD: register a new asset and place it (image / audio / video file already made)
Family: EXECUTE single (or a composite step). Output: a row in `EXE-<J>`. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).

## Target
Edit **≤ 0:30** (measured median 0:23, n=2: 0:08, 0:38). Self-check ≤ 0:15 (validator) + one warm PNG frame (8 s hold).

## Inputs (from the plan row or the previous composite step)
File path (made by IMG-T / IMG-C / BL-S / AUD-V), asset id `<stretch>-<name>`, owner fragment, node spec (box, time, layer
slot, tracks) or audio clip spec (at, gain, why).

## Steps
1. Copy the file to `system/scenes/assets/opening/muse/<stretch>/<J>-<name>.<ext>` (namespaced; never overwrite).
2. Script edit of YOUR fragment: `assets[<id>] = {"src": <path relative to root>, "why": "<one line>"}`; then the node
   (or `audio_runs` clip) referencing it. Assert the id is new (duplicate key anywhere = load error, by design).
3. Validator (catches missing files and dangling ids).
4. Picture: one warm PNG at the frame where it first appears. Audio: `ffprobe` duration = clip window.

## Done when
Validator 0/0/0; the frame shows it where the plan says; nothing else changed.

## Worked example (real)
v18 a7e1b7a, 21:38:37–21:38:45 (0:08): B033 shutter clip + `sfx-shutter` asset entry + story rule; re-applied on a new
head in 0:38 (22:01:19–22:01:57).

## Lessons (edited in place, newest wins)
- Re-apply by script, never by hand: the shutter had to be re-applied once after a parallel label fix moved the head.

## Last step
`sz_job.py job end $J --status done --effective "..." --lesson "ASSET-ADD: ..."` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch (three-branch model) → stage_writer enqueue on sz-next
