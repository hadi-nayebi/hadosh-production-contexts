# ASSET-REMOVE: remove / hide an asset and clean the manifest
Family: FIX. Output: `EXE-<J>`. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).

## Target
Edit **≤ 0:30** (measured median 0:13, n=3: <0:01 dim keys removed, 0:13 nine glints removed, 0:34 B012 slip hidden).
Self-check: validator + one warm PNG frame (8 s hold); a proxy only when it is the last step of a composite.

## Scope
Run only your execution-list row(s) from the PLAN, exactly as written; record the plan's effectiveness metric if the row
asks you to. Anything you cannot do as written: stop that row and write why to PLAN (deviation), never improvise.

## Steps
1. Job start + worktree. Find every reference: `grep -n '"<asset-id>"' system/scenes/*.json system/scenes/section-zero/*.json`.
2. Remove the node (or set its opacity track to 0 with a `why` if the plan says hide) in the OWNING fragment.
3. If no node references the asset any more: delete its entry from `assets` (the owning file). Delete the binary only if
   no other entry anywhere uses the same src (`grep` the src) and it is in your stretch folder; shared/intake files stay.
   `sz_job.py commit` records deletions automatically.
4. Validator (catches dangling references), proxy of the beats where it appeared.

## Verification before done
No dangling ids, validator 0/0/0, frames show the asset gone and nothing else changed (identity outside the range).

## Worked example (real)
v14: decorative glints removed when the pulse rule landed (only spoken mentions pulse); the same validator run caught
no dangling signals.

## Lessons (edited in place, newest wins)
- Run the validator after every removal: it is what catches dangling signals and asset ids.

## Last step
`sz_job.py job end $J --status done --effective "..." --lesson "ASSET-REMOVE: ..."` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch (three-branch model) → stage_writer enqueue on sz-next
