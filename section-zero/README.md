# Section Zero — opening and 1D
Open index.html and choose this directory, or serve it with `python -m http.server 8000` and open localhost:8000. Click play for audio. Space pauses, Home restarts and arrow keys seek. Play the MP4 for the encoded review version.

The manifest is video.json. direction.json contains the scene tree, mounting bounds, stable asset IDs, camera composition, interpolation and audio gains. Each timed item in cues.json has its exact narration, entry time, measured end of its recorded phrase, and end of the visual interval including discovery time. All times are seconds. The three audio stems are original voice, score and ceramic accents. No account credentials or voice reference are required for playback.

The review scope ends on the question before the second dimension. The standalone question occupies the first 5.10 seconds. For a combined edit, enter on the next phrase with the room established. The approved tray and names are separate image layers. Their registration is inherited from the tabletop group.

The export script requires Python with Playwright, a Chromium binary and ffmpeg on PATH. From this directory run `CHROME_BIN=/path/to/chrome python render.py output.mp4`. The exporter paints each frame with the same browser compiler and reads the three authored stem mounts from the unit. See qa/revisions.json for incremental adjustments.

Revision 08 retains the accepted hook. All body narration runs at its original sample rate. See qa/timing-basis.json for animation timestamps and sources, qa/native-samples.json for the edit ledger, and qa/pace.json for waveform measurements.

The current opening mounts an independent leather dictionary on the workbench. The camera approaches it as the spread and leaves open and the engraved names travel to the tray. See motion-plan.json for the prose-by-prose visual decisions and qa/motion-count.json for the counting rule. The selected book sprite assets are inside assets/.

Revision 09 preserves the three approved sound stems. The camera finishes its approach at 22.27 seconds and 18 transcript concepts have dedicated ceramic props. The complete frame clearance result is in qa/clearance.json. Per-word asset names, motion direction, teaching use and speech timings appear in qa/word-cues.json.

Revision 10 replaces the transcript word stones with 16 beveled ceramic letter meshes. The HTML player selects poses from transparent atlases using each object's JSON track. Widths, placements and entrances appear in qa/word-cues.json. The source atlas pipeline uses Blender, NumPy, SciPy, Pillow, gcc and URW Bookman Demi. From the section-zero folder run the following commands to rebuild the transparent artwork.

    blender -b -P tools/make_letter_meshes.py
    gcc -O3 -shared -fPIC tools/raster.c -lm -o mesh/raster.so
    python tools/render_letter_atlases.py

For word-to-scene collision evidence use qa/ceramic-clearance.json. The verified background protection rectangle bounds the painted stack of books in the workshop image. The mechanical test excludes lighting effects and underlying surfaces.
