# Section Zero · text calculator and river handoff

Beat 78 starts at 4:58.733 on the computer-section clock. Beats 78–85 finish the text calculator. Beat 86 returns through the registered CRT to the workshop. Beat 87 advances through one window pane and settles on the river outside. The final image has a canoe, its bank and moving water at 6:29.433. Start the next review at this outside image. Begin the bank comparison in the next section.

The material shot-by-shot is in the beat review PDF. The timing and final take transcript are in calculator-timeline.json. Speech cues are indexed to the corresponding take in voice-alignment.json. The text-calculator arrows are explanatory geometry. The authored book arrow summarizes a topic. The animations illustrate combination and contextual relationships and do not implement the model's hidden-state computation.

## Rebuild

Use Python with OpenCV, SciPy, NumPy, Pillow and ReportLab. Install FFmpeg, FFprobe, GCC and the Open Sans font. The editable ZIP contains the calculator source, final takes, plate, river ambience and original return-through-workshop assets. The previous computer and Beat 77 editable packages supply the baseline Python modules, score and registered stage data.

1. Unzip the [computer-passage source](https://drive.google.com/file/d/1zk5O3uMqicmELlXWhKzVHZHH4N9HS9LD/view). Apply the Beat 77 Python files from the [editable increment](https://drive.google.com/file/d/1y_NWLKmOJSdRHycd2TqpwpweOBcjKU9a/view) to that directory.
2. Set PYTHONPATH to that updated directory. Unzip this continuation and set SECTION_ZERO_WORKSHOP to its workshop-return directory.
3. Download the [baseline computer-section cut](https://drive.google.com/file/d/1exbPCvK-n2CUTQetYknk1HQ6OmHqqqc1/view) and use it as the picture and sound prefix. The [workshop master](https://drive.google.com/file/d/1WyYDMxRIhOb_9WX8GjoP64hZvgUsBE6T/view) supplies a short music alignment and a voice-level reference.
4. Render each beat with `python finish_calculator.py --section BASELINE.mp4 --beat 78`. Repeat for 79–87. Add `--sheet` for a development contact sheet. The renderer produces one moveable scene per beat. It renders no workshop prefix.
5. Mux the reviewed beats with `python finish_calculator.py --section BASELINE.mp4 --master WORKSHOP.mp4 --output COMPUTER.mp4`. Check the assembled picture and sound through `python verify_calculator.py BASELINE.mp4 COMPUTER.mp4`. Build the guide with `python create_beat_review.py COMPUTER.mp4 REVIEW.pdf`.

Keep the review split at the current boundaries while editing. The already approved workshop opening, this computer section and the next river lesson can be joined during final assembly. Use the section-local timecodes while reviewing. The last second of Beat 87 carries river ambience into the next section.
