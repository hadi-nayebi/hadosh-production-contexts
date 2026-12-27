# Direction · Unit 6 into Unit 7

This private review links the complete Unit 6 R6 and Unit 7 scenes. Keep the two source folders together with the paired Blender file. A single stereo strip contains the two finished mixes. The scene strips read each unit’s camera picture. Only the paired strip provides the sound.

## Build a review

Use Blender 4.3.2, Python 3.10 or later with NumPy, and FFmpeg. Both executables must be on the command path. You can set the `BLENDER` environment variable to the Blender executable.

1. Unpack each private source archive in its own directory. The examples use `six` and `seven`. Each should contain `filmwork` and `audio-work` directly.
2. Place `pair67.py` alongside those two directories. Open a terminal there and run the first command. The second command checks an existing edit, including after moving the complete folder.

```sh
python3 pair67.py build six seven Direction-06-07.blend --render-join
python3 pair67.py check Direction-06-07.blend --render-join
```

Choose a fresh output name for each build. The script saves the paired file, reopens it and writes a matching `.checks.json` only after successful verification. The check command prints a report and leaves the project unchanged. Omit `--render-join` for a quicker check without the four test renders.

## Inspect the transition

Open the paired file and switch to the Video Editing workspace if needed. Unit 6 occupies frames 1 through 2,346. Unit 7 starts at frame 2,347, exactly 78.2 seconds into the review. For R2, frame 4,906 is the final picture. The two colored strips sit on channel 2. The packed soundtrack sits on channel 1. Camera scenes can render slowly during interactive playback. Use the paired review movie for real-time viewing.

All scene paths are relative to the paired file. To make a new revision, work in copies of the unit folders, rebuild the changed standalone scene or mix and build a fresh pair. The checks detect changes to linked scene hashes and to the packed soundtrack. Moving the paired file alone will break the links.

## What the checks measure

The script checks the Unit 6 R6 picture and AAC identities, pinned shared assets, both scene ranges, the relative links and the twelve house transforms at the cut. It compares the camera, lens, grid, map, tips and drawings with the Unit 6 exit record. With `--render-join`, it renders both boundary pictures on the paired timeline and opens each original independently for the corresponding control render. It compares RGB values at 1280 × 720 with dither disabled for this test.

The first 3,753,600 stereo sample frames are decoded from the approved Unit 6 AAC mix. Unit 7 follows immediately with the supplied 48 kHz stereo WAV. R2 contributes 4,096,000 stereo sample frames. Verification compares the entire 7,849,600-frame packed mix and a fresh Blender PCM mixdown against the input audio. Blender can append a silent block to its temporary test export. The check measures that block separately and excludes it from the review.
