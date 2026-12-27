# Cut 17 rollout risks check (review, read-only)

Dec 23, 2026, about 19:46 to 20:00 EST. I changed nothing. Blender ran read-only at 1 thread, each run under `flock -w 60` on the absolute render-slot lock. The slot was free every time, and each probe took 1 to 3 s.

Evidence is in `rollout/risks/`:
- `probe.py` is the build's `production`-step DEPS probe, extended to list markers, fps and resolution.
- `u{3,4,5,6}.log` hold the raw DEPS output.
- `probe2.py` and `x{3,4,5,6}.log` check drivers, handlers and text blocks.
- `u6-music-ending.json` holds the music-ending numbers.

## Overall result: PASS, with 3 flags and no FAILs

## 1. Scene timing: PASS on all four scenes

The requirement comes from `cut17_steps.py step_production`:
- The scene runs frames 1..N, where N is the unit's movie frames.
- Markers = the Cut 16 `cues` count.
- `scene['retime']` = `clean-music/logs/plan.json` `orig_frames` and `pauses`.

I also checked every marker frame against the cue rule in `kit/retime_scene.py`: a marker sits on the first new frame whose old frame is ≥ the Cut 16 local cue frame, taken from `work/cut16/Direction-Cues-01-06.csv`.

| Unit | Scene | Frames | Markers (need) | retime = plan.json | Markers on cue rule | 30 fps, 1280×720 | External deps |
|---|---|---|---|---|---|---|---|
| 3 | `unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v5.blend` | 1–4084 | 17 (17) | yes | 17/17 | yes | 0 |
| 4 | `unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend` | 1–1962 | 13 (13) | yes | 13/13 | yes | 0 |
| 5 | `unit5-ravi-v2/project/Direction-05-Ravi-v4.blend` | 1–3095 | 11 (11) | yes | 11/11 | yes | 0 |
| 6 | `unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v3b.blend` | 1–2346 | 10 (10) | yes | 10/10 | yes | 0 |

- **No re-time is needed.** All four scenes would pass the `production` step's timing and dependency asserts as they stand.
- There are no drivers, no frame handlers and no module text blocks in any of the four scenes, so `-Y` changes nothing.
- **FLAG A: re-probe the final scenes.** Unit 5 v4 is the flicker-fix scene, before the grid. Unit 6 v3b is before the grid. Re-run `probe.py` on the actual grid scenes before `--final`, which takes about 2 s each. Also check that the grid adds no external file, no driver and no handler.
  - The Unit 5/6 renderer is `light.Renderer`. It draws only MESH, CURVE, FONT, SURFACE and META objects, plus quads marked as `plate` photos.
  - So the grid has to be baked into ordinary objects and keys in the scene, with no render-time code.
  - If the grid builder needs `kit/origin_grid.py` at render time, the package breaks: `export.py` imports only `light`.

## 2. Unit 5 linked files: PASS, nothing extra to copy

The rollout project `unit5-ravi-v2/project/` symlinks five items into `unit5-ravi-v1/work/project/`: `export.py`, `light/`, `assets/`, `actions/` and `stems/`.

**What the v4 scene uses from outside itself: nothing.**
- The DEPS probe found 0 unpacked libraries, images, sounds, fonts or movie clips.
- Both photos (B033 and B040 v2) are packed.
- `light/__init__.py` reads plate pixels from `img.packed_file` when packed, which is the case here, so no file path is needed.

**What the export uses:**
- `export.py` (18 lines) imports `light` from its own folder.
- `light/` loads `raster.so`. It recompiles from `raster.cpp` with g++ only if the `.cpp` is newer.
- `ffmpeg` comes from PATH.
- Nothing else: no `assets/`, `actions/` or `stems/` are read at render time. `light/validate.py` reads `assets/*.png`, but it is a test tool, not part of the render.

**The package already holds identical copies.**
- `work/cut16/unit-05/` has `export.py` (byte-identical to the v1 target), and `light/`, `assets/`, `actions/` and `stems/`.
- `diff -r` against the symlink targets shows no difference except a `light/__pycache__` folder, which exists only in v1.
- The `production` step copies only the scene into `unit-05/` and keeps Cut 16's `renderer: export` and `script: unit-05/export.py`.
- **So nothing has to be copied.** The symlinks never enter the package. Do not copy the symlinks themselves into the package; copy files only, if ever.

**Unit 6:**
- `unit6-ravi-v2/work/project/unit-06/export.py` is byte-identical to `work/cut16/unit-06/export.py`.
- It imports `light` from `../unit-05`, which the package already has.
- The v3b scene has 0 external dependencies.

**FLAG B: scene size.**
- Unit 5 v4 is 268,238,308 bytes. Unit 5 v3 is 27 MB, and Cut 16's Unit 5 is 10 MB.
- Unit 6 v3b is 88,301,984 bytes, against 8.8 MB for v2 and 8.3 MB in Cut 16.
- Both are about 10× bigger after the flicker fixes.
- This is not a gate failure: the blends go to Drive, not GitHub. But it means about 350 MB of extra upload and package hashing.
- **Recommend:** the grid builder runs an orphan purge, or saves with compression, and states the reason for the size, such as per-frame baked head keys or leftover pre-shrink data. Then the package step re-hashes.

## 3. Unit 6 music ending: PASS, with zero margin

I re-ran the gate exactly as it is implemented. That is `assemble_cut17.py`, the music-free tail and `tail_profile_db` over 0.5 s blocks at −70 dB, plus the rule `run_cut17.sh` applies to a real Unit 6: music-free ≤0.5 s, and the last 4 blocks must be strictly falling.

| File | SHA-256 (prefix) | Samples (= 2346 × 1600) | Music-free end | Last 3 s, 0.5 s blocks (dB) | Falling | Gate |
|---|---|---|---|---|---|---|
| `unit6-ravi-v2/work/audio/u6-v2-mix.wav` | 9cd47832 | 3,753,600 | 0.5 s | −17.0, −14.1, −20.1, −43.4, −67.6, −76.8 | yes | PASS |
| `clean-music/units/u6-clean-bed.wav` (what the gate measures in film assembly) | d085a097 | 3,753,600 | 0.5 s | −46.0, −52.1, −55.6, −61.7, −67.7, −76.9 | yes | PASS |

- Both hashes match the rollout refresh table. The last 10 ms peak is under 1e-6, so the file ends on silence with no click.
- **FLAG C: no margin left.**
  - The final 0.5 s block (−76.9 dB) counts as the full 0.5 s music-free allowance. The one before it is −67.7 dB, only 2.3 dB above the −70 line.
  - If any later change pushes that block below −70, the gate fails with "music-free end 1.0 s". Examples: re-trimming Unit 6's length by even a few frames, or re-shaping the fade.
  - The audio does not change with the grid, so this holds as long as Unit 6 stays at 2,346 frames.
  - At 0.1 s resolution the fade is not strictly monotonic: −72.0, then −64.7 dB at 1.3 s before the end. That is a soft note in the recording under the fade, far below hearing next to the voice. The gate uses 0.5 s blocks and passes.

## What this leaves for the morning
1. Re-run `rollout/risks/probe.py` on the final Unit 5 and Unit 6 grid scenes. The expected result is the same table as above.
2. Fill the Unit 5 and Unit 6 lines in `inputs-final.json`, with `scene_src` set to the grid scenes and `scene` set to `unit-05/…` and `unit-06/…`. Leave `script` and `renderer` unset so Cut 16's export route stays.
3. No re-time and no dependency copying are needed.
