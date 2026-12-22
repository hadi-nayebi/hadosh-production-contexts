# Direction • Inside the computer

This Blender unit runs from B049 through B056. The amber point continues the incoming 35 mm camera move. Twelve pins lift from the first photograph. Speed separates the directions, and the cutter completes the thirteen-point set from the second photograph. The camera follows the shafts back to the distant origin. A temporary local projection shows the alternative curved drawing. The highlighted arrow ends at the arithmetic mean of the thirteen fixed 3D tips.

The long axis is a visual projection of an additional coordinate. A drawing seen from its side makes the common component visible. A camera looking along that component returns to the second photograph. The diagram does not claim four orthogonal directions fit in a three-dimensional room.

## Edit a moment

Open the supplied Unit 5 project in Blender 4.3.2. Time is local at 30 frames per second. The first frame is master 10,126. Use the marker names or the internal START HERE text to locate words. Edit a named object in the Dope Sheet. Keep a separate working copy. An isolated change needs guard keys on the adjacent frames. The sound edition carries a score and separate speech strips in the Video Sequencer.

| Local frames | Cue | Objects to inspect |
|---|---|---|
| 1–342 | B049 and silent lift | Camera, Memory 01, Tag, Pin |
| 343–802 | B050–B051 | Axis, Lift, individual vessel shafts |
| 803–1365 | B052 and pullback | Photograph boundary, Distant, survey planes |
| 1366–1977 | B053 and curved alternative | Common run, Arc, Local |
| 1978–2218 | B054 | Memory 01 on the tray |
| 2219–2660 | B055, shared direction | Mean, Blueprint, Keystone |
| 2661–2950 | B055, word study | Root, Ending, Name, Pointer |
| 2951–3203 | B056 | Local, Memory 02, Tag |

The project uses the same separation of Blender geometry and the review renderer as the opening. Native Cycles changes the lighting, bloom, alpha and edge treatment. Use the included CPU renderer for matching replacements. See [light/README.md](light/README.md). Each scene object remains individually editable. A new render reads the saved Blender camera, mesh geometry, typography, color and opacity.

## Rebuild or render

The portable production kit supplies the assets and the two timing files. Keep the separate audio sources in the kit. This source directory by itself is insufficient to reproduce the movie. Use Linux, Blender 4.3.2, Python 3.11 or later, NumPy, FFmpeg and ffprobe 7.1, g++ and the zlib development headers. Run from the source directory. Output paths must be writable. The following creates a new silent project and renders it.

```sh
OUT=build blender --factory-startup -b -t 2 --python-exit-code 1 -P build.py
python3 check_map.py build
blender --factory-startup -b -t 2 -Y build/Direction-05.blend --python-exit-code 1 -P test_edit.py
python3 film.py build/Direction-05.blend
```

For a hand edit, skip the rebuild and point film.py at the edited copy in its own directory. A complete render creates eight numbered blocks next to the scene. To replace only the origin demonstration, run `python3 film.py build/Direction-05.blend 3` in a directory with a matching set of blocks. Missing blocks render automatically. Rebuild the entire set when editing a shared camera or material. The renderer defaults to four workers. Set WORKERS=1 for a smaller machine.

Recreate the stereo 24-bit mix and the packed scene from the matching stems in the kit. Use fresh output names. The optional assembly requires the original opening movie and verifies its checksum, every decoded frame and its audio before moving either export to the output folder.

```sh
python3 stems/rebuild_mix.py build/Unit5.wav
SAVED=build/Direction-Unit-05.blend blender -b -t 2 -Y build/Direction-05.blend --python-exit-code 1 -P pack_sound.py
python3 assemble.py build/picture.mp4 build/Unit5.wav build/exports --opening /path/to/Direction-Opening-R4.mp4
python3 seek_test.py build/exports
```

## Verification and credits

The geometry checks cover both photographic registrations, text clearance, the return of the local marker and the visibility of the average. The edit test changes a single frame of the word boatness in memory, compares its two neighbors, restores the original action and verifies the on-disk project is unchanged.

Section Zero by Hadi Nayebi / Hadosh Academy. Adapted from the [Direction workshop](../opening/README.md) and its original teaching material under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The source kit includes the font licenses. Workshop Serif Bold is a renamed adaptation of Fraunces Bold with overlapping contours combined for Blender. The optional outline.py regeneration uses fontTools and skia-pathops. Audio remains in the separate production kit.
