# Section Zero · Direction

**How would you turn a word into numbers?** is the 12:16.033 Direction cut of the Hadosh Academy workshop. It runs for 22,081 frames at 30 fps on a 1280 × 720 stage. The 105 active beats run from the opening workshop to the river.

## Preview

Open this directory from a checkout of the public production repository on the Codex branch `section-zero/opening-1d`. In Chrome or Chromium, open `index.html`, click **Open project folder**, and select this directory containing `video.json` and `assets/`. For the portable Drive ZIP, extract the whole package and follow the same steps. The branch delivery requires all runtime assets to be committed locally under `assets/`. Click **Play**. Space or K toggles playback. Left and right seek five seconds. Home goes to the start. A local HTTP server can serve the extracted directory directly, including its assets.

The HTML is the reusable compiler. This film's scene order, timing, compositions, keyframes, projected cameras and mix are in JSON. The asset directory contains the separate artwork, poses, meshes and sound files. The full MP4 is a render of the project.

## Scene files

| Beats | JSON | Passage |
| --- | --- | --- |
| 1–20 | `one-number-workshop.json` | Opening, dictionary, and one number |
| 21–35 | `two-coordinate-tray.json` | Flat tray, size and history, radial map |
| 36–47 | `third-axis-workshop.json`, with layer files in `scenes/` | Speed, third axis, and why purpose needs another direction |
| 48 | `inside-the-crt.json` | Move past the tray to the CRT glass |
| 49–56 | `boats-and-boatness.json` | Two photographs, measurement axes, and the shared boat direction |
| 57–68 and 71–80 | `purpose-house-and-concepts.json` | Boat purposes, houseboat, the house neighborhood, and the English concept map |
| 81–87 | `families-and-shared-language-atlas.json` | Concept families, twelve languages, and the dictionary handoff |
| 88–99 | `dictionary-tokens-and-text-calculator.json` | Definitions, tokens, phrases, sentences, paragraphs, chapters, book |
| 100–105 | `recap-and-model-width.json` | Local neighborhoods and 12,288 dimensions |
| 106–107 | `window-and-river.json` | Bank in two contexts, the workshop return, and the river |

The source cut retired beats 69 and 70. Their numbers remain reserved in the editorial sequence.

## Editing

`video.json` orders the scene groups, gives the viewport and frame rate, and registers shared assets. A scene's `beats` array gives the editorial text and exact global frame ranges. Its `cues` and layer times are local to that scene group. Each interval includes its starting frame and ends before its ending frame. The opening also maps scene-local time onto older approved picture keyframes using `visualTimeline`.

Each layer has a stable `id`. Edit `box` to change its rectangle, `tracks` to change motion or visibility, or `asset` to swap a registered prop. Track keys contain time in seconds, value, and optionally an easing mode. `quad` keys project the four corners in clockwise order from top left. `mesh` reads the registered model and a camera track. `shape` stores points and stroke styles, and `text` stores individual labels. Registered view sequences keep set, tray, shadows, and vessel poses independently replaceable. Still photos serve as on-screen props in the computer recall.

Each beat has an individual WAV in `assets/narration/`. In its scene, the matching `Bnnn-speech` layer sets when it is heard. `editable-sound-mix` also contains the independent music and the original camera shutter cues. The river scene uses the closing narration without an added water effect. `sourceStart` sets the trim inside an asset. `gain` sets its level. No voice, music, or effect is baked into a picture asset.

The opening and workshop preserve older registered artwork. The computer passage and the closing camera move were reconstructed as layers from the archived source assets and the approved cut. They can be revised by editing the corresponding scene data.
