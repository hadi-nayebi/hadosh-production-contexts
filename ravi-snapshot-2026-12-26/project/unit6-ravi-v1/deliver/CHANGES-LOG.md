# Unit 6 · Ravi v1: changes log

Source: Cut 16 Unit 6 (2,340 frames). v1: **2,346 frames (78.2 s)**, with +17 and −11 frame pause edits. Nothing published.
Scene: `work/project/unit-06/Direction-06-Ravi-v1.blend` (all 11 visual fixes, frame numbers as in Cut 16). `Direction-06-Ravi-v1-RETIMED.blend` is the same scene re-timed so scene length equals movie length (2,346 frames).
Movie: `deliver/Unit-06-Ravi-v1.mp4` (music Option B). `deliver/Unit-06-Ravi-v1-musicA-compare.mp4` has the same picture with the Cut 16 score (Option A).

## The 13 "apply on upgrade" fixes (each one done by its own timed worker)

Times are in seconds. v1 time is the position in the v1 video.

| Fix | What changed | On the word | v1 time | Edit | Verify | Render | Total | Est. | Rendered |
|---|---|---|---|---|---|---|---|---|---|
| U6-04 | ID labels "houseboat", "cutter": grow from a 3% dot plus the Unit 1 three bounces; leaders stay attached and fade with the label (they used to fade only, and finished 7–8 frames late) | F62 / F81 (±0) | 2.0 s / 2.7 s | 150 | 70 | 15 | 276 | 600 | F48–103 |
| U6-07 | Role labels "a home", "patrol": same grow and bounces (they used to fade only; "patrol" was 4 frames late) | F233 / F278 (±0) | 7.7 s / 9.2 s | 100 | 90 | 25 | 300* | 600 | F212–300 |
| U6-09 | Pause after "axes?" from 1.04 s to 1.61 s: hold F365 for 17 frames, voice moved by 27,200 samples of silence | — | 12.1 s | 0 | 300 | 0 | 330 | 480 | none |
| U6-11 | Amber glow on the brass of all three drums (rims, lamps, window bars) | F461 (±0) | 15.9 s | 67 | 29 | 25 | 121 | 600 | F454–476 |
| U6-20 | Amber glow on all 13 arrowheads (the hearth is not on screen at F988, so not the hearth) | F988 (±0) | 33.5 s | 64 | 10 | 10 | 122 | 600 | F980–1004 |
| U6-21 | "transport" label and arc moved +14 frames | F1070 (±0) | 36.2 s | 120 | 30 | 7 | 183 | 480 | F1034–1071 |
| U6-22 | "sport" label and arc moved +8 frames | F1132 (±0) | 38.3 s | 120 | 65 | 2.5 | 188 | 480 | F1102–1134 |
| U6-25 | Glow on the cruise-ship arrow (the scene calls it "runabout"; the "cruise ship" leader ends on it) and the houseboat arrow | F1247 (±0) | 42.1 s | 90 | 70 | 22 | 182 | 600 | F1240–1262 |
| U6-32 | Step arrow flares to white with a halo (strength 3.0, because the arrow is already near-white); finished by F1559 | F1545 (±0) | 52.0 s | 112 | 67 | 45 | 223 | 600 | F1538–1560 |
| U6-33 | Pause after "come from?" from 1.95 s to 1.57 s: drop F1614–1624, cut 17,600 voice samples of room tone (−76 dB) | — | 54.3 s | 0 | 420 | 0 | 420 | 480 | none |
| U6-37 | "house" label grows from a dot plus three bounces; leader attached (it used to fade, full 19 frames late) | F1921 (±0) | 64.2 s | 90 | 120 | 25 | 270* | 600 | F1910–1943 |
| U6-38 | Glow (peak 1.0) on the house label, leader and house arrow | F2023 (±0) | 67.6 s | 55 | 60 | 25 | 140 | 600 | F2015–2039 |
| U6-41 | Average glint moved −10 frames; brightness peak measured from pixels | F2286 (±0) | 76.4 s | 60 | 150 | 33 | 243 | 480 | F2246–2298 |

\* W07 and W37 were one agent working both items side by side, so their wall-clock times overlap.

**11 of 13 fixes took 5 minutes or less** (fastest 121 s). The two over were the analysis-only pause items: U6-09 at 330 s and U6-33 at 420 s. Both had to correct the inventory's claim that a still frame existed. Where a worker kept one timer, the split between edit and verify is approximate.

