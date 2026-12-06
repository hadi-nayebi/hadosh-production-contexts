# Direction · Continuity recut

The computer-only export uses the grounded cut as its source. It restores the widening from the house cluster to the established concept chart, the training-text callback, the grouping of English concepts, the pullback to the twelve original language neighborhoods, and the boat/barco comparison. Those pictures are the authoritative source through computer frame 8,028. Sound uses the grounded cut into the boat/house recap.

## Placement decisions

| Full-film time | What went wrong in the unified edit | What the recut does |
| --- | --- | --- |
| 8:30.200 | It inserted a new graph before the established chart reached English and twelve languages. | Restore the grounded picture and sound. The original chart grows from the earlier clusters and the multilingual graph develops from that chart. |
| 9:32.200 | The cut alternated between unrelated atlas, dictionary and calculator layouts. | Use the original boat/barco callback. Start moving into the English tip during the question, keep its reference shaft through the zoom, and bring the dictionary card in beside it. |
| 10:36.200 | The rewrite changed the crossing example and its staging. | Keep the earlier words, recording and calculator plot. Reveal the boat and action as phrase groups, then move their directions into one sentence result. |
| 10:43.933 | The transition to larger text could make earlier material disappear. | Carry the same sentence into the original “before dawn” and “keeper home” addition, then keep the original paragraph and chapter beats. |
| 11:09.533 | A book on a replacement graph interrupted the thread. | Form the bound book from the chapters already established on the left while the calculation plot stays on the right. |
| 11:18.467 | The large map reappeared at a new angle and in a new style after the book. | Carry its reference arrow forward from the calculator and pull back along it to reveal the original chart. |
| 11:34.833 | Wood borrowing and GPT-3 width appeared before the story had reached the language map. | Put the wood take after comparing the boat and house neighborhoods. Draw a scaled parallel copy of the original wood direction at boatness. |
| 11:43.600 | The map looked like a count of all the model's axes. | Add faint, unnamed rays as the existing line explains that three local directions are visible at a time. Keep the original number line at 11:52.367. |
| 12:08.600 | The window needed depth without losing the picture the viewer had been following. | Put the registered recap on the CRT in the geometric workshop. The camera keeps traveling through the real sill and into the stylized river. |

Timecodes above use the full film, whose computer section begins at 5:04.567. The rendered file stops on the bank question at 12:24.400.

## Build inputs

Download the [grounded review](https://drive.google.com/file/d/1u41zj7PNSXGXSEKEI6ghQXUHA6CdkH_9/view) as prior.mp4 and the [workshop master](https://drive.google.com/file/d/1WyYDMxRIhOb_9WX8GjoP64hZvgUsBE6T/view) as master.mp4. Extract the [grounded editable archive](https://drive.google.com/file/d/1t5NQjyQmMQOZ2IKyVQrvlhtjT1uJe9Jw/view) into ground/. Extract the [earlier computer source](https://drive.google.com/file/d/1zk5O3uMqicmELlXWhKzVHZHH4N9HS9LD/view) and [its overlay](https://drive.google.com/file/d/1y_NWLKmOJSdRHycd2TqpwpweOBcjKU9a/view) into source/. The new editable archive supplies rel/, including the existing native-rate wood take, CRT mesh and river sound. With FFmpeg, Python, PyAV, NumPy, SciPy, OpenCV, Pillow, Open Sans, ModernGL, glcontext, EGL and the earlier renderer's compiler available:

```sh
export PYTHONPATH=ground:source
mkdir -p rel/renders
for beat in 74 75 82 83 86 87 188 89 90 91; do
  python rel/recut.py prior.mp4 --beat "$beat" || exit
done
python rel/recut.py prior.mp4 --screen
python rel/set3d.py rel/closing-map.png rel/renders/exit.mp4 --seconds 15.8
python rel/assemble_recut.py prior.mp4 master.mp4 Section-Zero-Direction-Continuity.mp4
python rel/verify_recut.py prior.mp4 Section-Zero-Direction-Continuity.mp4
```

## Continuity gate for future revisions

Establish the parent shot, the surviving diagram object, and the spoken cue before moving a graph or inserting an example. Compare the last frame of the parent shot, moving frames, and the first fully settled frame on the encoded film. Track the surviving graph object across the move. An average luminance comparison at the cut alone does not expose doubled labels, a substituted drawing, or a concept introduced before it has a reason to appear. Keep prior clips where their purpose and execution still work. Human listening and Hadi's editorial acceptance remain open.
