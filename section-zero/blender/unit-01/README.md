# Direction • Section Zero • Unit 1

Open **Atelier.blend** in Blender 4.3.2. This is the complete editable picture for the workshop opening. Fonts, animation and the cue guide are packed. It opens on frame 119. Press Shift + Left Arrow to return to the beginning. The default Solid view is for layout. Use F12 for the final camera view with animated materials, CRT lettering and lighting.

The separate **Section-Zero-Unit-01-v2.blend** master adds the nine narration strips and score. All its sounds are packed. Keep this master and the recordings off the public branch. No browser player, manifest or add-on is required to open either scene. Use the packed master for picture and audio changes together.

## Find a moment

Open the Text Editor and select **START HERE • Unit 1**. Search for the spoken word. Each entry gives a beat ID and approximate word onset in frames. The nine markers are exact strip starts. With the first frame at time zero, a playback timestamp in seconds maps to frame `1 + floor(30 × seconds)`. The camera holds its wide position until frame 1208. A cut at frame 1264 interrupts the push toward the empty tray after “Let’s try the simplest thing.” The next sentence is outside this project.

| Narrative cue | Voice frames, inclusive | Principal controls in the Outliner |
| --- | ---: | --- |
| B001 · Words into numbers | 1–147 | B001 \| Words, B001 \| Numbers, B001 \| LLM |
| B002 · Every word in English | 190–302 | B002 \| English, three turning leaves |
| B003 · What a computer could understand | 319–463 | B003 \| First numbers, B003 \| Curl |
| B004 · Where would you begin? | 475–506 | B004 \| Prompt card, B004 \| Pencil |
| B005 · The idea runs into trouble | 538–632 | B005 \| Junction, Alternative curves, pencil |
| B006 · Find the next move | 647–744 | B006 \| Two possibilities, B006 \| next step |
| B007 · Reasoning behind the model | 757–1007 | B007 \| Lamp, On the back bench, Google, Numeral glint material |
| B008 · A tool for the series | 1045–1178 | B008 \| closing hinge, B008 \| Tray • drop |
| B009 · First sentence | 1195–1247 | Camera \| Wide → Tray |

The frame ranges above describe sound. Visuals can anticipate speech or carry through a pause. The opening uses recorded performances, so its 42.133 s runtime differs from the 40.09 s storyboard estimate. The last frame has no scale or numeral. The book's printed columns are modeled strokes for the wide shot.

## Make a local change

Save a new copy of the master. Select the prop's parent to move its children together. Use the Dope Sheet or Graph Editor for motion, the Shader Editor for CRT and highlight cues, or Shift + F8 for the two audio channels. Keep two unchanged frames on either side of an adjustment when reviewing the boundary. Avoid running build.py over hand edits.

For a simple bounded offset, the following example moves the card, pencil and ink 0.24 local units to the right during frames 601–640. It leaves the original file alone. The guard frames are 600 and 641. Use a new destination name each time.

```sh
blender -b Section-Zero-Unit-01-v2.blend --python-exit-code 1 -P offset.py -- 'B004 | Prompt card' 601 640 0.24 0 0 B005-study.blend
blender -b B005-study.blend -o //review/edited-#### -F PNG -f 600,620,641
```

The example checks every frame outside the requested range for zero added displacement. Use the original and edited files to render the same boundary frames and compare them. For a color, shape or text change, isolate the affected material or data block first. Edits to shared data affect every user of that data block.

## Rebuild or render

Run the following commands from this directory, preferably in a fresh copy. The build regenerates Atelier.blend and overwrites the previous generated picture file. The scene uses standard Blender 4.3 animation curves. For newer Blender versions, open the packed project first and let Blender migrate the native data.

```sh
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b Atelier.blend --python-exit-code 1 -P render.py
```

The render creates a 1280 × 720 PNG sequence at 30 fps in frames/. It renders each distinct keyed state once. Set FULL_RENDER=1 for simulations, NLA, drivers, animated textures or any other time dependence you add. FIRST and LAST restrict the inclusive range. UNIT_FRAMES changes the output directory. The renderer replaces existing numbered frames within the selected range.

The following commands require the private project audio. Extract it from a copy of the packed master with File → External Data → Unpack Resources, using the original relative file paths. Or use the supplied private source package. Place the stereo 48 kHz score at u1audio/score.wav and the nine mono 48 kHz WAV files at u1audio/takes/B001.wav through B009.wav.

```sh
blender -b Atelier.blend --python-exit-code 1 -P master.py
blender -b Section-Zero-Unit-01-v2.blend --python-exit-code 1 -P verify.py
ffmpeg -framerate 30 -start_number 1 -i frames/%04d.png -i editor-mix.wav -af atrim=end_sample=2022400 -frames:v 1264 -c:v libx264 -crf 15 -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -movflags +faststart review.mp4
```

The master build recreates Section-Zero-Unit-01-v2.blend. Verification checks the frame range, markers, packed media and exact audio strip boundaries, then renders frame 119 and a stereo WAV. The standalone cut uses 2,022,400 samples per channel. The Blender mixdown can add a partial buffer at the end. Music ducking and fade are in the stereo score. Each mono voice strip compensates for Blender's center pan. Avoid applying a second normalization pass.

## Sources

The native scene is built by studio.py, decor.py, book.py, crt.py, setpiece.py and choreography.py. cues.py contains the original timings and guide. For authoring after the build, the saved Blender file is authoritative. Font licenses for DM Mono, Fraunces and Oswald are in fonts/ and embedded in the scene. No recorded audio is embedded in this branch's picture project.

## Revision 2

This is the candidate for review. The original cut remains in commit d50d4d39daf6760eef2f9791446b2fba6cabd534. The voice, music, order of ideas, camera endpoint and frame count are unchanged. The hinge, lettering, ink, light, tray and camera motions have been refined. All timed changes and instructions for repeating the motion checks are in [qa/](qa/README.md). The release check holds the dictionary base fixed and rejects any cover rebound, an important constraint when retiming the exit.
