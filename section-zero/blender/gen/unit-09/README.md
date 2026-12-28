# Direction · Unit 9 · Language space

R1 is a 90-second visual review. A single 35 mm perspective camera continues the last held picture in Unit 8 R7. Blender 4.3.2, Cycles CPU, 1280 × 720 at 30 frames per second. The stereo mix contains 1,600 sample frames per picture at 48 kHz. Dialogue uses the existing timing guide. The eleven spoken cues use the locked v3 script. B085.1 is silent under the uninterrupted workshop music.

## Watch the idea

Start at the gold English tip. The short pale step to *boat* travels intact through the shared origin at frame 211. Its base reaches Spanish on frame 301. Only after arrival does a dotted comparison join the two ideas. These are illustrative directions in a simplified teaching model.

The map opens for five seconds without narration. Six language examples reveal the same step. The other lines form unequal groups at separate depths. The camera eases left to make space for the paired sentences. Colored spans show the range of possible directions while a single constraint is active. Several ranges narrow together as the connecting threads tighten.

The speech outline becomes a calculator around the working map. The original yacht remains in the calculation as “The boat sails.” changes to “El barco navega.” A paper reference turns into the clear space at the side. The camera returns to the original English neighborhood and the thirteen directions resolve. The final camera remains in motion. The next unit owns the suffix discovery.

## Edit the actual picture

Open filmwork/unit9-final/Picture-09-GEN.blend with the sibling folders intact. Use the camera view and rendered shading. The review mix is packed on the audio strip. For sound during playback, enable the sound device in Blender. The stage uses emissive materials and object colors, so solid viewport shading hides the illustrated look. The source includes a packed copy and a matched WAV for rebuilding.

Move to a B marker on the timeline. Each stage has its own named collection. Text remains live Blender type. Adjust a title, key or object locally and save a new version. To reproduce an edit from scratch, put the same change in the corresponding generator or JSON first. Rebuilding replaces the generated picture in that copy.

- The camera rail in filmwork/unit9-build/spec/camera.json sets the landing marks. The final section resolves the last English tip position in kit/space09.py. The camera keeps the inherited lens and its actual optical pose.
- kit/arrival09.py restores the evaluated R7 data from spec/entrance.json. All thirteen concept identifiers and the shared hub are retained. The old approval field belongs to the original export.
- kit/passage09.py controls the trip, the landing and the families. The carrier is Transfer • base. Its child Transfer • tip has the original three-dimensional offset. Edit the group layout in spec/map.json. The wire yacht comes from the four curves in sources/Yacht05.blend.
- kit/lectern09.py, kit/training09.py and kit/calculator09.py control the side material, flexible threads and calculator. Edit the sentence examples in spec/examples.json. Each matching pair is independent of the voice text.
- The shared module build_unit.L0_render and the linked Concepts, grid and yacht libraries remain local. The source code checkpoint contains the unit-specific modules. The portable archive includes all library bytes needed for an offline rebuild.

## Reproduce and check

Use Python 3.12, Blender 4.3.2, NumPy, FFmpeg and ffprobe. Run in the extracted folder. Set BLENDER if needed. The default render uses eight CPU threads. Set THREADS for a different machine. Start with verification before altering the copy.

```sh
python3 verify.py --film /path/to/Direction-Unit-09-R1.mp4
python3 run.py audit
python3 run.py handoff
python3 run.py edit-test /path/to/new-test
python3 run.py render /path/to/new-stills 1 211 301 863 1411 1958 2700
```

To rebuild in a working copy, use a new empty output directory for each revision. Rendering writes checked intervals to control peak storage. The intervals contain consecutive Cycles frames and concatenate without a visual transition. The first eight pictures use eight samples to ease away from the inherited still. The remainder use four samples for this review.

```sh
python3 run.py build
python3 run.py export
python3 batch09.py /path/to/new-intervals 1 2700
python3 assemble09.py /path/to/new-intervals /path/to/new-output
```

The two helpers run.py render and run.py encode also support a full PNG sequence when disk space permits. Its alternate encoder preset produces different file bytes. A newly generated blend can have different serialization. Compare its geometry and visible poses before replacing any approved material.

The optional SRT is separate. The word guide is estimated. The receipt identifies the actual review cut. Rechecks belong to the exact movie and scene in this package.
