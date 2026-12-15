# UNIT-AUDIO-POLISH deep review r2 — Ravi, 2026-12-15 (v2)
type: UNIT-AUDIO-POLISH v2 (Noema), fresh git muse/sz-jobs 12:24 EST · method: whole file read; checks run in /tmp/r2j/t on the real unit file work/52927/unit-06.json (compartments/3, `unit` at root, beats B057…B065 incl. B059.1; per-beat timing at `audio.lead_s` / `audio.tail_s`; no key named `pause*` anywhere in the file) and planted edits.

## r1 findings
- r1 "check_all proves consistency, not that only pauses changed; a moved anchor passes": HALF. Deliverable 1 is now `json_checks.py diff-scope <before_file> <unit_file> pauses`; a moved word onset is now refused (exit 1) — but the pointer matches nothing in the real schema, so every real pause edit is refused too, and only a no-op passes (below).
- r1 "no change list / listen proof": HALF. Deliverable 2 greps `listened:` in the note; `listened: no` passes.
- r1 "pause range read by no check": NOT FIXED; no standards id carries a pause range.
- r1 "ready_when names no producing instance": FIXED (UNIT-STAMP80 DONE at sha).
- r1 "empty note passes": FIXED to non-whitespace grep; note still outside target_files.

## Planted runs (commands + exit codes)
- real pause edit, beat B059 `audio.tail_s` 0.078 → 0.4 → `diff-scope real.json pol_tail.json pauses` exit 1 ("changes outside pauses: /unit/beats/2/audio/tail_s"). The correct polish fails.
- word onset moved (`words/items/0/onset_beat_local_s` 9.9) → exit 1 (correct refusal).
- no change at all → exit 0: a run that did nothing passes the deliverable.
- invented `/unit/pauses {B059: 30.0}` with pointer `/unit/pauses` → exit 0: a 30-second pause passes; no range check.
- before_file is a worker fill: copying after as before passes exit 0 (shown for UNIT-APPLY with the same command, identical code path).
- note `listened: no` → `grep -q 'listened:'` exit 0.

step 1: claim fresh-head first-commit-wins with claimed_by/at committed before work; rule named, no command proves the claim landed first or refuses a second polisher on the same unit.
step 2: "tune pauses/pacing against picture onsets data" in seven minutes names no source for picture onsets (BEAT-CHOREO-ADD events, BEAT-VISUAL-ADD anchors) and no field to edit; under S2 audio is the only stored time, so changing a pause re-times every anchored visual by calculation — the step must say that is the intended effect and re-run the anchor checks.
step 3: seal final commit, remote readback and one-line inbox note; readback has no command comparing the remote blob to the local seal.

deliverable 1: json_checks diff-scope before/after pointer `pauses` — planted-fail: real tail_s polish exits 1 (pointer matches no real key); no-op passes exit 0; a 30-second invented pause passes exit 0 with the matching pointer; before_file copied from after passes exit 0.
deliverable 2: `listened:` grep in the note — planted-fail: `listened: no` passes exit 0; a listen claim is a self-report, not proof (no picture-onset table, no before/after gap list).
deliverable 3: note non-whitespace grep — planted-fail: one-character note `x` passes exit 0; note not in target_files so commit_check refuses the submit as an unlisted file.

standards: audio A2 (pauses are JSON values; one take per beat) and A4 (ear checks are final-run work, never a gate — a listen line cannot be this job's gate) apply; structure S2 (audio is the only stored time; visuals re-time by calculation) and S1; no standards id holds the allowed pause range (propose audio `pause_min_s`/`pause_max_s`).
deps: UNIT-STAMP80 produces the stage-80 unit (named); the picture onsets come from BEAT-CHOREO-ADD / BEAT-VISUAL-ADD DONE at sha and the word times from AUD-WORD-ONSETS / BEAT-AUDIO-LINK — none is named, so polishing against absent visuals does not block.
lenses: category — readiness polish, correct group; video-agnostic — clean; compartment — unit, correct (edits are per beat inside one unit file); information flow — `assets+PDF->JSON` is loose: it reads the live render's picture events and writes audio timing, closest allowed is `assets->JSON`.

verdict: change
change: name the pause fields in the compartments/3 schema (`/unit/beats/*/audio/lead_s|tail_s`, or a `pause_after_s` key added by SCHEMA-CHANGE) and make diff-scope accept a glob or list of pointers; refuse an unchanged file.
change: add a pause-range check reading new audio standards `pause_min_s`/`pause_max_s`; before is `git show <source_sha>:<unit_file>` inside the check, never a worker fill.
change: replace the `listened:` grep with a machine record `<unit_dir>/pause_polish_<sha>.json` {beat, before, after, picture_event, gap_s} checked by a script that recomputes each gap from the unit file; any ear verdict goes to AUD-EAR-VERDICT at the final run (A4), not here.
change: ready_when also names BEAT-CHOREO-ADD / BEAT-VISUAL-ADD DONE at sha for the unit; after the edit, re-run the anchor check (check_all on the unit) as a deliverable.
change: note path in target_files with `test -s`; claim/readback commands.
