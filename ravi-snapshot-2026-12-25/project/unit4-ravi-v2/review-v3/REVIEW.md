# Unit 4 v3 post-render review — PASS, no FAILs, 3 flags

Reviewer: Ravi review worker · Dec 23, 2026 ~19:14–19:40 EST · nothing changed.
Input: `deliver/Unit-04-Ravi-v3.mp4` (1,962 frames). Baseline v1 aligned with
+6 after f760 (item 23) and +34 after the item 22 insertion. Frames extracted
in one decode pass per film (v3, v1, U3 v4 last frame, U5 v2 first frames),
one ffmpeg at a time, niced. No Blender.
Evidence in this folder: `phone-sheet.png`, `join-sheet.png`,
`inset-f735-3x.png` (3× zoom), `trireme-f1139-2x.png` (2× zoom),
`framediff.json`, `asc.json`, `anim.json`, `audio.json`.

| Check | Result | Evidence |
|---|---|---|
| Frame count / format | PASS | ffprobe counted 1,962 frames, 1280×720, 30 fps, 65.4 s |
| Nothing unapproved changed | PASS | Aligned diff vs v1 at 28 frames: star-phase mean ~6.5/255 with 6.1% of pixels >25 — the cream cards replacing dark pills plus bigger heads (approved). Background corners 0.1–0.7/255 (encode noise), except photo-inset frames (2.45, the inset itself) and tray frames (join cards). Last frame vs v1: 0.11. Alignment +34 after item 22 confirmed (f1700 vs v1 f1666 diffs like its neighbours, no jump) |
| Arrows at 400 px | PASS, 1 flag | Doubled cones read as directions on `phone-sheet.png` (f97–f1700), tips on ring dots, no merged blobs; honey focus cones (houseboat/cutter) clear. Flag: trireme head below |
| Trireme end-on disc | FLAG | f1139 (`trireme-f1139-2x.png`): the head points near camera and reads as a small grey disc on its shaft at phone size, not as a direction. Pre-existing geometry, unchanged from v1. For Hadi: accept, or turn that one arrow per scene (item 5 remedy) |
| Boat names 20 px | PASS | Ascender on pixels (baseline→top of l/h/b/k): f300 houseboat 20; f1139/f1514 houseboat, runabout, coracle, hovercraft, trireme 21, carrack 20 — 20 px within row-span quantization (Ravi accepted 18:43). Descender words (speedboat 27 incl. p) and x-height-only canoe (14) consistent. Lowercase Lora, dark ink on cream, honey focus / grey context |
| Axis caps 16 px, pill colours | PASS | SPEED cap 16 px at f300; SIZE/EARLIER/RECENT 17 px at f1 (tray camera). Median pill fill: SPEED `#5A2985` (target `#5B2A86`), SIZE `#00575A` (`#00595B`), EARLIER/RECENT `#112A39` (`#132B39`) — all within ±2/channel |
| Item 12 axis glows | PASS | Pixel profiles vs f1088: size teal line plateau f1098–1104 (word "size" f1100); history segment f1112–1120 (peak ~f1114, "history"); speed violet f1136–1146, peak plateau f1138–1144 ("speed" f1139). Each peaks on its word. Note: history glow renders near-white at peak (median changed colour 237,241,231), size teal and speed violet keep their colours |
| Item 13 "home" bounce | PASS | Houseboat roof centroid: rest y552.7, apex y540.8 at f1222 ("home"), contacts ~f1228/1237/1243, bounce peaks 11.9 / 4.9 / 2.2 px — three shrinking bounces, label attached |
| Item 14 underline sweep | PASS | Fourth-slot bright pixels rise f1530→1542 (sweep on "purpose" f1533), hold under the empty slot, "?" grows into it f1590+; diff vs f1524 confined to x491–861, y581–668 |
| Item 22 pause | PASS | Voice silence 55.76–57.38 s = 1.62 s (thr 0.01; 1.60 at thr 0.002) after "go?" |
| Item 23 pause | PASS | Voice silence 24.73–25.89 s = 1.16 s (1.09 at thr 0.002) after "too." |
| B040 inset + shutter | PASS | f735 inset (`inset-f735-3x.png`): LANGUAGE MODELS sign visible, lowercase boat names, cone heads. Flash onset f699, peak plateau f700–703; shutter onset 23.32 s = f700, on "keep", separate effects track |
| Music / loudness | PASS | −14.82 LUFS, −1.74 dBTP on the deliverable. Bed (mix − voice − effects) never below −53.2 dB per 0.5 s, present throughout, no chime transients; sample-exact clean run verified by the music rebuild (`clean-music/ROLLOUT-MUSIC.md`) |
| Join 3→4 | PASS | U3 v4 last frame vs U4 f1: whole-frame mean abs diff 1.94/255, luma 172.07 → 172.12 (step 0.05). Visually identical shot (`join-sheet.png`); the four hot cards (hovercraft 7.07 etc.) are the shadow/AA grain Ravi waived at 18:43 with evidence in CHANGES.md (8) |
| Join 4→5 | PASS, provisional | U4 last vs U5 v2 f1: luma 31.45 → 30.2 (step 1.25), mean abs diff 1.49, glowing origin dot same position/size. Repeat against Unit 5 v3 before lock |
| Gaps / title-safe | PASS, 1 flag | Builder gap check (20 frames, `checks/v3-gaps.json`): no card/pill pair under 6 px anywhere. Only unsafe: off-screen `Rim | slip` (pre-existing) and houseboat card 17 px under the bottom title-safe line at f80 while in transit — clear at f97 and every read frame |
| Timing table (item 37) | PASS | CHANGES.md entries (1)–(8) each timed, edit/verify/render separate, incl. the stopped v2 render and gate waiver |

## Flags for Hadi (full context at delivery)

1. **Trireme arrowhead, whole star section (e.g. 0:38, f1139).** It points
   almost straight at the camera, so at phone size it is a small grey disc
   on a shaft rather than a cone showing direction. It was like this in v1;
   the rollout did not change its geometry. Options: accept it (the shaft
   still shows the line, and the card names the boat), or turn that one
   arrow a few degrees so the cone silhouette shows (small per-scene fix).
   Recommendation: judge it on the phone strip; accept unless it bothers him.
2. **Houseboat card dips below title-safe while moving (~0:02.7, f80).**
   17 px under the bottom safe line mid-transition, clear before it is read.
   No decision needed unless he objects.
3. **4→5 join is provisional** against Unit 5 v2; final check repeats on
   Unit 5 v3. Luma step 1.25 with the origin dot continuous — no visible jump
   expected, but it is not final until v3 lands.
