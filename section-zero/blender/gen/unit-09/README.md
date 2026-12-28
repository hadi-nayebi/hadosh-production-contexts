# Direction · Unit 9 · Language space

R2 is a 90-second visual review. A single 35 mm perspective camera continues the last held picture in Unit 8 R7. Blender 4.3.2, Cycles CPU, 1280 × 720 at 30 frames per second. The stereo mix contains 1,600 sample frames per picture at 48 kHz. Dialogue uses the existing timing guide. The eleven spoken cues use the locked v3 script. B085.1 is silent under the uninterrupted workshop music.

## Watch the idea

Start at the gold English tip. The short pale step to *boat* travels intact through the shared origin at frame 211. Its base reaches Spanish on frame 301. The comparison draws an enlarged copy of the same step between the two word tips. Both neighborhoods brighten together.

The camera swings around eight existing positions at different depths. Small instances of the preceding concept sphere identify the local word spaces. Spanish, French and Portuguese sit together, as do English, German and Dutch. The English and Spanish means provide the reference for each local displacement. The angles illustrate relationships chosen for the lesson. Distances in a trained model vary with the training data and representation.

During the silent five seconds, viewers can find the names before hearing the four new words. Follow the white idea at those tips. The label “Language space” remains on the coordinate grid throughout the naming cue.

One pair remains readable while the original page, clause, website and subtitles pass around it. The link joining English and Spanish moves as a unit because the difference between its two endpoints is held fixed. Extra evidence narrows the allowed motion. When two additional links close, the effect of a new constraint becomes visible across the group. The hinge motion illustrates how relationships constrain the solution.

The speech outline becomes a calculator. The gold return arrow starts at *boat*. Removing the English direction leaves the pale meaning step with its base at the origin. The calculator adds Spanish head to tail from this tip. The final word and sentence appear on arrival. The white resultant ends at the sum. While the paper occupies the side space, the same carrier transfers the idea into French. The boat example is an illustration for this film.

The camera returns to English. The last picture is in motion. The following sample, active tips, inherited physical positions and uninterrupted audio clock are exported in exit.json. Only the next unit owns the suffix.

## Visual checks on every revision

1. Play the muted picture at phone width. Check names at the tips, the “Language space” reveal and two readable clusters. Check depth by following the lower, farther tip across the camera move.
2. Follow a single relation from the page to the changing map. Require the actual endpoints to move, settle and remain associated with their names.
3. Pause at subtraction, at the isolated meaning, at addition and after arrival. Check that the answer appears only after the two direction operations. Reject an equation that changes text while the directions remain idle.
4. Check the last visible frame and the next optical sample against the previous handoff. Inspect the decoded join to the preceding unit, then listen with the timing guide. The guide is provisional.

## Edit the actual picture

Open filmwork/unit9-final/Picture-09-GEN.blend with the sibling folders intact. Use the camera view and rendered shading. The review mix is packed on the audio strip. For sound during playback, enable the sound device in Blender. The stage uses emissive materials and object colors, so solid viewport shading hides the illustrated look. The source includes a packed copy and a matched WAV for rebuilding.

Move to a B marker on the timeline. Each stage has its own named collection. Text remains live Blender type. Adjust a title, key or object locally and save a new version. To reproduce an edit from scratch, put the same change in the corresponding generator or JSON first. Rebuilding replaces the generated picture in that copy.

- The camera rail in filmwork/unit9-build/spec/camera.json sets the landing marks. The final section resolves the last English tip position in kit/space09.py. The camera keeps the inherited lens and its actual optical pose.
- kit/arrival09.py restores the evaluated R7 data from spec/entrance.json. All thirteen concept identifiers and the shared hub are retained. The old approval field belongs to the original export.
- kit/passage09.py controls the trip, the landing and the families. The carrier is Transfer • base. Its child Transfer • tip has the original three-dimensional offset. Edit the group layout in spec/map.json. The atlas09.py module samples the Unit 8 sphere with the original seed. The wire yacht comes from the four curves in sources/Yacht05.blend.
- kit/lectern09.py, kit/training09.py and kit/calculator09.py control the side material, flexible threads and calculator. The pairs array holds two language names, two illustrated readings, line widths and their physical hinge angles. The calculation record owns the arithmetic cue times. Edit the sentence examples in spec/examples.json. Each matching pair is independent of the voice text.
- The shared module build_unit.L0_render and the linked Concepts, grid and yacht libraries remain local. The source code checkpoint contains the unit-specific modules. The portable archive includes all library bytes needed for an offline rebuild.

## Reproduce and check

Use Python 3.12, Blender 4.3.2, NumPy, FFmpeg and ffprobe. Run in the extracted folder. Set BLENDER if needed. The default render uses eight CPU threads. Set THREADS for a different machine. Start with verification before altering the copy.

```sh
python3 verify.py --film /path/to/Direction-Unit-09-R2.mp4
python3 run.py audit
python3 run.py handoff
python3 run.py edit-test /path/to/new-test
python3 run.py render /path/to/new-stills 1 211 301 451 675 863 921 1361 1659 1938 2010 2201 2420 2700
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
