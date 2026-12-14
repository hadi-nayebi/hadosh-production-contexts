# Section Zero · Inside the computer

**How would you turn a word into numbers?** This review edit runs 13m 50.9s. It contains 124 beats and 24,927 frames at 1280 × 720, 30 fps. The map stays inside the computer through the last question.

## Play

[Open the branch player](https://hadi-nayebi.github.io/section-zero/?branch=codex%2Fsection-zero-in-the-computer&scene=project.json&review=0). Reload to pick up the latest revision. Check the short commit ID on screen. The beat menu jumps directly to a shot. A link can also take a beat ID or seconds, such as [&t=B018](https://hadi-nayebi.github.io/section-zero/?branch=codex%2Fsection-zero-in-the-computer&scene=project.json&review=0&t=B018). The Pages launcher loads this branch’s files individually and hands them to this same HTML compiler. The first visit downloads the project.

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

## Check the editable source

Run `node tools/check.cjs` to check the clock and registered paths or `node tools/check.cjs --files` for the active file list. The HTML player needs no build step. Production edits belong solely in a scene JSON file or under `assets/`. The launcher and player stay fixed across film edits.

## Review limits

- 102 beats use retained speech. 22 beats use motion, written language and music for a total of 120 seconds. The last audible voice ends at roughly 12:35.73. Run the check to list the exact visual-only IDs. Their narration fields supply optional reading text. The existing B055 recording names concept space early.
- The opening uses layered artwork and a projective move. The tilt uses separate registered poses for nine elements. Boat rotations use discrete views. The CRT is a projected triangle mesh. Some angles require new artwork.
- The map and prediction values illustrate a teaching example. The diagram does not report measurements from a running model. The 12,288 figure applies to the 175B GPT-3 model. See [Brown et al., table 2.1](https://arxiv.org/abs/2005.14165) and [Vaswani et al.](https://arxiv.org/abs/1706.03762).
- Frame continuity, seek tests and audio comparisons do not replace a full listening pass or editorial approval.
