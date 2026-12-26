# How Direction was made · The opening

How can a number stand for a word? A canoe, a yacht and a galleon get numbers on the same tray. Swap two of the boats and the arithmetic still works, even as the meaning changes. The rest of the opening builds a second axis for history, a third for speed, then asks where purpose could go.

![Frames from the opening showing the workshop, the number line, the plane, the lifted fleet and the camera travelling into the computer](Opening.jpg)

## Open the film in Blender

Keep the sibling folders **opening** and **unit-01** together. Open [Direction-Picture.blend](Direction-Picture.blend) in Blender 4.3.2. It links four native scenes. Select a frame and press F12 for a lit camera render. Open the corresponding scene below to change its models, keyframes, labels, materials or camera. The files include fonts and the text of the narration. The recordings are kept separately.

| Chapter | Opening frames at 30 fps | Editable picture | What changes |
| --- | ---: | --- | --- |
| 1 · Workshop | 1–1,290 | [Atelier.blend](workshop/Atelier.blend) | The dictionary closes and the camera starts its push toward the tray. |
| 2 · One number | 1,291–4,072 | [Picture-02.blend](Picture-02.blend) | A fixed number line separates a name from a measurement. |
| 3 · Size and history | 4,073–8,217 | [Picture-03.blend](Picture-03.blend) | The line opens into a plane. Twelve directions meet at one origin. |
| 4 · Speed and purpose | 8,218–10,125 | [Picture-04.blend](Picture-04.blend) | The fleet lifts off the plane. The camera enters the computer and stops on the first light. |

The timeline spans 5 minutes 37.5 seconds. Chapter 1 uses a [separate workshop study](workshop/). The [approved V3](../unit-01/) remains available. Its last frame is in motion. The next scene picks up at the unused camera key immediately after the cut. The two photographs in the story are cues B033 and B040. Each uses the complete last clear frame before the shutter. The packed photographs are independent of the live map. To see the compositions after each flash, open Unit 3 at frame 3018 and Unit 4 at frame 730. The crossing is B048. The next lesson begins after this timeline.

## What to watch

- During the trade, the galleon name stays larger relative to its sticker. During the size demonstration, the sticker, name, date clip and brass slider follow the same horizontal positions.
- At Unit 3 frames 126–146 the camera sees a mix of two complete views. The paper and hull share a keel position throughout the dissolve. The composited F12 view shows the blend.
- At Unit 4 frames 3–19 ten background names fade at their original positions. During the lift, both comparison names remain. As speed is added, the other names return in small groups beside their own tips from frames 564–623.
- A shaft that points toward the camera thickens. A receding shaft narrows. The camera-facing component controls the shaft radius, independent of the height that encodes speed. The width holds across the photograph and all tips stay put.
- The fourth slot stays open from frame 1597. The camera carries the register out of view on its way into the screen.

## Follow a comparison

At frame 373 in Unit 2 the cord ties the counter to the side of the yacht. At 437 and 1244 the artwork and shadows dissolve together. The two outer prints follow individual arcs from 812 through 884. They pass at different heights while the yacht stays put. The [dissolve compositor](dissolve.py) uses a second view layer with linked copies so a group and its shadows can disappear together. Check the finished fade with F12. The solid viewport only shows the geometry.

Unit 3 holds the camera at 30° above the tray from frames 169 to 1314. Pause at 945 to compare the exposed decks and contact points. The camera returns to a higher view when the lesson needs distances on the plane. Unit 4 gives each direction a lighter color as its speed changes. Inactive arrows keep a muted trace of their own color.


The three paper boats carry 2, 4 and 8. Watch the 4 latch onto the yacht. A sliding wooden cover then hides the numbers, leaving only the order. As the camera turns, each paper edge gives way to the hull of its model.

On the plane, compare the canoe and kayak at frame 1970 of Unit 3. [maproom.py](maproom.py) compensates for camera tilt so the two arrows have the same apparent length. At frame 3500, compare the houseboat and speedboat. Their neighbors remain visible. The camera then descends to 8° below horizontal in Unit 4. The origin rises with the horizontal grid. The speedboat climbs, but its projection onto the tray stays put.

At frame 820 of Unit 4, pause and try to find two nearly parallel arrows. At 950 the houseboat and cutter stand out. At 1200, compare the patrol craft and the floating home. Their coordinates are close even though they serve different purposes. The final gesture makes room for a fourth number.

## Edit a moment

Use [Edit-index.csv](Edit-index.csv) to find a phrase. The Picture column names the scene here. The Master column identifies a separate production copy with sound. Frames are numbered from 1. Cue intervals include the breath before the next cue. Their start times round up to the first millisecond inside the interval.

From this directory, try `python3 locate.py --at 02:40` or `python3 locate.py --frame 4801`. Both give Unit 3, local frame 729, cue B024. The Text Editor in each scene has a START HERE guide with the words and their approximate positions. Move to the marker and use the Dope Sheet to edit the parent of the prop. Check the frames on either side of the change.

For a one-second experiment, shift the yacht label in a new file.

