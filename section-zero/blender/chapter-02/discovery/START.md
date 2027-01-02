# Direction · Chapter 2 · Concept Space

## Open the scene

Extract **Direction-Chapter-02-Scene-R3.zip**. Open **r3/Chapter-2.blend** in Blender 4.3.2. Its single continuous sound strip plays A from frame 1. The first frame is deliberately dark. For a quick check, jump to frame 6,599. Numpad 0 enters the camera. Keep r2/art and r3/sound beside the project as extracted. The r2 folder identifies the original design library. The scene carries its own local copies of the artwork, fonts and textures. No auto-executing script is required.

The two full films share the same 11,608 pictures at 30 fps. Each picture spans 1,600 stereo sample frames at 48 kHz. Reading-A.txt and Reading-B.txt contain just the words. Sound positions are in r3/sound/cues-A.csv and cues-B.csv. “Approximate” means a legacy cue boundary is an estimate. Times in the cue sheets start at zero. The first Blender picture is frame 1.

To hear B in Blender, replace the sound strip with sound/Chapter-B.flac at frame 1, or use the command below from the extracted root. It creates r3/Chapter-2-B.blend with the B cue markers. The script refuses to overwrite an existing file. The two alternatives share one animation. Never combine their soundtracks.

```sh
blender -b --factory-startup --disable-autoexec -t 1 r3/Chapter-2.blend --python-exit-code 1 -P r3/choose.py -- B
```

## Find the lesson

* 2:18 · The houseboat asks what living aboard adds to boatness.
* 3:12 · The same twelve homes acquire a new question. The example scores are judgments about words.
* 3:35 · Four gold points meet at their mean. The step begins at the center of twelve.
* 3:49 · Houseboat returns before cutter. The race gives us sport and cargo gives us transport.
* 4:16 · Brick belongs in two groupings. The question determines which one we see.
* 4:29 · Thirteen concepts in four groups share one origin. The continuing shot expands into the sphere.

## Render or revise

The direct renderer uses Blender’s evaluated camera and native geometry. Linux x86-64, Blender 4.3.2 with NumPy, GNU C++17 with OpenMP, libfftw3f.so.3, FFmpeg 7.1 with libx264, and Python 3.11 or newer with NumPy were used. This renderer reproduces the chapter’s specific emission materials, glass and typography. Changes to shaders or lighting require a new comparison. Blender viewport shading and Cycles use different sampling.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PAINT_THREADS=2
blender -b -t 1 --factory-startup --disable-autoexec r3/Chapter-2.blend --python-exit-code 1 -P r3/project.py -- --frames 4189 6475 6599 6925 7140 7390 8071 11608 --output frames --receipt frames.json
blender -b -t 1 --factory-startup --disable-autoexec r3/Chapter-2.blend --python-exit-code 1 -P r3/project.py -- --range 1 11608 --film Picture.mp4 --receipt full.json
bash mux.sh
```

The range command is a full fresh render. The provided movies used the production cache for unmodified ranges. A fresh encode can have different compression. Compare raw frame hashes for image identity.

## Editable source and checks

For voice takes, stems, animation builders and the previous input, extract **Direction-Chapter-02-Build-R3.zip** into the same root as the scene package. The archives contain separate files. Read REBUILD.md there. Both archives are private. Permission to review the project does not authorize redistribution of the voice or recording.

The review folder contains machine-readable checks. The renderer produced fresh RGB for 5,280 pictures. 4,540 changed versus R2. The picture streams in A and B match, including timing. All 18,572,800 stereo sample frames of the pre-encode score were preserved. Differences between the two masters stay inside alternative speech intervals. Legacy speech before the revised material derives in part from an older mixed recording and may retain low-level residue. The final AAC is lossy. The phone check is a 480 × 270 simulation. Creative approval remains with Hadi.
