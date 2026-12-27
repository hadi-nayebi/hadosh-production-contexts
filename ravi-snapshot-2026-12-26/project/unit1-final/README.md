# Unit 1 · Ravi FINAL (lock candidate) — Dec 22, 2026

## Deliverables
- `Unit-01-Ravi-FINAL.mp4`: 45.20 s, 1356 frames, 30 fps. The picture is bit-identical to v5 (framemd5 checked). The audio was rebuilt to follow the music rule.
- `Atelier-Ravi-FINAL.blend`: the v5 scene plus packed sound strips.
  - Channel 1 holds one music strip: `score.wav`, frames 1–1290, untouched.
  - Channel 2 holds the nine voice strips at the FINAL frames.
- `Units-01-02-stitch.mp4` (5.9 MB, 137.93 s): Unit 1 FINAL, then Cut 13 Unit 2. It checks the picture and voice seam.
  - **Its music is not one bed.** No film-long track exists (see below).
- `adopt/`: repo files prepared locally and **not pushed**: `production.json`, `Guide/Words.csv`, `Guide/Cues.csv`, `Direction-Cues-01-06.csv` and the shifted SRT.
- `logs/`, `scripts/`: every measurement and build step.

## Hadi's music rule (Dec 22, 2026, 22:11), the standing audio rule
One continuous background track plays from the first frame to the last.
- Never cut, loop, duplicate, stretch, crossfade or stitch it.
- Only its volume (gain or ducking automation) may change.
- Changing a pause moves voice only.

### How full-film audio must be assembled from now on
1. **Music bed:** ONE source file at least as long as the film, around 8 min 40 s for the FINAL timeline.
   - Place it once, at film frame 1 and offset 0, on a single strip or a single array copy.
2. **Voice:** per-unit voice stems or takes, each placed at its master frame. Only silence goes between takes.
3. **Volume automation:** one gain envelope on the bed (static gain plus duck under the voice) is the only processing allowed on the music.
4. **Mixdown:** sum bed and voices, then master to −14 LUFS and ≤ −1 dBTP (MUSIC.md rule 10).
   - The film mix may then be split into per-unit FLACs (Mix-NN) for delivery. Each split is cut from the single bed.
5. **Verify every build** with `scripts/verify_music_continuity.py`, run on the bed against the source. The result must show one offset.
   - `scripts/dup_map.py` must show no repeated passages that are not in the source itself.

## Music audit: findings
- **Unit 1 score** (`u1audio/score.wav`): 43.0 s, 24-bit stereo, steady 136 BPM.
  - No internal repeats (2-beat self-similarity: 0 pairs).
  - It fades to about −58 dB by 41 s and ends at 43.0 s.
- **v5 broke the rule.** It repeated music at four places: 16.32 s (0.43 s), 18.49 s (0.43 s), 26.83 s (0.90 s) and 42.27 s (0.43 s). Each used a 30 ms crossfade.
  - These were part-beat repeats (0.43 s against a 0.441 s beat), so not whole bars.
  - Alignment against the source confirms the offset jumps 0 → 0.40 → 0.81 → 1.68 → 2.08 s.
- **FINAL meets the rule within Unit 1.**
  - The bed equals the source sample-for-sample for 0–43.0 s, at offset 0, gain 1.0, with no edits.
  - Proof: an exact sample comparison of bed[0–43 s] against the source returned True, and the builder logs zero edits.
  - Windowed cross-correlation is weak evidence on this quiet, repetitive 136 BPM bed. The voice dominates the full mix, and the pulse matches itself every beat. Sample equality is the real test.
  - By the same test, v5 is clearly broken: subtracting the voice leaves music that tracks the source only at shifted offsets.
