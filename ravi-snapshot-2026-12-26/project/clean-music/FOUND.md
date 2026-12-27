# Clean background music and clean shutter: FOUND

Research worker, Dec 23, 2026, about 04:52 to 05:22 EST. Read-only for unit files: nothing in any unit, scene, kit or cut was changed. Hadi's rules applied: sound effects are never embedded in the music, no patch work (no volume dip, no short clean piece spliced over the shutter), and each unit's music is one continuous, unedited run.

## 1. The clean recording (found)

- **File:** `src/workshop-score.mp3`. It is 262.032 s of 48 kHz stereo MP3, git blob `1fdac096aee1d108e78f7a2fffe19d4658f288f7`, from the repo `hadi-nayebi/hadosh-production-contexts`.
  - It is on branch `codex/section-zero-in-the-computer` as `section-zero/direction/final-editable/assets/audio/score/workshop-score.mp3`.
  - It is also on `codex/direction-blender-opening` and `muse/sz-beat-B040` under `section-zero/muse-polish/system/scenes/assets/audio/score/`.
  - A decoded copy is in `src/workshop-score.f32.wav`. It was decoded with ffmpeg, and the decode is bit-exact to what the scores were built from: one 0.5 s window nulls at −149 dB.
- **Every unit score is this recording × a volume envelope.** "Envelope" means a slowly changing gain; the ducking under the voice and the fades are baked into each unit's file. On top of that, Units 3 and 4 have the shutter added.
- **Proof method:** I fitted a piecewise-linear gain with a knot every 400 samples (8.3 ms), then took the published score minus gain × recording. Absolute levels are in dBFS.

| Unit | Recording in-point | Length | Recording out-point | Null residual (whole unit) | Notes |
|---|---|---|---|---|---|
| 1 | 0.000 s (sample 0) | 43.000 s | 43.000 s | **−106.3 dB** (worst second −91.7) | one run |
| 2 | 43.000 s (sample 2,064,000) | 92.733 s | 135.733 s | **−95.9 dB** (worst second −91.5) | one run; continues exactly where Unit 1 ends |
| 3 | 135.733 s (sample 6,515,200) | 138.167 s | — | **−96.0 dB** outside the splice; −113.9 dB across the crossfade fit | **NOT one run.** See §3 |
| 4 | 118.5914 s (sample 5,692,389) | 63.600 s | 182.19 s | **−97.6 dB**; −94.7 dB inside the shutter window once the SFX is modelled | one run + shutter |
| 5 | 53.220 s (sample 2,554,560) | 102.500 s | 155.720 s | −90.0 dB (one second, local 82 s, at −70 dB) | one run; matches the Unit 5 inventory |
| 6 | 68.220 s (sample 3,274,560) | 78.000 s | 146.220 s | **−65.8 dB** (several seconds at about −55 dB: local 24–28, 57, 60, 64, 75 s) | flag, see §5 |

- **The recording is shutter-free at both shutter positions.**
  - A 4 kHz high-pass burst check, per frame, compared the published score with the recording at the aligned spot.
  - Unit 3: published −33.6 dB peak; recording flat at about −67 dB.
  - Unit 4: published −34.0 dB; recording flat at about −49 dB.

## 2. The clean shutter (found: the exact sample used)

