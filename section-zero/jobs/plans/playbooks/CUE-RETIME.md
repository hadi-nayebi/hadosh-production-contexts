# CUE-RETIME: move a cue / insert or remove time so picture follows a new voice take
Family: EXECUTE single (or a composite step). Output: a row in `EXE-<J>`. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).
Load: `plans/knowledge/PACING.md` — time inserts go at pauses; when re-timing, leave the between-line gap 0.6–1.2 s (target 0.8–1.0 s), 1.5–2 s at unit boundaries; never time-stretch a take.
Load: `plans/knowledge/SYNC.md` — when re-timing a cue, the peak stays −40..0 ms vs the waveform onset (target −20 ms); move the cue (`at` = onset − 0.17), never the voice clip; check the result with `plans/knowledge/obs/sync_census.py`.

## Target
**≤ 2:00** (measured n=2: 0:34 and 2:59, J0069 time-insert runs). One cue move without an insert: JSON-1 (0:34).

## Which kind
- **One cue** (a named cue time several keys hang off): JSON-1 on `cues.<name>`; all keys follow.
- **Time insert/remove** (a longer/shorter take): BEAT COMPARTMENTS (2026-12-13) — there is nothing to shift.
  A longer take grows its own beat (duration derives from the file); a bigger gap is a pause VALUE:
  `tools/audio_layout.py ROOT --pause <beat> <s>` (or --lead/--tail/--hold), then `tools/sequence_cache.py ROOT`
  + `tools/music_fill.py ROOT --write`. Voice, picture and music anchors move together by construction.
  `plans/context/time_insert.py` is RETIRED for compartment films (it refuses roots with `"sequence"`);
  it remains only for pre-compartment scenes. Never time-stretch a voice take.

## Steps
1. Measure the real take (`tools/audio_meta.py ROOT --write` stores dur_s/speech_s/sha256 on the asset).
2. Swap the asset id (clone swap) or set the pause/lead/tail value with `tools/audio_layout.py`; refresh the
   duration cache + music edits (above). Word-anchored pulses follow the take automatically.
3. Legacy picture-beat pulses (signals) in changed lines: re-snap (PULSE-ADD step 1–3).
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
