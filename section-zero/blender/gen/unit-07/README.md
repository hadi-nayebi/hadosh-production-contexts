# Direction · Unit 7 R1 · The house map and concept space

Extract the complete source package and open `filmwork/unit7-build/Picture-07-GEN.blend` in Blender 4.3.2. Keep the relative folders together. One animated camera follows the lesson. One stereo mix is packed into the scene. The timeline runs from frame 1 through 2620 at 30 fps, covering 87.333 seconds.

The 13 guide takes follow all 235 words of the approved script. The voice changes at the boundary with Unit 6. The package includes a separate subtitle file. Keep the recordings, music, fonts, libraries and review media in private production storage.

## Following the motion

| Unit 7 clock | What to watch | Edit inside filmwork |
| --- | --- | --- |
| 0:00–0:08 | The twelve houses from Unit 6 R6. The camera looks along the house direction. | `unit7-build/spec/entrance.json`, `build07.py` |
| 0:08–0:16 | The nearby cabin and cottage come forward. The question gets 1.6 seconds of breathing room. | `houses07.py`, `localtags.py` |
| 0:16–0:30 | The camera turns. The materials acquire colors. The two homes move along the new axis. | `unit7-build/spec/map.json`, `houses07.py` |
| 0:30–0:36 | One withdrawal reveals the common origin at the other end of the house direction. | `orbit07.py`, `unit7-build/spec/orbit.json` |
| 0:36–0:45 | The three small steps stay visible while their copies grow on the way to the common origin. | `concepts07.py` |
| 0:45–0:59 | The original houseboat and cutter drawings return. The houseboat step lands on the existing house ray. Patrol, sport and transport follow. | `concepts07.py` |
| 0:59–1:08 | The shared point lights up. Size, age and speed enter. | `concepts07.py` |
| 1:08–1:20 | Four groups form in sequence. Notice when brick joins the human-made group. | `families07.py` |
| 1:20–1:27.333 | Six names remain on “concept space”. Finer rays enter. Five more names settle as the orbit ends. | `families07.py`, `continuity07.py` |

The entrance comes from frame 2346 of Unit 6 R6. Its frame 1961 provides the common boat and house geometry. The pinned grid and concept meshes are linked. The builder imports the original artwork from `sources/fleet06.blend`. Keep each unit in its own folder.

Local height is a teaching coordinate. Four homes move by −0.031, four stay at zero and four move by +0.031. Area and age stay fixed. The group centers give three visible steps, including a sideways step for brick. Each step includes the area and age differences in this example. It illustrates how the sample groups differ. It does not measure an isolated material effect or establish a natural order among materials.

The next scene reads `unit7-build/continuity.json`. It records the evaluated camera, origin, 13 principal directions, 11 names, 28 fine rays and closing motion. Glass and water remain unnamed. The camera holds for the last 12 frames. Unit 8 owns the sphere.

## Playing the exact review

The repository directory contains production code and specifications. The matching private ZIP also supplies the generated scene, kit, assets, fonts, audio, checks and exact picture track. Work in a copy. Use Linux, Blender 4.3.2, Bash, flock, Python 3.10 or later, FFmpeg and FFprobe 7.1 or later. Audio analysis uses NumPy and SciPy.

Run from the top of the extracted source package. Choose fresh filenames for movies and reports.

```bash
sha256sum -c SHA256SUMS
cd filmwork
python join67.py solo export/Picture-07.mp4 ../audio-work/Unit-07.m4a --frames 2620 -o review.mp4
python verify.py --film review.mp4 --picture export/Picture-07.mp4 --mix ../audio-work/Unit-07.m4a --frames 2620 --report verify-local.json
```

To recreate the pair, put the separate `Unit-06-R6-review.mp4` in the package root. Run from `filmwork`.

```bash
python join67.py join ../Unit-06-R6-review.mp4 review.mp4 --frames 2620 -o pair.mp4
python seam.py review.mp4 --before ../Unit-06-R6-review.mp4 --join pair.mp4 -o seam-local
```

The pair has 4,966 frames. Unit 7 starts at frame 2347, or 1:18.200. Assembly copies both video streams. The AAC join runs on the continuous 48 kHz clock.

## Editing one shot

For a direct change, open a working copy, select `Type | Cabin`, change the text and save. For a repeatable revision, edit the label call in `houses07.py` and rebuild. A build replaces direct edits to the generated scene. Run from `filmwork`.

```bash
bash blenderjob -P build07.py
scene=unit7-build/Picture-07-GEN.blend
bash blenderjob "$scene" -P continuity07.py
bash blenderjob "$scene" -P audit07.py
bash blenderjob "$scene" -P typeaudit.py -- ../checks/labels.json
bash blenderjob "$scene" -P test_edit07.py
```

The last command changes a label in memory, renders before, during and after its appearance, restores the text and checks the pixels. The geometry audit evaluates every frame. It rejects a copy that loses its bearing, shrinks on screen or misses its destination.

The source ZIP includes the encoded picture and the RGB checksums of the 2,310 original poses. Build a local frame cache once, then use it to replace only the affected span. The first two commands create the cache. Run the last three commands after an edit. The example covers the first cabin label.

```bash
python review07.py render --frames work
python cache07.py pack ../checks/local-poses.mkv work
python review07.py render --frames work --start 250 --end 500
python review07.py encode --frames work --out revised-picture.mp4
python join67.py solo revised-picture.mp4 ../audio-work/Unit-07.m4a --frames 2620 -o revised.mp4
```

To restore a local cache to a new empty folder, run `python cache07.py restore ../checks/local-poses.mkv recovered`. The pack and restore commands compare every decoded frame with its RGB checksum. The distributed review hashes are in `checks/rendered-poses.json`.

The review uses 2,310 Cycles renders at 960 × 540, delivered at 1280 × 720. Frames 1–877 use four samples and the remainder use three. The opening glint and material reading beat have fewer samples in time. The question holds frame 355 through 464. Every frame from 707 onward has its own render. Use `--dense` for both render and encode to render every frame separately. Set `SIZE=100` for native 720p renders. For audio edits see `audio-work/README.md`. Rebuild the scene after mixing to update the packed track.

The checks cover incoming transforms, all seven transfers, visible type, the reversible edit, movie integrity and the join. Nine reference frames matched pixel for pixel after a fresh build in a different folder. An isolated dark grid at frame 220 was corrected by rendering that frame again. Playback verification now rejects a one-frame flash even when every packet is present. Repeat the checks after edits.
