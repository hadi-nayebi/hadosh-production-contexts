# JSON-1: one value / one track change (gain, time, opacity, position, colour key)
Family: FIX (EXECUTE). Output doc: execution log `EXE-<J>`. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).

## Target
Edit + validator **≤ 0:35** (measured median 0:34, n=4, p25–p75 0:27–0:35). Standalone: + one warm PNG frame (8 s hold);
no review proxy, ever (Hadi 2026-12-13 14:04: no review clips; frames + live link).

## Scope
Run only your execution-list row(s) from the PLAN, exactly as written; record the plan's effectiveness metric if the row
asks you to. Anything you cannot do as written: stop that row and write why to PLAN (deviation), never improvise.

## Inputs
Instruction doc row: node id (or clip / signal id), track/key, old value, new value, why (one line, goes into the JSON `why`).
Timing values are beat-local (JSON_COMPARTMENTS.md): a pause/lead/tail/hold edit goes through
`tools/audio_layout.py ROOT --pause/--lead/--tail/--hold <beat> <s>`, then `tools/sequence_cache.py ROOT` +
`tools/music_fill.py ROOT --write`; never write a film second (`start`/`end`/`time`/`at_s`) — validator ERROR.

## Steps
1. `sz_job.py job start --family FIX --cat JSON-1 ...`; pristine copy of the muse/sz-next fragment into ~/workspace/section-zero/jobs/$J.
2. Find the owner fragment: `grep -l '"id": "<node>"' system/scenes/section-zero/*.json` (or root for set/grade/master).
3. Edit with a small script, never by hand-typing JSON: load the fragment, find the node, assert the OLD value equals the
   instruction's old value (stops if someone changed it), set the new value and its `why`, dump with `indent=1`.
4. Universal verification (COMMON §3): validator 0/0/0, warm PNG frames of the beat ±1 s, look at them.
5. `stage_writer.py enqueue $J --root <wt> --base-from <pristine> --msg "execute/ready: <beat> <node>.<track> old→new (<PLN id>)" <rel>`.
6. Execution log: old/new values, validator line, frame sheet link, commit link.

## Verification before done
Old value asserted, validator `0 errors, 0 warnings`, smoothness 0, frames looked at, untouched beats identical.

## Timing rows
Written by `sz_job.py job end` (category JSON-1). No renders (no review clips).

## Worked example (real)
v10, 19:07–19:09 ravi: music ×0.5 on 7 score clips. `audio-fix/apply.py IN OUT GAIN_DB` asserted
`c['gain']==0.194` before writing `0.097` and wrote the `why` with Hadi's words; validator 18 s, push 10 s.

## Lessons (edited in place, newest wins)
- Assert the old value first: it is what stops an edit on a head someone else just changed.

## Last step
`sz_job.py job end $J --status done --effective "..." --lesson "JSON-1: ..."` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch → stage_writer on sz-next
- 2026-12-12 SWEEP-0135-B: removed: worktree on per-stretch branch → pristine sz-next copy
- 2026-12-12 SWEEP-0135-B: removed: sz_job commit to branch → stage_writer enqueue
