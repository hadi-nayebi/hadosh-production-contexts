# Direction · Inside the word sphere

This review follows the boat direction for 97 seconds, then tests the branching map for 18 seconds. The guide voice is temporary. The review stops at the straight reference so the map can be judged before the full explanation of the local origins and the final word symbol.

## Open it in Blender 4.3.2

Extract the complete production archive. Open `filmwork/unit10-final/Picture-10-GEN.blend` to scrub the study with audio. The first 2,910 frames carry the original approach and ride. Frame 2911 starts the new widening. For a direct look at the shared trunk of boat and house, jump to frame 3169. Frame 3277 shows the entire sphere, and 3408 compares the highlighted path with the straight reference. Use F12 for the intended light and color.

Open `filmwork/Word-Sphere.blend` to inspect the reusable object without a shot, camera or animation. Its **Word Sphere** collection can be appended to another file. The collection has one common origin, nine grammar groups, native curves and editable word tips. Use Blender's Outliner to search for a word. The geometry is embedded along with a copy of its reference data. The independent object uses local +X as the boat direction. The camera study places it in the inherited coordinate frame. The archive includes the fonts and original linked geometry used in the motion view.

The code branch contains the generator and checks. The private production archive supplies the editable Blender scenes, source recordings, vocabulary, linked files, timing and verification records. Keep the whole structure when moving the project.

## Where to look

- `Guide.md` separates speech from choreography. The standalone transcript and optional subtitles in `filmwork/audio/guide/` follow just this 115-second cut.
- `Word-Directory.csv` lists the 500 spellings, primary usage, path, selected unit bearing and alternate examples. Its three numbers locate a tip in this display.
- `filmwork/unit10-build/spec/words.json` contains the source inventory, grammatical tags, alternate readings, lesson forms and later phrase lookups. The two made-up examples and the bound suffix are separate from the 500 tips.
- `sphere.json` in that directory fixes the node IDs, links and positions. `coordinates.json` describes the underlying illustrative directions. One normalized sparse vector per word uses one coordinate per physical branch. The weight of an edge is the square root of its share of radial distance. This makes the inner product of two word directions equal their shared fraction of the radius.
- The primary route goes through nouns, idea and invention. An additional local landmark keeps the magnified boat neighborhood continuous with the ride. It lies on the shared path of the boat examples. The word **house** leaves that path at invention. The word **idea** and the family called **idea** have independent IDs.
- These positions are a teaching construction. They encode the chosen relationships. They are not measured embeddings. The number of words, the number of possible branch coordinates and the illustrative dimension count in the lesson are separate quantities.

## Reuse or change one selection

Inside Blender, with the independent file open, point `kit` to the extracted `filmwork/kit` directory. This example gives the two words one shared highlight up to their separation. Save experiments to a new file.

```python
import bpy, sys
from pathlib import Path
kit = Path(bpy.data.filepath).resolve().parent / 'kit'
sys.path.insert(0, str(kit))
import word_sphere as ws
rig = ws.WordSphere.from_root(bpy.data.objects['Word Sphere | Common origin'])
print(rig.route('boat'))
print(rig.direction('house'))
rig.highlight(['boat', 'house'], start_frame=1, finish_frame=72, hide_frame=108)
```

Use `rig.route` for a physical trace including neighborhood waypoints. Use `ws.route` for the semantic family path. The source data retains repetitions and order in a phrase. Use `word_coordinates.select` to return ordered occurrences alongside the deduplicated set of branches to illuminate. Simple geometric addition cannot resolve grammatical order or the different senses of a word.

## Rebuild and check

Use a copy of the extracted project with Blender 4.3.2, Python 3.12, NumPy, FFmpeg and ffprobe available. The checks read the package in front of you. The builder replaces the generated file in the working copy.

```sh
python3 verify_package.py
python3 checks/test_word_sphere.py
python3 filmwork/kit/word_coordinates.py
blender -b --factory-startup --disable-autoexec filmwork/Word-Sphere.blend --python-exit-code 1 -P checks/asset.py
python3 run_study.py audit
python3 run_study.py edit-test trial
python3 run_study.py render stills 1 1051 2458 2629 2910 2911 3169 3277 3408 3450
```

The study uses the same optical reference, 35 mm camera, linked geometry and lettering as the ride. The production renderer uses 30 fps at 1280 × 720, three Cycles samples and eight for the first eight pictures. Set SAMPLES to 3 when matching those checks. Use an empty output directory after any edits.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P filmwork/build_asset.py
python3 run_study.py build
python3 run_study.py audit
python3 batch_study.py new-frames 1 1050
python3 batch_study.py new-frames 1051 2910
python3 batch_study.py new-frames 2911 3450
python3 assemble_study.py new-frames new-review
```

Use the matching Unit 9 R1 preview and its restored 12-second score bridge as optional third and fourth inputs to the assembler. A changed exit requires new registration and a fresh music check. No upstream file changes during assembly.
