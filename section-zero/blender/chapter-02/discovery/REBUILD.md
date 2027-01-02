# Chapter 2 · Rebuild the first concept map

Use a new directory. Extract **Direction-Chapter-02-Scene-R3.zip** and **Direction-Chapter-02-Build-R3.zip** into it. Both archives use the same root. The first contains the directly usable scene and the second supplies construction inputs, voice takes, separate stems, calculation code, the R2 input scene and the two annotated review images. The r2 library belongs to the same chapter. R2 code and JSON retain the original names and paths for reproducibility. Historical records mention earlier media. The inputs used by the steps below are included. Use START.md for Blender and renderer requirements.

## Check the files first

```sh
sha256sum -c SHA256-Scene.txt
sha256sum -c SHA256-Build.txt
. ./env
python3 restore.py
python3 transcripts.py
```

restore.py adds the original narration to Bed.flac to recover the original PCM, assembles each new take at its audible onset and confirms the new mixes against the two lossless chapter tracks. It also verifies that the dry Voice-A.flac and Voice-B.flac tracks plus the single Bed.flac reproduce both masters. The bed is in r2/sound/media. The dry tracks are in r3/sound. There is no change in the music clock. Only the voice is replaced in 137.99–171.79 and 184.325–277.37 seconds, with a 20 ms voice fade outside each edge. The cue sheets include music-only gaps. The script export excludes them and verifies the word order against every speech row. Raw takes are in r3/takes. Only takes used in a film are included. Use a working copy for all changes.

## Rebuild the scene from the exact preceding input

The directly playable file is already in the Scene archive. Use these commands only for a fresh reconstruction. Preserve that file under another name first.

```sh
. ./env
mv -n r3/Chapter-2.blend r3/As-delivered.blend
blender -b -t 1 --factory-startup --disable-autoexec r2/Chapter-2.blend --python-exit-code 1 -P clock3.py
bash prep.sh all
blender -b -t 1 --factory-startup --disable-autoexec scene3.blend --python-exit-code 1 -P r3/choose.py -- A
blender -b -t 1 --factory-startup --disable-autoexec r3/Chapter-2.blend --python-exit-code 1 -P r3/inspect_scene.py -- verify-scene.json
blender -b -t 1 --factory-startup --disable-autoexec r3/Chapter-2.blend --python-exit-code 1 -P r3/project.py -- --frames 1 3472 4141 4500 5277 5834 6280 6512 6599 6901 7152 7314 7404 7861 8159 8528 10550 11608 6599 --receipt new-samples.json
python3 check_sample.py new-samples.json
```

The output should agree with the saved random-seek hash in r3/review/scene-A.json. A different Blender save may change the binary digest. Check the evaluated poses and RGB output separately. Rebinding B changes sound and cue markers only. The builder retimes native keyframes, then edits the existing world. It does not import previously rendered shots into Blender.

## Edit precisely

* clock3.py maps old to new times on a single clock. Keep times increasing and endpoints fixed. auditcam.py evaluates the one perspective camera at every picture.
* materials.py locates the four actual wood tips, takes their mean, and uses it as the end of the same step that travels. Verify both means after editing the associations.
* bridge.py carries the boat artwork and colors from the earlier comparison into the reminder and three examples. prep.py preserves the singular word “boat” between grouping and expansion.
* script3.py selects takes, pauses and starts. The supplied checks expect the existing readings. When creating new ones, retain old receipts, hash new sources in r3/readings.json and create fresh, clearly named mixes. The script guards against speech overlaps, hard peaks and musical drift. Use a separate sound strip only when auditioning, then return to a single full mix for delivery.

## Reproduce the review video

A full render from the current file is described in START.md. The following alternative requires the exact previous viewing file in the same root, named Direction-Chapter-02-Concept-Space-R2.mp4. Its SHA-256 must start with c402da107baa. The script verifies the full hash. This previous viewing file is needed only for the range cache. No cache is required for a fresh full render.

```sh
mkdir windows src
python3 gather.py --prepare
bash render3.sh r3/Chapter-2.blend $(seq 3361 240 8401)
python3 gather.py
bash mux.sh
python3 r3/review/verify_films.py delivery/Direction-Chapter-02-R3A.mp4 delivery/Direction-Chapter-02-R3B.mp4 --r2 r2 --output rerun.json
bash preview.sh
python3 shortverify.py
```

Start with empty output directories. Never reuse the cached windows after changing the scene. Each window is a closed 240-picture encoding interval. Outside the affected windows the preceding encoded video packets were carried forward. The complete new audio is encoded once per film. The shorter comparison clips are extracts with 180 ms edge fades for isolated listening only.

## Editorial checks

Use the recording script alone first. Every new category needs an example the listener recognizes. Listen for the two centers before “wood,” houseboat before cutter, a race before sport, and cargo before transport. Then mute the voice and follow the same identities and colors. The voice supplies the question and the reasoning. The image carries positions, motion and timing. Keep all shot instructions separate from spoken lines.
