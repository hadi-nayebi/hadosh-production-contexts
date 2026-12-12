---
id: JOB-pulses-b001-035
row: ?
beat: B001-B035
family: ?
stage: observe
status: done
owner: noema
updated: "2026-12-11 15:24 EST"
attempts: 1
report: 
review:
  reviewer: ravi
  ok: ?
  wrong: ?
  effective: no
  sourced_items: ?
  minutes: ?
start: "?"
end: "?"
branch: ?
---

# JOB pulses B001–B035 vs narration onsets (new Ravi takes B011–B031)

Context: JOB-CONTEXT-ChatGPT-established.md. Standards: one pulse per spoken mention, one at a time ≥0.5s apart, peak −40..0ms before stressed syllable (target −20ms), +10% scale, no colour change. Integrated copy only (`ravi-fix/integrated/section-zero/*.json`); no GitHub/HQ. 2026-12-11, ≤5min worker.

## OBSERVE / method
16 pulse signals + 4 ring nodes (b026-030). Old `at`/cues were timed to Hadi/placed clips; new Ravi takes B011–B031 have different word timing, so every B011–B031 pulse was stale. No ASR/vosk/whisper on machine. Onsets re-measured on the actual new Ravi wavs: 5ms RMS envelope, syllable-nucleus identification by word order + sentence gaps, onset = waveform valley/rise before stressed nucleus (±~30ms; separate listen-verify still owed). B007/B032/B034 onsets from json-review-b001-035.md measured deltas (pre-existing Ravi takes, unchanged). Peak = at+attack (signals) / opacity=1.0 time (rings).

## EXECUTE — fixes applied in integrated/ only
Amount/attack/release normalised: B007 0.14, B010 0.16, B032/B034 0.15, all attack .08/release .35 → amount 0.10, attack 0.15, release 0.20 (cues shifted −70ms where peak was kept). B025 amount 0.10 × node gain 0.198 = +10% relative to rest scale (already correct). Retimes below set peak = onset−20ms. B032 kayak amount→0.0 (spacing). B030 kayak/canoe rings opacity→0 (disabled, see FAIL list). B028/B029 ring tracks+node time shifted whole.

## VERIFY table (peak − onset, ms; rule −40..0)
| pulse | mention | onset | old Δ | new peak | new Δ | amount |
|---|---|---:|---:|---:|---:|---:|
| pulse-numbers-b007 | numbers | 25.985 | +210 | 25.965 | −20 | .10 |
| pulse-four-b010 | four | not re-measured* | ? | 47.275 (peak kept) | ? | .10 |
| pulse-2/4/8-b012 | numbers (×3 nodes) | 55.438 | +50 | 55.418 | −20 | .10 |
| pulse-4-b012-13 | B013 four | 60.658 | −65 | 60.638 | −20 | .10 |
| pulse-8-b012-15 | B013 Eight | 61.363 | +460 | 61.343 | −20 | .10 |
| pulse-8-b012-15 | B015 eight | 78.932 | −760 | 78.912 | −20 | .10 |
| pulse-canoe-b014 | caNOES | 72.295 | +1365 | 72.275 | −20 | .10 |
| pulse-guide-b017 | SIZE | 95.437 | +405 | 95.417 | −20 | .10 |
| pulse-galleon-b020 | GALleon | 119.015 | +265 | 118.995 | −20 | .10 |
| pulse-numbers-b021 | numbers | 127.795 | −5 PASS, untouched | 127.790 | −5 | .10 |
| pulse-galleon-b024 | GALleon | 150.475 | +102 | 150.455 | −20 | .10 |
| pulse-yacht-b025 | yacht | 159.460 | −1100 | 159.440 | −20 | .10 rel |
| ring pulse-origin B028 | Which way | 176.325 | −1000 | 176.305 | −20 | ring |
| ring pulse-yacht B029 | yacht | 181.253 | −1293 | 181.232 | −21 | ring |
| rings kayak/canoe B030 | — none — | — | peak 187.691, before B030 clip 188.515 | DISABLED | — | 0 |
| pulse-canoe-b032 | canoe | 199.230 | +145 | 199.210 | −20 | .10 |
| pulse-kayak-b032 | kayak | — | spacing 0.36s <0.5 | DISABLED amount 0 | — | 0 |
| pulse-canoe-b032b | canoe | not re-measured* | ? | 204.850 (peak kept) | ? | .10 |
| pulse-houseboat-b034 | houseboat | 220.408 | +245 | 220.388 | −20 | .10 |
| pulse-speedboat-b034 | speedboat | 221.243 | +220 | 221.223 | −20 | .10 |

Spacing after fix: all active peaks ≥0.5s apart EXCEPT B012 triple (below). JSON parses; validate_ravi_zero.py on integrated root: 41/41 PASS (unchanged).

## FAIL / unfixable in this chunk (no conditional pass)
1. B012: three numerals (2/4/8) pulse simultaneously on "numbers" — violates one-at-a-time; which numeral (or group-as-one-event ruling) is a design decision, not exact-evidence fixable. Left timed correctly, flagged.
2. *B010 four + B032b canoe onsets not re-measured: pre-existing Ravi wavs not in integrated/ (only B011–B031), no ASR. Amount/attack fixed, peak preserved; onset Δ unverified.
3. Missing pulses (mention, no pulse node/signal): B009 canoe/yacht/galleon, B022 galleon (also 6s dead hold), B026 boats/size/history, B027 arrow/boat, B028 canoe/kayak/arrows, B031 vessel words, B035 speedboat. Creating nodes = new execute jobs per beat, not done here.
4. Onset method is waveform valley/rise ±~30ms, not forced alignment; separate verify must listen/watch in player before film PASS. Package/ copy NOT updated (task: integrated/ only) — integrator must re-package.
5. B030 rings disabled rather than retimed: no kayak/canoe mention in B030 narration and simultaneous pair; if grouping visual is wanted, needs a designed single ring on a named mention.

## CONDENSE
Lesson: replacing voice takes invalidates every pulse timed to the old take — pulse retime is part of any voice-swap job, measured on the new wav, never carried over. Worst stale pulses were >1s off (B014 +1365ms, B025 −1100ms, B029 −1293ms).
