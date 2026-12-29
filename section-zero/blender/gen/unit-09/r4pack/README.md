# Direction • Unit 9 R4 • Language space

Private editable review for Hadosh Academy. Open `filmwork/unit9-final/Picture-09-GEN.blend` in Blender 4.3.2. Keep this folder intact. The camera, linked grid, concepts, yacht, local fonts and packed stereo mix belong to one 2,700-frame scene. The current sound and picture last 90 seconds. One picture at 30 fps uses 1,600 stereo samples at 48 kHz.

## Check a delivery

Extract the Blender ZIP into a new empty directory. Place the videos and optional extracted cache **outside** this directory. Run from the extracted scene directory. Use Python 3.12, NumPy, Pillow, Blender 4.3.2, FFmpeg and ffprobe with libx264. The production host used FFmpeg 7.1.6. Set BLENDER to the executable path if needed. Commands are local and require no synthesis, network services or raw voice reference.

```bash
python3 -B verify.py
python3 -B verify.py --film ../Direction-Unit-09-R4.mp4
python3 -B verify.py --film ../Direction-Units-01-09-R4-Review.mp4
python3 -B run.py audit
python3 -B run.py handoff
python3 -B filmwork/audio/remix.py
python3 -B filmwork/audio/mix09.py --verify --film ../Direction-Unit-09-R4.mp4
```

Each film check verifies the complete file identity, clock, every video timestamp, audio packet identity against R3 and a full decode. Pass the optional full master with another `--film` flag if listed in `checks/receipt.json`. For the separate frozen cache use `python3 -B verify.py --cache ../cache` after extracting that ZIP directly into an empty sibling directory called cache. The cache contains the exact selected render intervals. Do not add newly rendered images there.

Run `python3 -B verify.py --rebuild` to generate the scene from its individual sources in an empty temporary directory. This test excludes the existing finished scene, prior movies and frame cache. It checks the rebuilt scene, renders the poses in `checks/rebuild.json` and compares their RGB values. It samples the reconstruction. It does not promise byte-identical Blender containers or a full rerender of all 2,700 poses. Toolchain and CPU differences can affect individual pixels.

## Make a local edit

Make a separate work copy. Store any direct Blender edits under another name before building. The builder overwrites the generated scene. Keep authored changes in the source modules or JSON controls and retain the original delivery for reversal.

- The language directions and example groups live in `filmwork/unit9-build/spec/map.json`. The common sphere, word banks, fading groups and shared-word directions live in `filmwork/kit/atlas09.py`. These are designed teaching examples. The spacing does not measure the similarity of particular languages.
- The arrival, language reveals and same yacht use `arrival09.py`, `passage09.py` and `traveller09.py` in the kit. The same pale step represents the boat meaning through a language change.
- The paired sentences and timings live in `filmwork/unit9-build/spec/examples.json`. The example paths and moving anchors are in `filmwork/kit/training09.py`. Matched examples illustrate how translation evidence constrains directions. Avoid implying that the two languages become identical.
- Edit camera control points in `filmwork/unit9-build/spec/camera.json` and inspect the interpolation in `filmwork/kit/rail09.py`. Check the earlier and later visits to the same map. `calculator09.py` carries the word calculation. `clock09.py` retimes authored movement to the measured audio.
- The approved words, measured timing and render marks remain together in the spec directory. The separate sound directory contains the individual takes, dialogue, score excerpt and mix. B085.1 is an intentional silence. Keep this review and its recordings private.

### Check the spatial explanation

Run `blender -b --factory-startup --disable-autoexec filmwork/unit9-final/Picture-09-GEN.blend --python-exit-code 1 -P test_languages09.py` in the original extracted directory. The test evaluates the actual arrow tips, the rendered curve geometry, the positions of the sentence lines and the changing membership of all eight groups.

