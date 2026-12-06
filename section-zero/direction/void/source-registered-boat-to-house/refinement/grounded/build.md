# Section Zero · Direction grounded return

This package builds the computer review through the river. The workshop ends at frame 9,136 and remains a separate deliverable. The computer review starts at the existing computer entrance. Five earlier computer lines receive native-rate replacements in three bounded audio windows. Its picture remains byte-identical through the settled twelve-language map at computer frame 8,028. The rebuilt picture starts at frame 8,029.

## Editorial rule carried forward

Read the narration as a single passage first. A beat that changes topics has to pass the viewer a recognizable object, a question or a consequence. Describe what words and arrows mean in speech. Put props, dissolves, camera work and cue placement in the scene files. Keep one verified spoken-only transcript. Inspect the actual encoded picture at the entrance, mid-action and exit of every changed step, then check the dry and encoded sound independently. Mark the editorial review open while a human listening pass remains pending.

## Earlier build inputs

- [Computer source through Beat 77](https://drive.google.com/file/d/1exbPCvK-n2CUTQetYknk1HQ6OmHqqqc1/view) supplies the preserved packet prefix.
- [Original workshop master](https://drive.google.com/file/d/1WyYDMxRIhOb_9WX8GjoP64hZvgUsBE6T/view) supplies the approved audio reference and earlier picture context.
- Unpack the [earlier computer source and score](https://drive.google.com/file/d/1zk5O3uMqicmELlXWhKzVHZHH4N9HS9LD/view) and [Beat 77 overlay](https://drive.google.com/file/d/1y_NWLKmOJSdRHycd2TqpwpweOBcjKU9a/view). Use that directory on PYTHONPATH.
- The original tray stage, extended room plate, original 77-part CRT and keyboard mesh, and entry transforms are copied into the package. The setup also includes the reused river asset and the actual earlier decoded concept-map frame at 3:41 on the computer clock.

## Picture and audio

The crossing sentence stays on its original line while the added clause arrives. The paragraph carries its exact wording into the first chapter. That chapter remains visible while the book adds other homeward trips.

The concept-map frame is the same English concept map shown earlier in the cut. The camera reframes it to leave room for two local examples, connects each one to the houseboat, and leaves the model-size header on the same display. The local axes and projection are illustrative. The width is jointly available at each model position and is not computed by counting the dimensions shown in the small insets. It is reported for the 175B GPT‑3 in [Brown et al., Table 2.1](https://arxiv.org/pdf/2005.14165#page=8).

For the exit, the original CRT ground anchor and orientation stay fixed, and the original camera path is sampled in reverse. The selected upper window bay is opened in the registered plate. The aperture mask and river plane then travel through a single continuously eased push. The original still has baked depth of field. The new aperture and exterior plane are sharp in the approach; the surrounding workshop retains its original photographic treatment.

Voice takes are used at 1.000 playback speed. The five localized replacements are injected over reconstructed center music matched to the existing stereo score, while the old stereo difference is retained. Audio packets outside those three windows are preserved through the earlier picture. The river stem enters late with high- and low-pass filtering at an RMS target of 0.0071, compared with 0.025 in the preceding cut. A continuous bed crossfade carries the original score through the exit.

## Rebuild

Use FFmpeg, FFprobe, OpenCV, NumPy, SciPy, ReportLab, Open Sans and GCC. The command below assumes the assets and selected takes are in the same extracted folder as the source.

```sh
export PYTHONPATH=/absolute/path/to/earlier-computer-source
for beat in $(seq 74 93); do
  python render_revision.py COMPUTER_BEAT_77.mp4 --beat "$beat" || exit
done
python render_revision.py COMPUTER_BEAT_77.mp4 --master WORKSHOP_ORIGINAL.mp4 --output COMPUTER_REVIEW.mp4
python compile_narration.py /absolute/path/to/earlier-computer-source/review-word-timing.json Section-Zero-Computer-Grounded-Narration.txt
python verify_story.py COMPUTER_BEAT_77.mp4 COMPUTER_REVIEW.mp4 Section-Zero-Computer-Grounded-Narration.txt
python verify_grounding.py
python audit_mix.py COMPUTER_REVIEW.mp4 WORKSHOP_ORIGINAL.mp4
```

The initial draw can build the original rasterizer's shared object. Keep the derived object out of the archive. Media timecodes begin at the computer entrance. Add 9,137 picture frames to derive the full-film reference clock. See audit.md and early-review.md for the issue-by-issue review.