- **Cut 13 itself is not one continuous track.**
  - Every unit packs its own score: u1 43.0 s, u2 92.73 s, u3 138.17 s, u4 63.6 s, u5 102.5 s, u6 78.0 s. Each restarts at its unit boundary.
  - The beat grid does not carry across any boundary (8.84 / 35.77 / 2.86 / 4.90 / 6.86 beats).
  - Large passages repeat between units (see `logs/dup_map_cut13.json`):
    - Unit 2 at 0:11–1:32 reappears as Unit 5 at 0:01–1:22 (81 s).
    - Unit 5 at 0:16–1:29 reappears in Unit 6 at 0:01–1:15 (68 s in three runs).
    - Unit 2 at 0:27–1:31 reappears in Unit 6 (57 s in three runs).
    - Unit 3 at 1:44–2:18 reappears in Units 5 and 6 (about 25 s each).
    - Unit 2 at 0:42–1:30 reappears in Units 3 and 4 (about 30 s).
- **No film-long source track was found** in the project or in Drive. The other candidates are short:
  - `music-r3.wav` ≈ 100 s
  - `claude-3d-v2-score` ≈ 114.6 s
  - `U4-score-ending-t01` ≈ 17.6 s
- **Track length:** the FINAL film needs 15,606 frames = 520.2 s (8:40.2). Cut 13 was 15,540 frames = 518.0 s.
  - Under Unit 1 FINAL, the Unit 1 score ends at 43.0 s (already faded), so the last 2.2 s of Unit 1 have no music.
  - The voice ends at 44.6 s. Unit 2's own score starts at 45.2 s.
- **Hadi decides:** to make the whole film follow his rule, one film-long track (≥ 8:41) is needed. Options:
  - Hadi supplies or chooses a track.
  - Ravi generates one continuous 136 BPM piece from the same keys, pad and pulse palette.

## Stitch answer
- **Unit 2 simply follows.**
  - The picture handoff is unchanged: the FINAL last frame matches Cut 13 frame 1290 (mean difference 1.97 of 255, which is encode noise). The cut step is 12.19, against 11.98 in Cut 13.
  - The audio seam has no click (jump 3e−6) and no gap or double.
- **Nothing needs re-rendering.** Units 2–6 move +66 frames (+2.2 s). Hadi confirmed nothing is synced to music.
- **Unit 1 does not need to return to 43.00 s.**
- **What to update on adoption** (prepared in `adopt/`):
  - `production.json`: Unit 1 frames 1290 → 1356, `mix_frames[0]` 1356, stem `Direction-01-FINAL`, hashes to recompute.
  - `Words.csv`, `Cues.csv`, `Direction-Cues-01-06.csv` and the SRT: shift every frame or time after the four pause points.
    - The points are +13 after frame 492, +13 after 531, +27 after 776 and +13 after 1212, so +66 from Unit 2 onwards.
  - Master `.blend` scene ranges: Unit 1 ends at 1356, and each later unit starts 66 frames later.
  - `Mix-01.flac`: replace it with `work/u1-final-mix.wav`, encoded to FLAC.

## Changes log, v4 → FINAL
| Version | Change | Edit | Render | Verify |
|---|---|---|---|---|
| v4 | 11 changes: book → words, CRT → numbers, researched pauses (see ../unit1-ravi-v4/) | see v4 log | see v4 log | see v4 log |
| v5 | Question pause 2.9 → 1.57 s, true parabolic arcs, labels grow from a dot | see v5 log | see v5 log | see v5 log |
| FINAL | Audio rebuilt under the music rule: the v5 repeated beats were removed, the score was laid once and untouched from frame 1, and the voice was placed at the v5 frames | 1.4 s (script) | 0 s picture (v5 frames reused, framemd5 identical); mux about 3 s | about 20 s (continuity, LUFS −14.5 / peak −2.1 dBFS, frame count) |
| FINAL | Sound strips packed into the .blend (music on channel 1, voice on channel 2) | 2.1 s | n/a | strip list checked |

No visual polish was applied. The four QA flags stay unchanged, per Hadi.
