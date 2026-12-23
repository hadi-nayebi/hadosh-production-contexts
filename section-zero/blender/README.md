# Direction · Inside a language model

**Hadosh Academy · Section Zero · Units 1–6 · Cut 16**  
8 minutes 39.1 seconds · 15,572 frames · 30 fps · 1280 × 720

How can a model turn a word into numbers and keep something of its meaning? Start with a canoe and a kayak on a workbench. Give each a number, add two more dimensions, then follow thirteen arrows inside the computer to see what the boats have in common. A small step toward a houseboat leads to a cluster of homes.

**Cut 16 (Dec 23, 2026):** Sound and encode only; picture timing is unchanged. The background music no longer drops at the Unit 1→2 join: Unit 2's score now enters at 42.0 s under Unit 1's own fade-out (1 s equal-power crossfade), and each unit's music is still one untouched run of its own score. Unit 2's picture is back at its rendered brightness (Cut 15 had darkened it by about 1.15 levels). **Cut 15 (Dec 23, 2026):** Units 1 and 2 are locked by Hadi. Unit 2 is the Ravi FINAL (2,748 frames, 91.6 s); Units 3–6 start 34 frames earlier than in Cut 14 and are otherwise unchanged. **Cut 14 (Dec 22, 2026):** Unit 1 is Hadi's locked Ravi FINAL (45.2 s). The LANGUAGE MODELS sign now stays on the back bench for the rest of the film. Read [AGENTS.md](AGENTS.md) before changing anything.

## Open the project

Download and extract the entire source snapshot. Open **Direction-Cut-16.blend** in Blender 4.3.2. Keep the folders beside the project. The upper track links six editable 3D scenes. The lower track plays the finished 48 kHz stereo mix. The individual project files below open as picture scenes. The master holds their sound.

| Unit | Master frames | Open to change a shot |
|---|---:|---|
| 1 · Workshop | 1–1,356 | [Atelier.blend](opening/workshop/Atelier.blend) |
| 2 · One number | 1,357–4,104 | [Picture-02-FINAL.blend](opening/Picture-02-FINAL.blend) |
| 3 · The plane | 4,105–8,249 | [Picture-03.blend](opening/Picture-03.blend) |
| 4 · The third number | 8,250–10,157 | [Picture-04.blend](opening/Picture-04.blend) |
| 5 · Inside the computer | 10,158–13,232 | [Direction-05.blend](unit-05/Direction-05.blend) |
| 6 · A step toward house | 13,233–15,572 | [Direction-06.blend](unit-06/Direction-06.blend) |

Read the [transcript](Guide/Transcript.md), search the [cue sheet](Guide/Cues.csv) or use the [optional subtitles](Guide/Direction-Cut-16.srt). The time and frame columns in the cue sheet let you move between the full film and one scene.

## Make a first edit

Open Unit 5 in a working copy. Go to local frame 2,460, which is master frame 12,617 at 07:00.533. Select **Name • boatness**. Try changing its color. For a one-frame edit, key the original color at 2,459 and 2,461. Save and reopen the master. Two linked files under unit-05/actions contain the bending curves. Keep both in place. To edit those curves locally, make the linked actions local in your working copy or regenerate the standalone scene with the [Unit 5 builder](unit-05/README.md).

For the houseboat comparison, see the [Unit 6 notes](unit-06/README.md).

## Render a preview or the film

The included tools use Linux, Python 3.11 or later, NumPy, Blender 4.3.2, FFmpeg and ffprobe 7.1.6, g++ with C++17 and zlib development headers. Run each command from the extracted project folder. Verify the original before changing it. Use new output names.

```sh
python3 verify.py
python3 Guide/locate.py --find "what makes a boat a boat"
python3 render.py 5 preview.mp4 --start 2401 --end 2430 --sound
python3 render.py all film.mp4 --sound
```

A full render requires considerably more time and disk space than a preview. With **all**, the start and end arguments are master frames. With a unit number they are local frames. Both endpoints are included.

The [workshop](opening/workshop/README.md), [tabletop](opening/README.md) and [arrow renderer](unit-05/light/README.md) document the production techniques. The film combines Cycles, a CPU mesh pass, focus and glow. Native Blender previews can differ in lighting and edge treatment. Fresh Cycles noise and a new encode can change pixels or bytes.

The stereo track in Audio comes from the finished cut. Each FLAC segment begins at a frame boundary. The production copy retains the isolated speech and music. Scripts for replacing those recordings are optional. Rendering with the included stereo track needs no private asset, sign-in or cloud service.

## Credits

Section Zero by Hadi Nayebi, Hadosh Academy. The story and picture adaptation follow [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Font licenses accompany the fonts. The teaching-material license does not grant rights to clone the speaker’s voice or redistribute isolated recordings.

For short previews across a cut, run `python3 test_join.py` to check frame order, timing and stereo duration with unequal clip lengths.

## Continue the project

[production.json](production.json) defines the picture order, scene paths, local lengths, cue counts, render methods, chapter names and audio segments. The renderer and both Blender timelines calculate frame ranges from it. An ordinary scene uses the `native` renderer with an empty `script` field. The `export` method takes a custom Blender worker. The historical workshop and tabletop methods preserve the original lighting.

Run `python3 test_extension.py` to try a temporary extra slot in isolation. The test leaves this edition intact. To verify the finished movie against this source, run `python3 verify.py --film /path/to/film.mp4`. See [the build guide](BUILD.md) for the delivery checks.
