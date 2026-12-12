# Section Zero · Inside the computer

**How would you turn a word into numbers?** This review edit runs 13m 50.9s. It contains 124 beats and 24,927 frames at 1280 × 720, 30 fps. The map stays inside the computer through the last question.

## Play

Open `index.html` in desktop Chromium. Click **Open project folder**, select the folder that contains this file, then press **Play**. On a local HTTP server the project loads directly. WebGL must be available. Space or K toggles playback. Arrow keys seek five seconds. Home restarts the timeline. CC turns on the optional beat text.

Use `?view=halo` for the alternate fourth-dimension view. With no parameter, the player uses the selection in `two-photographs.json`. The switches, their options and the edits they apply are in that file.

## Edit

Start with `video.json`. Its units array is the running order. Beat numbers are stable editorial identifiers, so the order can differ from numerical order. Old scene files outside this dependency graph belong to earlier cuts.

| Start | Editable file | Picture |
| --- | --- | --- |
| 0:00 | [one-number-workshop.json](one-number-workshop.json) | Room, dictionary and one number |
| 2:01 | [two-coordinate-tray.json](two-coordinate-tray.json) | Tilt, size, history and thirteen rays |
| 3:58 | [third-axis-workshop.json](third-axis-workshop.json) and [scenes](scenes/) | Speed, suspended grid, cutter and houseboat |
| 5:00 | [inside-the-crt.json](inside-the-crt.json) | Camera move through the screen |
| 5:07 | [two-photographs.json](two-photographs.json) | Two memories, fourth direction, fan and halo |
| 6:10 | [purpose-and-house.json](purpose-and-house.json) | Rolling properties, purpose, house |
| 7:14 | [thirteen-homes.json](thirteen-homes.json) | Homes, materials and concepts |
| 8:56 | [sphere-and-languages.json](sphere-and-languages.json) | Stems, return to thirteen, languages |
| 10:07 | [definition-and-highway.json](definition-and-highway.json) | Definitions, token neighborhoods, the suffix |
| 11:25 | [one-crossing.json](one-crossing.json) | A story and a prompt |
| 12:14 | [attention-and-prediction.json](attention-and-prediction.json) | Bank, attention, prediction and Section One |

Times above are rounded down. The exact clock comes from JSON. Each beat uses global `startFrame` and `endFrameExclusive`. Scene animation keys and audio ranges use local seconds. Adjust the unit duration and corresponding frame boundaries together when retiming.

- To move the first memory, edit `root.children[0].display.items[2].keys.p` in `two-photographs.json`. Each position is in stage pixels. Change the Y component of the keyed positions to lower or lift it.
- To replace the photograph, change its `asset` ID or replace the file identified by `assets.registered-flat-photo.src` in `video.json`. The two photographs are fixed keepsakes. Replacing the depicted scene does not automatically reshoot a photograph.
- To edit voice or music, change the scene's audio nodes. The first photograph's speech node is `B049-speech` in `editable-sound-mix`. Its file, timing and volume are independent. For captions, set the beat's `caption` or edit its fallback `narration`. Global appearance and startup visibility live in `video.json`.
- Reload after editing. Local-folder playback requires selecting the folder again. Never edit an encoded export.

## Check and capture

Run these commands from the project directory with Node.js, Chromium and FFmpeg with libx264 and AAC. The check has no package dependencies. For rendering, install Playwright and its browser or point the CHROMIUM environment variable at a compatible browser binary.

```sh
node tools/check.cjs
npm install --no-save --no-package-lock playwright@1.62.1
npx playwright install chromium
node tools/render.cjs review.mp4
```

A short render across the computer transition is `node tools/render.cjs test.mp4 9210 9270`. The optional frame interval excludes its upper bound. A final query argument selects a variant, for example `node tools/render.cjs angle.mp4 10700 11000 view=halo`. Choose a new destination each time. Writes are local. The capture tool blocks external dependencies, advances the player one frame at a time and mixes its Web Audio graph offline. Rendering time, font metrics and encoded bytes can vary between machines.

`node tools/check.cjs --files` lists the active dependency graph. It contains 1,182 files, including 1,150 registered media and geometry files. The portable bundle also includes this readme and the two tools. No previous movie is required.

## Review limits

- 102 beats use retained speech. 22 beats use motion, written language and music for a total of 120 seconds. The last audible voice ends at roughly 12:35.73. Run the check to list the exact visual-only IDs. Their narration fields supply optional reading text. The existing B055 recording names concept space early.
- The opening uses layered artwork and a projective move. The tilt uses separate registered poses for nine elements. Boat rotations use discrete views. The CRT is a projected triangle mesh. Some angles require new artwork.
- The map and prediction values illustrate a teaching example. The diagram does not report measurements from a running model. The 12,288 figure applies to the 175B GPT-3 model. See [Brown et al., table 2.1](https://arxiv.org/abs/2005.14165) and [Vaswani et al.](https://arxiv.org/abs/1706.03762).
- Frame continuity, seek tests and audio comparisons do not replace a full listening pass or editorial approval.