**Music (WM):** built `clean-music/units/u6-clean-bed.wav` (Option B) in about 5 minutes against a 15-minute estimate. It continues the clean recording from sample 7,785,864, exactly where Unit 5's bed ends. Ducking is +1.618 dB, so it matches Units 3–5 (−24.84 dB under voice, −18.84 dB in gaps). There's no fade-in. The fade-out runs 3.14 s, starting on the last sentence and reaching silence on the last sample. Ducking follows both pause edits. A ceiling at the gap level lowers one 40 ms fitting spike. `plan.json` now has unit 6 (backup: `plan.before-u6-WM.json`). Chimes are absent because the bed is only the recording times volume.

## Render choice and why

The seam test (F1000–1010, 0.18 s per frame, mean luma difference 0.33 against Cut 16) proved that splicing is safe. So only the 11 touched ranges were re-rendered: 422 frames in 124 s of Blender time, every run at `-t 1` with at most 2 Blender processes at once. Everything else is Cut 16 film frames. Pauses are picture holds and drops in assembly, and the voice is moved as whole takes. Every segment's edge frames match Cut 16 within noise (mean ≤ 0.44 levels).

## Merge proof

All 11 visual `apply.py` scripts were run in order on one copy of the pristine scene. Sampled every F-curve at every frame (5,426 curves):
- **0** curves outside the fixes' objects changed.
- Each fix's objects equal its worker's tested copy inside its window (0 mismatches). W07, W11 and W37 had no separate copy left, so they were checked against Cut 16 outside the window.
- The only differences outside a fix's window are colour values while alpha is 0, which can't be seen, and the W20/W25 and W37/W38 pairs, which overlap on shared objects by design.

## Re-timed scene

`kit/retime_scene.py --pauses [[365,17],[1613,-11]]` result: 2,340 → 2,346 frames, 670,644 keys moved, 0 curve mismatches. Rendering the re-timed scene at v1 frames 378–384 (inside the hold), 1626–1634 (after the cut) and 2340–2346 (the end) matches the v1 movie within codec noise (mean 0.36–0.54 levels). The renderer (`unit-05/light`, `unit-06/export.py`) has no hard-coded frame numbers. `export.py` reads `SLOTS` and defaults to `frame_end`.

## Not changed (Hadi's calls): see HADI-QUESTIONS.md
U6-14 (2.51 s pause), U6-27 (camera swing), U6-35 ("common origin" label), chimes and music option.

## Flags
- **U6-09:** no fully still frame exists near the gap. The inventory's "still F338–397" was wrong; the first truly still frame is F440. The hold pauses a 0.15 px per frame boat turn, and the picture runs up to 17 frames behind "three axes?" for 0.77 s. The clean alternative is a scene stretch with about 92 frames re-rendered.
- **U6-33:** the cut leaves a 0.57 px step in the slow houseboat drift.
- **U6-21/22:** group labels still use a plain fade, not the dot grow (taste).
- **U6-32 and U6-38:** both accents are visible at phone size but are the softest in the unit, because the objects are already near-white or amber.
- **U6-37:** at the first hop peak the short leader tilts about 25° to stay attached.
- **Kit lesson (W37):** `label_grow.py` doesn't key a hidden frame before the dot when the original curve starts later. Callers must pass `first_visible < P−8`. W37 fixed this in its own call.

## Review fix: "house" label grow (U6-37) put into the movie (Dec 23, 08:12–08:21 EST)
- **What was wrong (review FAIL 1):** the final assembly ran while the "house" segment was still being rendered, before `logs/segments.json` listed it. The delivered movie used 10 of the 11 re-rendered segments, so output frames 1916–1949 were still Cut 16, where "house" fades in 19 frames late.
- **Fix:** I re-ran `scripts/assemble_u6v1.py` with all 11 segments, with no render. Both files were rebuilt with their audio unchanged.
- **New gate in the script:** the assembly fails loudly if any segment in `segments.json` isn't used, if a segment frame isn't mapped, or if a segment is newer than the movie. `python3 scripts/assemble_u6v1.py --check-only` checks the same thing later, without re-assembling. It caught the old movie ("ASSEMBLY STALE … v1_1910_1943") and passes the new one.
- **Previous files kept:** `deliver/Unit-06-Ravi-v1-pre-housefix.mp4`, `deliver/Unit-06-Ravi-v1-musicA-compare-pre-housefix.mp4`, `logs/assemble-pre-housefix.json`, `scripts/assemble_u6v1.py.bak-pre-housefix`.

