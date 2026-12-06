# Direction · text composition and the open workshop

Review scope is the continuous computer section, from its original dot through the river. Its absolute film clock starts at frame 9,137. The camera has crossed the window at the final shot. The explanation of Attention remains a later production section.

## Editorial continuity

The workshop asks how numbers can express what boats have in common. The computer retains the photographs and the boat-to-house lesson, then uses wood to make shared features explicit. The earlier training reference remains in the prior cut. The Spanish counterpart gives the viewer a reason to consider different words pointing toward a familiar concept. A masked definition asks the viewer to infer a familiar word from many words. The text calculator names that relationship after the viewer has seen the results. One lake crossing grows from phrases to a sentence, paragraph, chapter and bound book. Bank supplies an unanswered question as the camera follows the same light from the monitor to the outdoors.

Boat plus ness is the illustrated split for the word in this lesson. Similar definitions approach neighboring directions. The five three-axis drawings yield 15 drawn coordinates as a counting exercise. A model’s learned representation has many more coordinates available together. The count does not derive GPT-3’s width. Brown et al., table 2.1 reports 12,288 for the 175B model. The labels, gray rays and language neighborhoods are schematic. The animation carries a compositional analogy. Training, order-sensitive context and prediction receive later teaching.

## Review checks carried forward

When revising the narration, isolate the spoken text in dialogue.json. Keep object, stage, cue, and camera instructions in story.py or set3d.py. Listen for repeated connective phrases, unsupported jumps and doubled endings. Compare the final encoded speech to the intended words and inspect entrance, action and exit for every changed beat. Keep a human listening pass open until it is performed. Return to the exact last picture on the monitor and preserve the placement of furniture relative to the aperture. Verify tray and keyboard clearance, focus, geometric aperture crossing and environment sound onset on the encoded sequence. A new room and exterior must share the same camera and rendering treatment.

## Reproduction

Fetch the previous [computer review](https://drive.google.com/file/d/1u41zj7PNSXGXSEKEI6ghQXUHA6CdkH_9/view) as `prior.mp4` and [workshop master](https://drive.google.com/file/d/1WyYDMxRIhOb_9WX8GjoP64hZvgUsBE6T/view) as `master.mp4`. The editable package contains the original CRT mesh, river ambience, dry takes, image used for the splice and timing. Unpack the [computer source](https://drive.google.com/file/d/1zk5O3uMqicmELlXWhKzVHZHH4N9HS9LD/view) and [overlay](https://drive.google.com/file/d/1y_NWLKmOJSdRHycd2TqpwpweOBcjKU9a/view) into a separate directory on `PYTHONPATH` for the original score matching and the earlier render helpers. Obtain the [grounded narration](https://drive.google.com/file/d/191obcqDQLZzdnIfkj4dHs4FWw95KBLDW/view) to preserve the 29 prefixed paragraphs.

Use FFmpeg, Python, NumPy, OpenCV, Pillow, SciPy, ModernGL, glcontext, and an EGL OpenGL context. The proof PDF also requires ReportLab and Noto Sans. Re-running speech verification requires faster-whisper and the `base.en` model. The selected dry timings in rehearsal.json are already included.

```sh
mkdir -p renders
python make.py --plan
for beat in $(seq 67 85); do python story.py --beat "$beat" || exit; done
python story.py --screen
python set3d.py closing-map.png renders/exit.mp4
python make.py --prefix prior.mp4 --master master.mp4 \
  --previous-narration previous.txt \
  --output Section-Zero-Direction-Unified.mp4 \
  --narration Section-Zero-Direction-Unified-Narration.txt
python proof_from_encode.py
python guide.py
python align.py --encoded Section-Zero-Direction-Unified.mp4 --cache /path/to/models
python verify_unified.py Section-Zero-Direction-Unified.mp4 prior.mp4
```

The camera route and materials are in set3d.py. The river and workshop are composited by depth in the same scene. The closing map is generated from story.py and stays on the original CRT mesh as the camera pulls back. The set’s book, shelves, tray, and windows are independent geometry. See changes.tsv for the applied changes and verification.json for decoded evidence.
