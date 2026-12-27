# Section Zero: fast-change tools (Blender 4.3.2, Cut 13)

Built and tested Dec 22, 2026 on Ravi's VM (1.5 shared CPUs, 6 GB RAM, no GPU).
Blender lives at `~/workspace/tools/blender-4.3.2/blender` (SHA-256 matched the mirror's published hash).
The tools work on a **working copy** of the extracted project. They never touch GitHub or Drive.

## Files
- `fastedit.py`: runs one atomic change from start to finish (edit, partial render, splice, verify) and times each stage.
- `contact_sheet.py`: makes a labelled stills grid (film time and frame number) from any MP4.
- `examples/tint_boatness_label.py`: sample edit. It tints the Unit 6 "boatness" label red for local frames 1500–1520 and restores it on both sides.

## One change, start to finish
```sh
cd ~/workspace/projects/section-zero-blender
cp -r work/cut13 work/edit-N/project          # fresh working copy (or reuse the last edited one)
python3 tools/fastedit.py --project work/edit-N/project --unit 6 --frames 1499 1521 \
   --edit my_change.py --film work/film13.mp4 --unit-mp4 work/unit6-cut13.mp4 --out work/edit-N/out
```
- `--frames` takes the LOCAL frames the change can touch (unit frame numbers, 1-based, inclusive). The cue sheet `Guide/Cues.csv` maps film time to local frames.
- `--edit` is a bpy script that changes the scene. The wrapper saves the .blend afterwards. Leave it out to re-render the frames unchanged.
- Output files: `<film>-edited.mp4`, `<unit>-edited.mp4`, `fastedit-report.json` (timings and verification), plus `edit.log` and `render.log`.

## How it works
1. **Edit**: `blender -b <unit scene> -P edit.py`, then save.
2. **Window**: frames are only replaced between keyframes. K1 is the last keyframe at or before the change and K2 is the first keyframe after it. Every packet outside K1..K2-1 is stream-copied byte for byte. Keyframes land every 250 frames or fewer (about 8 s).
3. **Render**: the project's own `render.py` renders only the changed frames. The rest of the window comes from re-encoding the original's decoded frames (one extra encode, about 49–54 dB PSNR, which looks identical). `--full-window` re-renders the whole window in Blender instead.
4. **Splice**: the ffmpeg segment muxer cuts the original at K1 and K2. The ffconcat demuxer joins prefix + new window + suffix, the same method `render.py` uses in join(). The original audio is copied unchanged, and the subtitles are a separate file that stays the same.
5. **Verify** (fast by default): the frame count must match; every compressed packet outside the window must be identical; decoded frames from one GOP before to one GOP after the window must match the original outside the window, which proves both joins decode; and the audio packets must be identical. `--full-verify` decodes the whole film instead (about 2.5 min).

## Measured dry runs (stopwatch, this VM)
| Change | Edit | Render | Splice | Verify | Total |
|---|---|---|---|---|---|
| Unit 6 label tint, 23 frames, film + unit MP4 | 1.9 s | 3.2 s | 10.0 s | 13.4 s | **29 s** |
| Unit 6 same, but whole 250-frame window re-rendered | 2.1 s | 13.9 s | 4.6 s | 13.2 s | 34 s |
| Unit 1 (Cycles workshop), 10 frames re-rendered, film | – | 58.7 s | 8.2 s | 8.8 s | 76 s |

Every run passed. Untouched frames were byte-identical, the audio was identical, and the frame count was 15,540.

## Render speed per unit (measured on samples; full-unit times are estimates)
| Unit | Renderer | Measured | Full unit |
|---|---|---|---|
| 1 Workshop | Cycles, 3 samples, plus copying held frames | about 5.4 s per unique frame | 757 unique of 1,290 frames: **about 68 min** (est.) |
| 2 One number | tabletop: a Cycles backdrop per camera pose, then the CPU actor pass | 30 static-camera frames in 10.7 s | about 10 min (est.) |
| 3 The plane | tabletop | 30 frames in 11.1 s | about 20 min (est., camera moves need about 160 backdrops) |
| 4 Third number | tabletop; 1788–1908 are full Cycles frames | 30 static frames in 10.2 s; full-Cycles frames about 5 s each | about 21 min (est.) |
| 5 Inside the computer | CPU arrow renderer | about 0.05 s/frame | about 3 min (est.) |
| 6 Three at a time | CPU arrow renderer | about 0.08 s/frame | **134 s measured** (whole unit) |

## What fits the 5-minute target
- **Units 5–6**: any change fits, even a whole-unit re-render.
- **Units 2–4**: actor changes during static-camera stretches fit easily. During camera moves and Unit 4's full-Cycles ending, each frame costs about 5 s, so about 40 changed frames fit.
- **Unit 1**: about 40 unique changed frames fit (about 4 min of render). A change spanning a long shot will not fit at final quality.
- Ways to go faster: (1) review a 50% resolution preview first (an untested estimate puts it at about 4x faster for Cycles; this tool doesn't do it yet), then run the final render in the background; (2) give Blender more CPU, since this VM has only 1.5 cores and that is the main limit; (3) keep changes tight in frame range, because the tool only renders what you list. Eevee isn't a good substitute: with no GPU here it is unreliable headless and would change the look.
