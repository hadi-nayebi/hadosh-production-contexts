# P054a EXECUTE: the quoted "twice" token (B013–B015), as an apply script for J0069

- Start 03:26:57 EST, end 04:23 EST (2026-12-11). Worker: P054a EXECUTE subagent. No git/GitHub/HQ/JOBS touched.
- Script: `apply_p054a.py <scenes_dir>` (idempotent: two runs give the same sha 6a2e0b9b…). Inputs: `onsets_p054a.json` (waveform onsets plus sha guards for the takes), `../assets_twice/` (token + shadow, made by the helper; copied into `<scenes>/assets/opening/muse/b011-015/J0069-twice-token(-shadow).webp`). Report output: `p054a_timing.json`.
- Clock: scene → teaching-local goes through the real chain of root ancestor clocks (`film`, then `teaching`), using the player's mapClock. Local times are stored as fragment cues `twice-m1, -m2, -m2-end, -m3, -m5a, -m5b, -m5c`, and every key is `[cue, offset]`. Signals run in scene time, so the pulse `at` is stored in scene seconds.

## Onsets (placed Ravi takes, measured on the waveform)
| cue | word | file s | scene s | key peak (scene) | error |
|---|---|---|---|---|---|
| twice-m1 | Eight is TWICE (/t/) | 1.514 | 61.7325 | settle 62.276* | +544 ms* (guard) |
| twice-m2 | meant TWICE (/t/) | 4.486 | 64.7045 | lean peak 64.6845 | −20 |
| twice-m2-end | end of "yacht?" | 5.645 | 65.8635 | return 65.86–66.25 | — |
| twice-m3 | canoe is TWICE (/t/) | 3.410 | 70.5087 | pulse peak 70.4887 | −20 |
| twice-m5a | That TWICE (/t/) | 3.809 | 78.8461 | lift peak 78.8261 | −20 |
| twice-m5b | NUMbers (/n/) | 4.621 | 79.6581 | landing + glint 79.6381 | −20 |
| twice-m5c | WORDS (/w/) | 5.482 | 80.5191 | name lift + fade start 80.4991 | −20 |

ASR was wrong for B015 "twice": it put the word on "That" (3.68). The real /t/ burst is at 3.809.

*M1 guard: the rule's drop-in (brass-rule-height) lands at local 58.4533 (scene ≈61.99), after the /t/. The B013 rule, leaf and galleon cues are still keyed to the OLD take. Without the guard, the token rode the falling rule down from above and crossed the number line (seen in frames 1846–1852, first pass). The script now delays M1 until the rule is at rest (0.564 s here). After the B013 rule cues are re-snapped to the Ravi take, the delay becomes 0 when the script is re-run.

## Deviations from the plan, with the reason
1. **R1 sits in the numbers' row (folding-rule (164, 86)), below the number line, between 4 and 8.** It is not 95 px above the brass. At full size, the 4→8 gap between the name plates is ~176 px and the token is 194 px wide, so there is no ≥12 px clear spot above the rule. Below the line it clears the numerals by 41–44 px and the line by ~23 px. Because M1 enters downward, M5b travels **up** onto the span.
2. **M1 enter is a 24 px slide from the pin's side, not a full pin→R1 travel (185 px).** A 185 px move in 0.29 s would run at ~20 px/frame against the 6 px/frame limit. Measured peak is now 4.1 px/frame.
3. **M5b travel takes 0.62 s with smooth easing, not 0.45 s.** This keeps the peak at 5.0 px/frame (≤6). The travel starts 0.19 s after the M5a lift peak.
4. **New exit:** in B016 the 4→8 leaf folds back (cue size-maybe). Left alone, the token stayed behind, detached on the number line (frame 2520, first pass). It now fades over the first 0.30 s of the fold (accelerate easing).
5. The M5c name exit uses the named ease `accelerate`, which is exactly cubic-bezier(0.4,0,1,1). The validator's sampler rejects array eases on opacity. Galleon and yacht now both start at M5c (before, yacht ran +0.09 s behind). The fly-off shape is unchanged.

## Verification
- V1 asset (helper's info.json + measured on frames): “twice” in Noto Sans Bold, ink median #184B36, cap 34.3 px at scale 1. Ink vs body on rendered frames: 8.59–9.24:1. Rim vs tray 3.52:1. Shadow offset at rest 0.
- V2: validator reports 0 errors, 0 warnings, smoothness hits 0. Only b011-015 changed. Nodes changed: matching-brass-span-1/-2, withdraw-yacht, withdraw-galleon, plus the new twice-token, twice-token-shadow and twice-token-face. Also changed: signal pulse-twice-b014, two assets, B013–B015 beats, and cues. audio_runs are identical.
- V3 (from JSON kinematics plus frames): peak speed M1 4.08, M2 2.71, M5 5.0 px/frame. Locked to the rule: the token is a child of folding-rule. Clearance on frames: seated token top 416 vs yacht plate bottom 401 = 15 px, and 24 px to the anything plate. At rest, ≥82 px to every plate. The numerals clear by more than 40 px.
- V4: every event is −20 ms (table). The M3 pulse is the only pulse on the token and sits ≥0.5 s from any other token event.
- V5: ink vs body is ≥8.6:1 on every measured frame. The body edge is carried by the 3.5:1 rim (body vs tray alone is 2.6–3.3:1).
- V6: span-1 has opacity 0 everywhere. The span-2 glint runs only from M5b −0.16 s to +0.45 s.
- V7: in frames 1860–1869 (guarded) the token settles at 62.28 just as the leaf starts its swing (62.25–62.30), so they read as one gesture. This works only because both are late against the Ravi take (see the guard note).
- Exit (B016 fold) checked on frames 2512–2527 (work/sheet_exit_B016.jpg). The token fades as the 4→8 leaf lifts and is gone by 84.07; it never sits detached.
- V8 identity: NOT DONE. The new-scene frames 1700/2600 are rendered (work/fd). The orig-scene render (work/origsys, frames 1700 and 2600 into work/fo) was stopped while still queued in the heavy lane (paused per 04:16 rule). RESUME: `cd ~/workspace/section-zero/polish && RENDER_LANE=heavy tools/render_slot.sh ~/workspace/tools/venv-capture/bin/python tools/warm_png.py <p054a>/work/origsys/system/scenes/section-zero-b001-035.final.json - --only 1700,2600 --png-dir <p054a>/work/fo`, then `cmp work/fd/01700.png work/fo/01700.png` and the same for 02600. Structurally, nothing changes before 61.99 s or after local 81.2.

## Open items for the combine job
- **B013 visual cues are keyed to the old take** (fold-look-eight, fold-measure-twice, fold-galleon, and so on, in the root). With the Ravi take, "twice" (61.73) comes before the rule lands (61.99) and the swing (62.25). The galleon enters at 64.54, which is after "galleon" (63.88) and while M2 leans (64.29–64.68). So M2's condition "galleon at rest ≥0.5 s before" fails until the cues are re-snapped. Existing pulses (for example pulse-8 at 61.673) are also still old-take numbers. Re-snap, then re-run the script; the M1 delay will drop to 0.
- V8 orig render still to run (resume step above).
- Contact sheets: work/sheet_M1_M2_M3.jpg (first pass, before the guard), work/sheet_M1_guarded.jpg, work/sheet_M5.jpg, work/sheet_exit_B016.jpg, work/base_sheet.jpg (before). Onset spectrograms: work/*_spec.png. Kinematics: work/kinematics.json.
