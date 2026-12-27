# Direction • Inside the computer

This Blender unit in Cut 10 runs from B049 through B056. The amber point continues the incoming 35 mm camera move. Twelve pins lift from the first photograph. Speed separates the directions, and the cutter completes the thirteen-point set from the second photograph. The camera follows the shafts back to the distant origin. A temporary local projection shows the alternative curved drawing. The highlighted arrow ends at the arithmetic mean of the thirteen fixed 3D tips.

The long axis is a visual projection of an additional coordinate. A drawing seen from its side makes the common component visible. A camera looking along that component recovers the pattern of the second photograph using only the live arrows. The diagram does not claim four orthogonal directions fit in a three-dimensional room.

## Check the narration against the movement

Run these checks on both the authored scene and the encoded picture. Scrub every exposure from first to last visible frame. Watch the spoken comparisons with sound at normal speed and at a phone width. Technical checks alone cannot establish whether someone understands the lesson.

| Spoken cue | Required visible state |
|---|---|
| Remember this photograph | One centered amber point grows into the first inset print. Show both perforated rails. The arrows visibly leave it during the pause. |
| Then we gave speed its own axis | Use thin dashed lines with no arrowheads for coordinates. Keep the three labels clear of moving tips. |
| Here, each boat sits at the tip | The descent is complete. The second print sits under the same thirteen endpoints from 17.93 to 23.50 seconds. It has 124 frames at full contrast. Each print appears once. Keep every later reference in live geometry. |
| Look closer, keep the tips | Only the original thirteen arrows and their shared origin are present. No guide shaft, survey graphics or frame. Hold the tips on “keep”. |
| Much, much farther away | Let the eye discover the distance over the two emphases. The full side composition settles on “away”. A late marker on an already compressed bundle fails this test. |
| As straight lines from the distant origin | Keep the amber junction visible as the camera approaches from 51.67 to 54.46 seconds. |
| Or bend them at the local origin | Hold the lens still. The shared shaft reaches the original workshop zero. Seven arrows turn back and six continue forward, with all thirteen tips fixed. Light follows the shaft for the shared coordinate, then the local branches for the differences. |
| From here, they point almost the same way | Restore the straight paths. Thirteen wire models move right in two rows during the approach to the word “boatness”. Slow the rows as the mean grows and keep hulls out of its path. |
| Average and boatness | Trace the mean in gold on “what makes a boat a boat”. Reveal the name on “boatness”. Add the ending to kind and dark on the spoken examples, then underline boat. On “understood”, warm the entire word once. Let it recede before the camera turns. |
| Now look back | Traverse the same path in reverse. Keep the mean fully opaque. The screen distance from the common origin to the arithmetic mean of the tips falls to zero. Recover the original front view without a second bend, image or marker swap. |

## The bend

The camera reaches the close view at 54.46 seconds. The junction reaches the local origin at 56.27. The camera pulls back as the rays straighten, starting at 61.50 and reaching the wide view at 65.90. See [the motion keys](motion-plan.json) for the exact trajectory.

At each virtual corner J take the same trim distance d on the incoming and outgoing rays. For unit directions u and v with turn angle θ, the tangent points are J − du and J + dv. One circle of radius d cot(θ/2) connects them. The visible line uses 32 equal-angle chords for that arc followed by the straight segment to the fixed tip. The local branch is tangent to the original ray. Its extension passes through the workshop zero. This is a construction for visualizing components of a vector. The vector itself is straight.

Check the signed turn in both the world and the projected image. The test measures the speed of each turn and the spread of the tails during separation. The fleet test checks every visible hull, clearance from the diagram, and the distance between neighbors. Timing limits here are editing choices for these shots.

## Edit a moment

Open the supplied Unit 5 project in Blender 4.3.2. Time is local at 30 frames per second. The first frame is master 10,126. Use the marker names or the internal START HERE text to locate words. Edit a named object in the Dope Sheet. Keep a separate working copy. An isolated change needs guard keys on the adjacent frames. The sound edition carries a score and separate speech strips in the Video Sequencer.

