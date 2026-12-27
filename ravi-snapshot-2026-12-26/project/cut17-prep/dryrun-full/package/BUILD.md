# Build and verify a Direction edition

For ordinary viewing and editing, use [README.md](README.md). The steps below are for the person preparing a new cut. The commands work offline on Linux with the tools listed in the README. They never upload, merge or change permissions.

## Register a scene once

1. Make new working copies of the public project and the private production folder. Extract the private Source.zip under its own folder so Source/render.py exists. Keep the old cut intact.
2. In the public working copy, extend the units array in production.json. Each row identifies the public scene, the private basename without extension, the title on each existing timeline, the frame and cue counts, the chapter and the renderer. Use native and an empty script for a Blender camera, or export with a relative worker script that takes CLIP, SLOTS and FILM_FPS. A new latest private scene uses the suffix -Cut-NN. Keep the film and timeline names in sync with the edition.
3. Add the actual scene, audio, local cues and word timing. Provide the finished stereo FLAC segments in order with their lengths in frames. Each frame spans 1,600 stereo sample frames. Keep the corresponding owner inputs and selected recordings private. Add the new chapter text and any extra chapter markers. Refresh the guides, transcript, optional captions, standalone MP4, master MP4, render report and film and decoded stereo hashes from this edition.
4. Run `python3 deliver.py --owner ../owner --sync` to copy the manifest and shared reader into the private Source folder before building. Rebuild both timelines in the working copies with assemble_picture.py and Tools/timeline.py. Their module documentation gives the Blender commands. Keep the completed timeline under the name in production.json.

## Package and test

Run from the public workspace, with the separate owner workspace at ../owner. Keep previews and build logs outside either workspace. The following commands write only to those working copies.

```sh
python3 deliver.py --owner ../owner --prepare
```

Review new public files first. Supply one `--include path/to/file` for each new public file. The command excludes compiler caches and will stop if it encounters an unreviewed file. It builds the private Source.zip and the separate viewer ZIP, reopens a clean copy, checks the matching MP4 and stereo track, tests joins, renders a temporary extra slot, checks all owner scenes and compares every decoded frame. Only a successful exit qualifies this working copy for the next step.

## Pin the exact edition

Use the public project alone as the root of the audience commit. Include SHA256SUMS and its listed files with regular 100644 modes. Read the full commit ID and its root tree ID from GitHub. Use those values below. The script compares the actual tree with the supplied ID and generates the pinned description, download link and chapters. It requires the original verified working copies.

```sh
python3 deliver.py --owner ../owner --seal --revision "$COMMIT" --tree "$TREE"
```

After transfer, download both deliveries to new folders and extract Source.zip. Run this from the downloaded viewer project.

```sh
python3 deliver.py --owner ../owner --check --revision "$COMMIT" --tree "$TREE"
```

A passing check validates the local contents. Confirm the repository is public and check the audience link separately. An offline tool cannot establish online access. Keep isolated recordings and production notes with the owner. Never put the owner's folder in the public description.