- **File:** `src/camera-shutter-sfx.wav`, also copied as [shutter-clean-original.wav](sandbox://workspace/projects/section-zero-blender/clean-music/shutter-clean-original.wav).
  - 0.872 s, 48 kHz stereo, 24-bit, SHA-256 `fda7927e4c50b47c0ef3a500c7bcb40034687333980f4c6a7a6e37d7ccfa5aff`.
  - Same branches as the recording, in the `assets/audio/sfx/` folders: blob `c8f9e5d3aa0834d908896f0d18d149197c1374c1`.
  - It is a pure effect with no music under it.
- **Proof it is the one mixed in:** it was added linearly at gain **0.346 (−9.2 dB)** in both units, with no sub-sample offset.

| Unit | Shutter onset, sample (in the original score file) | Onset, seconds |
|---|---|---|
| 3 | 4,755,243 | 99.0676 s |
| 4 | 1,120,043 | 23.3342 s |

- With gain × recording + 0.346 × this sample, the residual is −98.8 dB (Unit 3) and −94.7 dB (Unit 4).
- **Do not use** the other candidate, `camera-shutter-small.wav` (0.22 s mono). It does not fit: the residual barely changes.
- **Do not use** the current W5 clip `unit3-ravi-v2/items/W5/shutter.wav`. It was cut from the score and carries music.
- **To place the shutter anywhere:** put `shutter-clean-original.wav` on its own effects strip at gain 0.346, onset at the flash start + 5.7 frames (the Cut 13 relationship; see the consistency report F5).

## 3. Unit 3's published score already breaks the one-run rule (pre-existing, from Cut 13)

- **Where:** local 103.47 to 104.33 s of `u3-score.wav`.
- **What:** the score crossfades, over about 0.86 s, from recording 239.2 s back to recording **84.0 s** (offset −19.5752 s), and then plays to the end of the unit (recording 118.59 s). The two-source gain fit shows it exactly: g1 goes 0.0573 → 0 while g2 goes 0 → 0.023.
- **Why it was done:** the recording is only 262 s. Unit 3 starts at 135.73 s and needs 138.17 s, so only 126.3 s are left.
- Unit 4 then continues at recording 118.59 s, so the whole film's music is one playback with this one loop jump, placed inside Unit 3.
- In Cut 16 and Unit 3 v1 the music starts 62 frames into `u3-score.wav`, so the jump is still inside the unit, at about local 101.4 s of v1.
- **What this means for Unit 3:**
  - Re-cutting Unit 3 as one clean run *at its current musical position* is impossible. That would need a splice, so I didn't make one.
  - Objectively correct options (Hadi's call on which):
    - **(a) Start Unit 3's run earlier in the recording**, at ≤ 123.8 s, so 138.17 s fits. The Unit 2→3 join becomes a normal between-unit crossfade, Cut 16 style, which his rule allows.
      - One clean choice is to start at 84.0 s minus the length needed to end where Unit 4 starts. Recording 118.59 − 138.17 is negative, so Unit 4's in-point would then also need re-choosing; or Unit 4 keeps 118.59 and the 3→4 join is a crossfade.
    - **(b) Move the loop jump to a unit join** instead of mid-unit. For example, Unit 3 = recording 84.0 → 222.2 s (one run, then crossfade into Unit 4's run).
  - The music-builder should compute the in-points from the unit lengths after the v2 frame counts settle.
- **Unit 3 clean file, for reference:** [u3-clean-part.wav](sandbox://workspace/projects/section-zero-blender/clean-music/u3-clean-part.wav) is the published `u3-score.wav` with the shutter removed exactly. It differs from the original by −97.3 dB outside the shutter window, with no burst left at the shutter.
  - **It still contains the pre-existing splice.** Use it only as a shutter-free like-for-like, not as the rule-compliant answer.

## 4. Unit 4: clean, rule-compliant, ready

- **File:** [u4-clean-part.wav](sandbox://workspace/projects/section-zero-blender/clean-music/u4-clean-part.wav). This is gain(t) × recording[118.5914 s + t]: one continuous run with the shutter removed.
  - Same length as `u4-score.wav` (3,052,800 samples).
  - −97.6 dB from the published file outside the shutter window.
  - High-frequency level at the old shutter is −67.8 dB, the music's own level (−72 dB two seconds earlier); it was −34.0 dB.
  - SHA-256 `37ae7966e4c9fe7658ba91a7e10cf0bd794dc369d64c71f0e5df54cc5790f525`.
- It is written by a fitted envelope, so it equals the original Unit 4 volume shaping to −97 dB. Then add `shutter-clean-original.wav` at 0.346 wherever the flash lands, e.g. on "keep" at frame ~718.
- **Even cleaner path:** have `kit/audio` cut every unit straight from `workshop-score.f32.wav` with an explicit gain envelope. Same in-points as the table; the envelope is a slow, documented volume curve. Then "music = recording × envelope" is the sample-exact proof that each unit is one untouched run, volume only.

## 5. Flags

- **Unit 6:** residual of about −55 dB in several seconds (local 24–28, 57, 60, 64, 75 s; level there about −42 dB). Either something besides the recording is in `u6-score.wav`, or the gain there steps faster than 8 ms. The audit found no shutter there. Check it in the Unit 6 upgrade: not investigated further here.
- **Unit 5:** one second (local 82 s) at −70 dB, minor; same check.
- **Other sources searched, and not the source:**
  - `workshop-underscore.mp3` (736 s) is a looped, different mix (correlation 0.88–0.96, never exact).
  - `assets/score.ogg` (opus, mono, 127.6 s) did not match.
  - `work/music-src/*` (`claude-3d-v2-score-mix.wav`, `music-r3.wav`, `U4-score-ending-t01-mix.wav`) are other productions' music.
- **Not searched:** Google Drive. The source and the sample were found in the repo with sample-exact proof, so Drive wasn't needed.

## Files (all in `~/workspace/projects/section-zero-blender/clean-music/`)

- `src/`: downloaded repo blobs (recording, shutter, underscore, ogg, analysis json) and float decodes.
- Scripts:
  - `find_offsets.py` (coarse search)
  - `align.py` (per-0.5 s alignment; `align_34.txt`, `align_windows.json`)
  - `shutter_id.py`
  - `envelope_fit.py`
  - `joint.py` (envelope + SFX joint fit; `joint_fit.json`)
  - `u3_splice.py` (`u3_splice.json`)
  - `all_units.py` (`all_units_fit.json`)
  - `u56.py`
- Outputs: `u4-clean-part.wav`, `u3-clean-part.wav`, `shutter-clean-original.wav`.