| Local frames | Cue | Objects to inspect |
|---|---|---|
| 1–342 | B049 and silent lift | Camera, Memory 01, Pin |
| 343–802 | B050–B051 | Axis, Lift, Memory 02, vessel shafts |
| 803–1365 | B052 and pullback | Distant, camera, 13 shafts |
| 1366–1977 | B053 and curved alternative | Common run, Arc, Local |
| 1978–2218 | B054 | Wire boat, shared shafts |
| 2219–2431 | B055, shared direction | Mean, Wire boat |
| 2432–2822 | B055, word study | Keystone, Root, Ending, Name |
| 2823–3075 | B056 | Camera, Mean, Distant |

The project uses the same separation of Blender geometry and the review renderer as the opening. Native Cycles changes the lighting, bloom, alpha and edge treatment. Use the included CPU renderer for matching replacements. See [light/README.md](light/README.md). Each scene object remains individually editable. A new render reads the saved Blender camera, mesh geometry, typography, color and opacity.

## Rebuild or render

This directory contains the pictures, fonts, motion plan, clock and guide. The prebuilt scene references two libraries in actions/. The build below creates a standalone scene with local actions. The optional sound steps need separate recordings. Use Linux, Blender 4.3.2, Python 3.11 or later, NumPy, FFmpeg and ffprobe 7.1, g++ and the zlib development headers. Run from the source directory. Output paths must be writable. The following creates a new silent project and renders it.

```sh
OUT=build blender --factory-startup -b -t 2 --python-exit-code 1 -P build.py
python3 check_map.py build
blender --factory-startup -b -t 2 -Y build/Direction-05.blend --python-exit-code 1 -P test_edit.py
blender --factory-startup -b -t 2 -Y build/Direction-05.blend --python-exit-code 1 -P test_reveal.py -- build/scene-checks.json
blender --factory-startup -b -t 2 -Y build/Direction-05.blend --python-exit-code 1 -P test_depth.py -- build/depth.json
blender --factory-startup -b -t 2 -Y build/Direction-05.blend --python-exit-code 1 -P test_fillet.py -- build/fillet.json
blender --factory-startup -b -t 2 -Y build/Direction-05.blend --python-exit-code 1 -P test_fleet.py -- build/fleet.json
python3 film.py build/Direction-05.blend
```

For a hand edit, skip the rebuild and point film.py at the edited copy in its own directory. A complete render creates eight numbered blocks next to the scene. To replace only the origin demonstration, run `python3 film.py build/Direction-05.blend 3` in a directory with a matching set of blocks. Missing blocks render automatically. Rebuild the entire set when editing a shared camera or material. The renderer defaults to four workers. Set WORKERS=1 for a smaller machine.

For sound work only, place the selected private WAV files in stems/ according to u5-strips.json and add u5-score.wav. Recreate the stereo 24-bit mix and the packed scene with the commands below. Use fresh output names. The optional assembly requires the original opening movie and verifies its checksum, every decoded frame and its audio before moving either export to the output folder.

```sh
python3 stems/rebuild_mix.py build/Unit5.wav
SAVED=build/Direction-Unit-05.blend blender -b -t 2 -Y build/Direction-05.blend --python-exit-code 1 -P pack_sound.py
python3 assemble.py build/picture.mp4 build/Unit5.wav build/exports --opening /path/to/Direction-Opening-R4.mp4
python3 seek_test.py build/exports
```

## Verification and credits

The shared coordinate has length 33 in workshop units. Measure deviation as transverse offset divided by distance along the mean. Check both the projected drawing and the underlying orthogonal example against 5%. Test the full tip-to-tip angular spread separately. The geometry checks cover both photographic registrations, text clearance, full-pose holds, word timing, the direction of travel and the final alignment. The scene check reopens all 3,075 frames and compares native RGB renders before and after the orbit. The join and direct-seek tests cover the encoded review movies. The local clock is used directly, so the visual and audio cues share the same seconds. The fallback guide carries the same timing as the local clock. The edit test changes a single frame of the word boatness in memory, compares its two neighbors, restores the original action and verifies the on-disk project is unchanged.

Section Zero by Hadi Nayebi / Hadosh Academy. Adapted from the [Direction workshop](../opening/README.md) and its original teaching material under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The source kit includes the font licenses. Workshop Serif Bold is a renamed adaptation of Fraunces Bold with overlapping contours combined for Blender. The optional outline.py regeneration uses fontTools and skia-pathops. Audio remains in the separate production kit.
