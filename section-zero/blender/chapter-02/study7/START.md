# Direction · Chapter 2 · What does “brick” add?

Open study7/Study.blend in Blender 4.3.2. Stay inside the preview range, frames 5881–7260 at 30 fps. This is a 46-second silent comparison of the brick passage. It retains the Chapter 2 camera, coordinates and assets. The existing mix is muted in the study. The rest of the timeline is outside the comparison. R6 remains the recorded cut.

Read study7/words.txt for the proposed spoken passage from the cave to patrol. It extends beyond the silent study. See study7/review.md for timing, evidence and limits. The studio projection renders the edited Blender geometry with the same materials as the chapter. The viewport is for scene editing.

## Reproduce the study

Extract into a fresh directory. Keep relative paths. This private kit includes the unmodified R6 scene, original linked art and original sound reference. It requires Blender 4.3.2 on PATH, Bash, g++ with OpenMP, Python 3 with NumPy and FFmpeg with ffprobe and libx264. Work at the archive root. Verify before editing.

```sh
sha256sum --quiet -c SHA256.txt
. ./env
blender -b -t 1 --factory-startup --disable-autoexec study7/Study.blend --python-exit-code 1 -P r3/project.py -- --range 5881 7260 --film example.mp4
```

To change the staging in code, edit study7/lesson.py. Running setup regenerates the study from the unchanged base and overwrites the study scene and reference frames. Preserve any manual study edits separately. The renderer evaluates consecutive frame ranges of this one camera. It checks the complete decoded sequence against those renders.

```sh
bash study7/setup.sh
bash study7/render.sh
```

The matching compiled renderer is built on demand. Renderer and font notices are in r3. The original full R6 production sources are also in the private [R6 folder](https://drive.google.com/drive/folders/18HMzvwezENGWZwUinwIGvrhQejsvGaI9).
