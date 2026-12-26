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
