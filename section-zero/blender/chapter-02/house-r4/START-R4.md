# From houseboat to wood

**Chapter 2 • R4 • Private review excerpt • 2 min 08.2 s**

Extract this Scene archive into a new folder. Open **rev/Chapter-2.blend** in Blender 4.3.2. Keep the directory structure. The review starts at chapter frame 4,261 and ends on frame 8,106. The sound strip covers precisely this range. The opening camera is the same object used for the journey back to the fleet. Original chapter material beyond this range remains in the file for editing. The new passage adds 636 frames. A full chapter master would need to carry this change through the later narration and music.

The MP4 is the reference for color and playback. Use Numpad 0 to see the camera in the scene. For a simpler working view run `blender rev/Chapter-2.blend -P r3/open_camera.py`. The viewport is useful for positioning and timing. The supplied projection renderer reproduces the chapter’s illustrated surfaces and linework.

## What to review

Start at 00:19 for the reversal, 00:43 for the matched houses, 00:55 for the wall samples, 01:19 for the first cluster and 01:39 for the question about the canoe. The last twenty seconds carry the idea back to patrol, sport and transport.

Read **rev/Spoken.txt** for narration alone. **rev/Review.md** explains the staging and the limits of the example. **rev/cues4.json** gives the exact words and chapter times. Subtract 142 seconds for player times. Frame numbers start at one.

The twelve homes retain their original identities. The three recorded measurements in the material view are illustrative. The final orientation is calibrated to the existing outgoing steps. The map can demonstrate how to estimate a direction and motivate a test. No learned model was measured.

## Reproduce the review

For playback and normal scene edits this archive is enough. For the earlier scene and the scripts that build the revision, extract the Build archive beside it.

From the extraction root run the following in a clean working copy. The renderer uses Python with NumPy, Blender 4.3.2, GNU C++17 with OpenMP, libfftw3f.so.3 and FFmpeg with libx264. The movie check also uses Pillow. Linux x86-64 was used for review. It runs five workers by default. Work in a fresh folder for any revision so that an earlier frame cache cannot be reused.

```sh
sha256sum -c SHA256-Scene-R4.txt
python r4data.py
blender -b -t 1 --factory-startup --disable-autoexec rev/Chapter-2.blend --python-exit-code 1 -P geometry4.py
bash render4.sh
python inspect_movie4.py
```

The scripts evaluate one camera on one timeline, distributing native frame ranges across workers. They check complete ordered frame coverage before encoding one uninterrupted lossless sound source to AAC. The review contact sheet takes one decoded frame per cue. The geometry and movie receipts in **rev/qa** describe the shipped version. The visual and audio masters are separate until final encoding.

The private voice, reference art and music are for this production. Keep the editable material private.