| Step | Time |
|---|---|
| Backups | 0 s |
| Script gate edit + `--check-only` proof on old movie | about 2 min |
| Re-assembly (B encode + A re-mux) | 293 s |
| Audio identity check | 3 s |
| Picture check vs previous movie | 53 s |
| Check vs Cut 16 + strip + phone-size images | about 1 min |
| Leader pop-on pixel check | 5 s |
| Total wall time | about 9 min (estimate 15) |

- **Render choice:** none. The segment `work/seg/v1_1910_1943.mp4` had already been rendered from the merged scene and reviewed as good.
- **New flag: "house" leader fade.** The leader appears at full length and fades in over Cut 16 frames 1910–1920, peaking at 182 levels. It is not a one-frame pop-on. Its largest single-frame step is +70 levels (F1913→1914), which is more than Unit 5's accepted 40–52. Worth a look in review. A smoother fade would be a curve edit plus about 10 frames of re-render.
- **Leader tilt at the first bounce:** eye-checked at phone size (640 px), frames 1923 and 1925. The line stays joined from the arrow tip to the label's left edge and reads as attached. Keep it.

## Follow-up: "house" leader fade smoothed (U6-37b, Dec 23, 08:21–08:38 EST)
- **Finding first:** the leader already arrived with its tag the Unit 5 way (alpha = full × tag grow k, dot frame to full, 8 frames; no line before the dot). The +70 figure in the review fix could not be reproduced. Measured with Unit 5's own line-only method (mean one-frame step over line pixels present in every frame, delivered movie), the fade's largest step was **43.4** levels (video 1919→1920), under Unit 5's accepted 52, but about twice the ID leaders (houseboat 17.3, cutter 20.7) and Cut 16's own fade (≈14–15).
- **Why it was sharper:** this leader runs at alpha 1.0 (Cut 16 value; the ID leaders run at 0.77) and the rendered line brightness rises roughly with the square root of alpha, so the first grow step (k 0.03→0.26) lit most of the line in one frame.
- **Fix:** alpha = full × k² on the same 8 grow frames (F1913–1921 scene, video 1919–1927), so the line's visible strength follows the tag's growth. Geometry, attachment and bounce untouched. On the dot frame the line is now essentially invisible (alpha 0.0009) instead of a faint full-length line.
- **Result (delivered movie):** largest fade step **25.6** levels (was 43.4); steps 25.6 / 22.9 / 21.9 / 19.7 / 11.9 … — in line with the ID leaders. The one larger value later in the series (107) is the first bounce tilting the line out of the horizontal measuring mask; it is geometry, unchanged from before (102.9).
- **Other grown labels' leaders (U6-04 "houseboat", "cutter"):** largest first-appearance steps 17.3 and 20.7 — under 52, not changed. (Their 68–72 values are the same bounce-tilt mask artefact.) The U6-07 "a home"/"patrol" labels have no leader objects in the scene (only 3 leader objects exist).
- **Scenes:** `Direction-06-Ravi-v1.blend` and `Direction-06-Ravi-v1-RETIMED.blend` both edited (backups `*-pre-leader.blend`). Curve check over all 5,426 curves × every frame: only `Long label` alpha changed, F1913–1920 (merged) / F1919–1926 (re-timed); re-timed curve equals merged at +6 on F1900–1990.
- **Render:** segment F1910–1943 re-rendered (whole existing segment, so the segment list is unchanged; 9 s, one thread, one Blender). Old segment kept as `work/seg/v1_1910_1943-pre-leader.mp4.bak`.
- **Assembly:** `scripts/assemble_u6v1.py` (segment gate passed; `--check-only` passes). 2,346 frames. Option A re-muxed; video streams of A and B byte-identical. Decoded audio hashes identical to before for both files.
- **Previous files kept:** `deliver/Unit-06-Ravi-v1-pre-leader.mp4`, `deliver/Unit-06-Ravi-v1-musicA-compare-pre-leader.mp4`.
- **Strip:** `deliver/strips/U6-37b-house-leader-fade.png` (rows Cut 16 / v1 before / v1 now, exact frames). Phone 640 px: `review/evidence/U6-37b-house-leader-phone-640.png` — eye-checked: the line arrives faint with the small word and strengthens with it; reads as attached.

| Step | Time |
|---|---|
| Read + measure before (Unit 5 method) | ~6 min |
| Edit (both scenes) | 5 s |
| Curve check (all curves, 4 scenes) | ~5 min (≈1 min compute; a slow compare loop of mine was killed and rerun) |
| Render F1910–1943 | 9 s |
| Assembly + Option A re-mux | 375 s |
| Verify (frames, seams, audio, steps) | ~70 s |
| Strip + phone image | 13 s |
