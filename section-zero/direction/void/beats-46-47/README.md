# Section Zero · Direction · Beats 46 and 47

A continuation of the 9,299-frame film through Beat 45. These two beats are ready for Hadi's editorial review. Beat 46 runs from 5:09.967 to 5:17.867, and Beat 47 runs from 5:17.867 to 5:26.467. Next new frame 9794 at 30 fps.

## Editorial decision
Hadi asked for fuller beats. For this passage, each beat carries a complete audience task: first try to supply a unit, then compare two relationships and return to one arrow. Preserve the 5–10 second envelope. Choose boundaries from the completed thought and time needed to see it.

## Review and edit
The two production PDFs show the spoken text, poses, background, independent objects and timing. The preview for each beat contains that complete beat. The 21.9-second review includes the lead-in from Beat 45.

Open Purpose-and-cottage.blend with Blender 4.3. The local animation spans frames 1–495; Beat 47 begins at local frame 238. Scrub the two timeline markers. Frames 1 and 495 are display frames. Rendered foreground is transparent; the packed image in the camera view is the background used by the assembly script.

The existing vessel plot and labels retain their Beat 45 geometry. Diagram arrows are children of the chart root. The camera stays fixed through these two shots. The three ceramic objects and the dial are independent teaching props. The houseboat follows the workshop reference's four portholes, dark lower hull, ivory cabin and turquoise roof. Its window material can be animated independently of the cutter hull, cottage light, nameplates, dial parts and the underlying chart. Looking down a family direction and adding a house direction remain later beats.

## Rebuild
Use Python with NumPy, Pillow, SciPy and ReportLab, FFmpeg, Blender 4.3, and the Open Sans font installed by the system. The native Blender file includes the scene font.

1. Obtain the [Beat 45 parent film](https://drive.google.com/file/d/1ln8gOrTh7cKNSxG_XhUqv0368Ij54x_1/view). Its MD5 is recorded in beats.json and checked before assembly.
2. From the unpacked directory, create the frames directory, then run `blender -b Purpose-and-cottage.blend -P render.py`. Static holds reuse the same frame. To reconstruct the editable scene itself, run `blender -b src/Vessel-plot.blend -P scene47.py`.
3. Run `python build47.py /path/to/Section-Zero-through-Beat-45.mp4` to create the cumulative and short films. The approved music bed continues sample-timed. Original voice takes are included. Beat 47 extends two quiet intervals to allow the two comparisons to register at native speech speed.
4. Run `python pages.py` to produce the two beat sheets. Run `python qa.py /path/to/Section-Zero-through-Beat-45.mp4` to check the prefix, presentation clock, duration, decoded sound and frame counts.

For the exact reviewed picture, the package also contains picture46.mp4 and picture47.mp4. Run the same build command with a final argument of from-encoded to bypass the Blender frames and reuse those picture streams.

The optional held-camera.py renderer uses fixed-camera region caching. It checks a sampled recomposite against a full render before reusing pixels. A normal full-frame render works on its own. The source speaker reference is not included.
