# Direction · Approved opening

Units 1 and 2 were approved on December 25, 2026. Their combined duration is 136.8 seconds at 30 fps. Unit 1 was reviewed at final quality. Unit 2 was approved from the GEN preview. Its full render remains queued.

Use [opening.json](opening.json) to match the two scenes, their libraries, frame ranges and approved picture files. At the join, Unit 1 ends on frame 1356 and Unit 2 starts on frame 1357. Match the actual preview digest before using a file in a new assembly. The earlier movie named `Units-01-02-GEN.mp4` contains an older Unit 2.

## Source files

- [Unit 1 inputs](unit1-build/spec/) and [Unit 2 inputs](unit2-build/spec/) retain the original JSON files, including the reference paths recorded on the production machine.
- [Shared scene builder](kit/build_unit.py) and the supporting production modules are preserved from the same snapshot. The older six-unit timeline in the parent directory is a separate historical edit.
- Blender libraries, fonts, recordings and movies are stored separately. This source transfer contains no rendered frames or isolated voice files.

## Reopening the film

Use Blender 4.3.2. Restore the scene and library paths recorded in the manifest in a working copy. Unit 1 uses audio strips. Unit 2 uses an external mix. The manifest lists the approved local start frames for Unit 2 after the pauses were adjusted. Applying those offsets twice will shift the narration.

Keep a copy of the approved files untouched. Check the nested workshop link, font paths and audio paths when relocating the project. Compare picture, narration and the join with the approved movies before replacing any source. The scene digests identify the original files. They do not certify that a fresh render matches the approvals.

## Timed two-unit draft

The [render and review package](draft/) uses the unchanged GEN scene files with relocated library links in three separate working copies. The editor master joins the two camera strips with the approved stereo mix. Individual Unit 1 recordings remain external. The timed draft uses 1,368 fresh Cycles pictures and 4,104 playback frames. [The benchmark](draft/benchmark.json) separates render time from assembly and review. [The review moments](draft/moments.csv) apply only to the marked copy.

The working archive `Direction-01-02-Blender.zip` is stored separately with the films. Its SHA-256 is `7dc9b4679737b77c50ff1c3974e72fb97ea8475ed2dcdb32ea50a1c923ad3be7`. Verify the extracted media against [assets.sha256](draft/assets.sha256) before using it for a new run.

## What to open

Extract the whole archive together. In Blender 4.3.2, open `opening/Direction-Opening.blend` for the edit. It holds two linked camera strips and one joined stereo strip. For a short test, set Start to 1355 and End to 1359 in Output Properties. Choose Render → Render Animation. The output goes under `opening/exports/`. Restore 1 through 4104 for the complete film. The master is configured for 1280 × 720 at 30 fps. The [fast draft](draft/) follows the lower-resolution recipe.

The 31 files in the archive include 15 working files under `opening/`, three original libraries under `originals/`, and 13 scripts, records and support files at the top level. Of the 12 Blender files in the archive, eight participate in the opening. Those eight are the master, two units, two prop libraries, the workshop, the dictionary and the desk words. The grid is available for later units. The three original libraries are backups.

## Where edits belong

Open a working copy of `unit1-final/Atelier-Ravi-GEN.blend` or `unit2-build/Picture-02-GEN.blend` under `opening/` to try a local visual change. Reopen the master to see it in context. For a lasting production edit, record the change in the appropriate unit specification or library and check a regenerated scene before replacing a working copy. A new build can overwrite a change made only inside a generated file.

For example, the first Unit 2 camera move uses the dolly controls in [camera.json](unit2-build/spec/camera.json). A change to that move belongs to Unit 2. A change to the workshop itself can affect both units. Inspect both sides of the join after either change. The archive supports rendering the prepared scenes. Regenerating the scenes from source requires the [builder](kit/build_unit.py), the unit specs and their underlying dependencies. For separate narration or score edits restore the corresponding recordings and use the retimed starts in [opening.json](opening.json).

## Review motion at playback speed

Watch the clean sequence at normal speed at its intended viewing size before making a marker. A frame-level overlap is a candidate for inspection. Flag it only if the viewer loses a word, a relationship, the path of an object or another meaningful part of the explanation. Judge how much is obscured, for how long, what the viewer needs at that instant and whether the motion is intentional. Check a brief event at the source cadence when a held draft frame makes it look worse. A single distracting flash can still matter.

The four coordinates in [moments.csv](draft/moments.csv) reproduce a historical review. Those moments were accepted in motion and need no correction. Do not carry those coordinates into new edits. The check script verifies export and circle timing. It does not detect overlaps or assess their importance.