The map is a teaching example. A group contains 45 word directions in five independently animated banks. The two white examples sit between their respective clusters. The legend refers to shared spelling and sense in this example. The English and Spanish directions keep their established identity. For each translation, the brighter example directions move toward one another while the inherited language rig has less room to move. The layout makes no claim about measured distances or which regions exist in an actual trained model.

Run these commands only on the work copy. Even a timing-preserving change requires a new review and matching receipts.

```bash
export SIZE=100 SAMPLES=4 GLOW=1 THREADS=4
python3 -B run.py build
python3 -B run.py audit
python3 -B run.py export
python3 -B run.py handoff
python3 -B run.py edit-test ../local-edit-test
python3 -B run.py render ../selected-poses 1 631 901 1361 1659 2420 2700
```

For a new full standalone from Blender, choose an unused destination with sufficient storage for the complete image sequence. This full render is independent of the earlier films. It may differ from the historical delivery encode.

```bash
python3 -B run.py render ../all-poses 1:2700
python3 -B run.py encode ../all-poses ../review-new.mp4
```

## Repeat the specific R4 assembly

The R4 delivery uses existing R3 footage outside the changed intervals. Each replacement reel contains 135 pictures. The assembler also checks the surrounding compression boundaries for the two through-nine encodes. All movies retain their corresponding R3 sound. `checks/assembly.json` identifies the precise changed intervals, earlier video pins, per-movie protected packet counts and encoding windows. `source09.json` records the production source revision separately from the packaged verification and assembly tools. The older assemble09 module supplies shared media utilities for run.py. Use assemble_r4.py for R4.

Use the R3 standalone at `../prior/out/Direction-Unit-09-R3.mp4` and the R3 phone review at `../prior/phone/Direction-Units-01-09-R3-Review.mp4`. For the optional full master, also supply `../prior/out/Direction-Units-01-09-R3.mp4` and add `--master`. These earlier movies are external assembly inputs only. Use the original, verified standalone in the source folder's sibling directory for the next unit.

```bash
ranges=$(python3 -B -c 'import json; q=json.load(open("checks/assembly.json")); print(",".join(f"{a}:{b}" for a,b in q["replacement_intervals_1based"]))')
python3 -B verify.py --cache ../cache
python3 -B assemble_r4.py ../cache . ../replay --prod ../prior --ranges "$ranges"
```

To regenerate a range from the original editable R4 scene instead of using the separately supplied cache, repeat `python3 -B batch09.py ../new-cache FIRST LAST` for each listed range, replacing FIRST and LAST with the actual one-based inclusive numbers. Use the exact settings in `checks/render-inputs.json` and verify the new run before delivery. A different edit needs a fresh analysis of all affected spans. The frozen cache and its pins apply only to this exact build.

## Continue into Unit 10

Use the R4 **standalone** movie for the incoming motion study. Its final 150 frames are 2,551–2,700 inclusive. The study includes them once for review. Append only the new Unit 10 pictures to the through-nine master. Unit 9 starts at joined frame 22,107. Unit 10 starts at 24,807. Keep the 35 mm camera moving along the English approach, following the same yacht. The Unit 10 session owns the straight-on alignment and the suffix lesson.

For the Unit 10 replacement-input check, use the standalone SHA-256 from `checks/receipt.json`, `filmwork/unit9-build/spec/camera.json`, `filmwork/unit9-build/spec/timing.json` and `exit.json` together. This export carries the last three poses, the following pose, velocity, 13 active endpoints, meaning step and the next 48 kHz score sample, 26,427,462. The standalone includes a tail fade. Preserve each review version separately and bridge the original score across the join in the final mix. Verify movement and sound in the actual combined movie.

Use the saved `unit10_intake` block for the replacement arguments expected by the Unit 10 score and review tools. Resolve its relative paths from this directory, even if the next build runs elsewhere. The default prior in Unit 10's earlier survey points to R2.

```bash
python3 -B -c 'import json; print(json.dumps(json.load(open("checks/receipt.json"))["unit10_intake"],indent=2))'
```