```sh
blender -b Picture-03.blend --python-exit-code 1 -P ../unit-01/offset.py -- 'B022 | Label yacht' 831 860 0.08 0 0 Yacht-study.blend
blender -b Yacht-study.blend -o //study/shot-#### -F PNG -f 830,845,861
```

Compare with the same three frames of Picture-03.blend. Frames 830 and 861 should match. The label should shift to the right at frame 845. The offset script checks its displacement at every frame outside the chosen range.

## Rebuild from source

The saved scenes are ready to edit. Before rebuilding from source, run the camera cache commands in Render paths through chamber.py and keep CACHE set in the same shell. The exposure step below packs the fully rendered shutter frames. Run the following in a fresh copy of this folder to regenerate them. This overwrites the generated pictures and linked timeline. Keep hand edits in separate files.

```sh
for unit in 2 3 4; do
  UNIT=$unit blender -b ../unit-01/Atelier.blend --python-exit-code 1 -P build.py
done
for unit in 3 4; do
  blender -b Picture-0$unit.blend --python-exit-code 1 -P exposure.py
  blender -b Picture-0$unit.blend --python-exit-code 1 -P verify_print.py
done
blender -b --factory-startup --app-template Video_Editing --python-exit-code 1 -P public_edit.py
blender -b Direction-Picture.blend --python-exit-code 1 -P verify_opening.py
blender -b Picture-02.blend --python-exit-code 1 -P verify_tray.py
blender -b Picture-03.blend --python-exit-code 1 -P verify_plane.py
blender -b Picture-04.blend --python-exit-code 1 -P verify_labels.py -P verify_slot.py -P check_depth.py -- depthref.json
```

The checks cover the workshop file, all four scene links, the frame index and projected label clearance during the lift and comparisons. The cue sheets in sound/ are build inputs. Blender can open and render the saved scenes without running a script.

- [boats.py](boats.py) builds the thirteen miniatures. [motifs.py](motifs.py) gives the labels, pins and lettering their shared materials and proportions.
- [revision.py](revision.py), [transition.py](transition.py) and [spatial.py](spatial.py) stage the three lessons. The speedboat rises while its position on the tray stays fixed.
- [stage.py](stage.py) and [move.py](move.py) carry the workshop and camera through the cuts. [portal.py](portal.py) tracks the camera relative to the face of the computer. It keeps the light centered as the camera crosses the glass.

## Render paths

For a native Blender frame use F12, or run `blender -b Picture-03.blend -o //study/plane-#### -F PNG -f 3018`. The viewing copy uses Cycles for the workshop and screen entry, with an [accelerated CPU pass](fast/README.md) for the tabletop meshes. Native Blender uses physical depth of field. The viewing copy softens the room independently of the labels. Shadows, fine edges, focus and noise can differ between the two render paths. Use the same path across a shot.

For the accelerated export use Blender 4.3.2 on Linux with FFmpeg, g++ and zlib development headers. Start with a writable cache. The camera passes create the workshop views before the last loop writes the silent movies.

```sh
export CACHE="$(mktemp -d)"
blender -b --factory-startup --python-exit-code 1 -P fast/validate.py
blender -b ../unit-01/Atelier.blend --python-exit-code 1 -P go.py -- stage.py
for unit in 3 4; do
  UNIT=$unit blender -b ../unit-01/Atelier.blend --python-exit-code 1 -P go.py -- move.py
done
blender -b ../unit-01/Atelier.blend --python-exit-code 1 -P chamber.py
for unit in 2 3 4; do
  blender -b Picture-0$unit.blend --python-exit-code 1 -P film.py
done
```

A map, camera or lighting edit that changes a shutter frame also changes its photo. Run exposure.py and verify_print.py on the affected silent picture before exporting it again. The check compares the packed photo with the capture, then compares the image on the card at three frames with a 256 × 144 area reduction. The commands above use the accelerated tabletop render. Native Cycles will keep displaying the same packed photograph.

With this cache, set LO, HI and OUT for a shorter test. For example, `LO=831 HI=860 OUT=yacht.mp4 blender -b Yacht-study.blend --python-exit-code 1 -P film.py` uses the study made above. Refresh the workshop views if the camera, lights or set change.

For a production using its own audio, [mix.py](mix.py) packs the recorded strips described in sound/uN-strips.json and a 48 kHz stereo uN-score.wav. [assemble.py](assemble.py) expects the finished first movie, its Unit-01.wav mix and sound/u2.wav through sound/u4.wav. It copies the H.264 picture and encodes one continuous mix at 1,600 sample frames per video frame. [edit.py](edit.py) builds a small playback timeline linking the four finished movies. These optional steps require the corresponding sound or movie files.

## Story and credits

**Section Zero by Hadi Nayebi / Hadosh Academy.** This Blender adaptation adds the workshop set, animated geometry, camera paths and cue timings to the [original narration](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/shared/TRANSCRIPT_LOCKED_ALL.md), [storyboards](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/shared/approved_units/README.md) and [visual direction](https://github.com/hadi-nayebi/hadosh-production-contexts/blob/muse/sz-jobs/section-zero/jobs/plans/shared/VISUAL_REQUIREMENTS.md). The story material and adaptation are shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). [Font licenses](../unit-01/fonts/) accompany the workshop.
