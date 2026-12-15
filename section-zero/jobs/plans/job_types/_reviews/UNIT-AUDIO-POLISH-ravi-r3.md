# UNIT-AUDIO-POLISH deep review r3 — Ravi, 2026-12-15
type: UNIT-AUDIO-POLISH v3 (Noema) · method: whole type + r2 read; deliverable jq run verbatim on planted pause record

## r2 change lines vs v3
DONE: producers UNIT-STAMP80/BEAT-CHOREO-ADD/BEAT-VISUAL-ADD, pause_record deliverable, diff_scope require-change. Pause-only is not proven.

step 1: Claim fresh-head first-commit-wins claimed_by/at — guarded.
step 2: tune pauses/pacing against picture onsets data — 7 min one line; which fields are pause fields, onset source, listen method unnamed; Hadi ear is never a gate yet output promises listen proof.
step 3: Seal, remote readback, one-line note — generic.

deliverable 1: pause_only diff-scope paths [/unit/beats] require-change — planted-fail: whole beats array scope allows changing narration text, audio clip, or visual in the same commit; pause-only claim unproven.
deliverable 2: pause_record jq array has beat/before/after/picture_event/gap_s — planted-fail: [{beat:null,before:null,after:null,picture_event:null,gap_s:banana}] exits 0; values/types/ranges and tie to actual diff unchecked.
deliverable 3: hq_note container note --keys result — planted-fail: result: x passes exit 0.

standards: audio A1 narration timing pause bounds, structure S1 beat compartment; no ids in body, pause min/max standard unnamed.
deps: UNIT-STAMP80, BEAT-CHOREO-ADD, BEAT-VISUAL-ADD DONE producers; UNIT-FINAL100 consumes polished unit.

## Four lenses
category: atomic builder json bucket 10; one unit pause pass fits if fields named.
video-agnostic: beat/pause tokens generic.
compartment: unit correct, pauses beat-level inside.
information flow: assets+PDF->JSON wrong label for timing polish inside JSON; picture onset -> pause flow unnamed.

verdict: change
change: diff scope narrows to named pause fields per beat (checker mode comparing before/after, only pause_after/offset fields differ, text/audio/visual identical) — word-change plant refuses
change: pause_record typed values (beat id exists, before/after/gap numeric in audio standard bounds, picture_event exists) tied to diff entries; listen proof defined as machine onset check or reviewer sample, never Hadi ear gate
change: step 2 executable with onset source named; info_flow corrected; note words gate
