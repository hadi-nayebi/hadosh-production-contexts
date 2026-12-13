# CUE-RETIME: move a cue / insert or remove time so picture follows a new voice take
Family: EXECUTE single (or a composite step). Output: a row in `EXE-<J>`. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).
Load: `plans/knowledge/PACING.md` — time inserts go at pauses; when re-timing, leave the between-line gap 0.6–1.2 s (target 0.8–1.0 s), 1.5–2 s at unit boundaries; never time-stretch a take.
Load: `plans/knowledge/SYNC.md` — when re-timing a cue, the peak stays −40..0 ms vs the waveform onset (target −20 ms); move the cue (`at` = onset − 0.17), never the voice clip; check the result with `plans/knowledge/obs/sync_census.py`.

## Target
**≤ 2:00** (measured n=2: 0:34 and 2:59, J0069 time-insert runs). One cue move without an insert: JSON-1 (0:34).

## Which kind
- **One cue** (a named cue time several keys hang off): JSON-1 on `cues.<name>`; all keys follow.
- **Time insert/remove** (a longer/shorter take): `plans/context/time_insert.py` (canonical copy, TIMEINSERT-SPACES-FIX
  2026-12-13; self-test `plans/context/tests/test_time_insert_spaces.py`) at the gap after the line: shifts later audio, music,
  signals, grade, beats, and 3D `spaces` camera/lens/point keys;
  holds clocked nodes with warp points; flags unsafe crossings. Never time-stretch a voice take.

## Steps
1. Measure the real take (speech start/end); new length − old window = insert (s).
2. Run time_insert at the chosen point (a pause, never mid-word or mid-move); read its crossing report.
3. Re-snap pulses in the changed lines (PULSE-ADD step 1–3) — the insert moves onsets.
4. Validator; warm PNG at 2 frames after the insert point vs before (same picture, shifted time); listen to the join.

## Done when
No crossing flagged, validator 0/0/0, music continues on its bar line (no new jump), pulses re-snapped.

## Worked example (real)
J0069 03:21:02–03:21:36 (0:34): 19 Ravi clips placed, inserts B027 +7.7 s at 170.9 s and B030 +2.79 s at 202.4 s
(total +10.49 s), score extended.

## Lessons (edited in place, newest wins)
- Run time inserts on the newest live head only; inserting on an old base shifts stale fragments (J0055 lesson).
- A custom retime script must shift every time domain the player reads, incl. top-level `spaces` (camera tracks, lens, keyed points);
  older time_insert copies skipped `spaces` and the B036 camera drop ran 5.6 s early (row 9221, L-495). Use plans/context/time_insert.py.

## Last step
`sz_job.py job end $J --status done --effective "..." --lesson "CUE-RETIME: ..."` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch (three-branch model) → stage_writer enqueue on sz-next
