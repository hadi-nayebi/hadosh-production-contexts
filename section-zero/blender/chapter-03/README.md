# Direction · Chapter 3

Private **picture study 01** and **writing review 02**. This build keeps the R8 performance and tests the new path back to canoe. Hadi is reviewing the proposed Unit 10 speech. The picture rhythm is provisional. It will change against measured speech. No new dialogue has been generated.

## Writing review 02

Hadi’s annotated opening supersedes the first read. Keep the ride on the boat bearing as the through line. Separate the original calculation from the two-token illustration. Remove the opening floating test. Carry the unnamed step through the grammar comparison and let the suffix explanation land only after reaching the common origin. Keep the dictionary question at the end.

Use `review/Unit-10-picture-script.md` for narration paired with picture notes. The clean voice proposal in `review/Unit-10-proposed.txt` starts after R8. Run `python3 -B review/verify_read.py` before recording. This checks the two copies and the story order. Approval is still required.

The Blender build below documents study 01. Its opening, timing, adjective sequence and order of arrival at the root predate the new read. The 15 revised beats deliberately carry no frame numbers. Retire those earlier timings when staging review 02. Car is a local example in the proposed view. Preserve the 500 permanent word IDs.

## Open or regenerate

Use the private production archive for the linked Blender libraries, Lora type, approved recordings and the supplied score. Keep the paths together. The Git change holds the new authored source. Neither reference movie nor a previous scene is required for regeneration.

1. Open `filmwork/build/Direction-Chapter-03.blend` in Blender 4.3.2. The saved scene carries the approved standalone R8 audio for reference. The viewing study uses a separate continuous score test. Scrub the English exit at 2394, the average at 2600, the physical sail at 3940, the verb at 4200, the adjective at 4560, the borrowed ending at 4920 and 5210, the root at 5620 and the dictionary at 6780.
2. Run the commands below from the project folder. Use an isolated copy for rebuilding. They require Blender 4.3.2, Python with NumPy, FFmpeg, Bash and a C++17 compiler with OpenMP. Run the Blender jobs sequentially.

```bash
scene=filmwork/build/Direction-Chapter-03.blend
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P filmwork/generate.py
blender -b --factory-startup --disable-autoexec "$scene" -t 2 --python-exit-code 1 -P audit.py -- measured.json
bash render/run09.sh "$scene" film 938 966 "$PWD/language-exchange.mp4"
bash render/run09.sh "$scene" proof 2245 6850 "$PWD/approach-study.mp4"
python3 -B score.py reference.wav 4456
```

The `film` renderer evaluates each frame. The `proof` renderer evaluates every third pose and keeps the 30 fps timebase. Use `stills` and `native` to compare the emission renderer and Cycles at the same frame. Never ship the accelerated path without inspecting projection and thickness. Both read the evaluated Blender scene.

## Edit a relationship

The stable identity for the carried yacht is `Yacht | traveller`. The inherited English concept is `Tip | boat`. The thirteen boat positions are a different group. Their source survey, color, orientation and one suffix distance are in `filmwork/fleet.json`. The mean is computed in world space. The teaching displacement is illustrative. It makes no prediction about a trained tokenizer. The boat shaft through the tangent grid derives from the same profile with 193 deformable sections. The two uses of sail have different usage IDs at the same grammar base. Change the word map in `filmwork/word_paths.json`. The root and return use each native path in both directions. The nearby canoe and kayak projection has an explicit reversible scale in `bundles.py`.

The optical path and inherited exposure handoff live in `filmwork/journey.py`. Change the camera controls there. Keep the inherited connection sample and all quaternion signs continuous. Edit the bilingual pair in `filmwork/unit9-build/spec/orbit.json`. The revised spoken proposal and fifteen paired story beats are in `review/`. The source text for recording is `Unit-10-proposed.txt` only after approval. Keep labels and recording directions outside that file.

## Clock and limits

The approved cumulative master contributes 21,758 upstream frames. Chapter 3 begins at program frame 21,759. Chapter frame 2,395 starts the new performance at program frame 24,153 and zero-based program sample 38,643,200. Each frame spans 1,600 samples per channel. The comparison lead is 150 frames. Only that review range includes it before Unit 10. Restore the music under the last 32,640 R8 samples and resume at source sample 25,937,862. The work mix contains no new voice.

This is an editable checkpoint. Final voice timing, surgical edit invalidation, full release resolution and playback, final audio and release verification are open. No earlier unit or later lesson changes in this study.
