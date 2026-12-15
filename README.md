# 3.2 Quadrillion Tokens · Claude "scale" cut

A new cut of the published Quadrillion explainer, built as a system rather than a single video file.

| Layer | Where | What it holds |
|---|---|---|
| Compiler (video-agnostic) | `engine/compiler.js`, `engine/audio.js`, `engine/player.js`, `engine/index.html` | Draws and mixes any film described in JSON: 2D nodes (text, typewriter, split-flap, counter, tiles, bars, arcs, waveform, images, gradients), a 3D space with a camera (swarms, panels, 3D labels, lines), word-anchored time, and the sound mix. It knows nothing about this film. |
| Decisions (video-specific) | `video.json`, `units/world.json`, `units/a1..a4.json`, `cues.json` | Every word, timing, position, camera key, style token, beat and mix decision, each with its `why`. Times are written as words of the narration (`@L17.cognitive+0.2`), so moving a pause moves everything after it. |
| Assets (video-specific) | `assets/`, listed in `assets/manifest.json` | Blender plates and sprites, fonts, the voice clips, the score stems, and the foley (`assets/audio/sfx`, made by `tools/audio/foley.py` from physical models and timed from the unit JSON). Each file has its sha256 and its reason. |

Every change is a JSON field or an asset. Nothing is generated: the JSON is written by hand and is the only
place a decision lives. Tools only make assets (`tools/blender`, `tools/sprites`, `tools/voice`, `tools/audio`, `tools/assets`) or measure (`tools/qa`).

## Watch it in a browser
On the web, through the Section Zero player page (the same launcher Muse uses, pointed at this branch):
https://hadi-nayebi.github.io/section-zero/?branch=quadrillions/claude-scale&scene=quadrillion.json&review=0

The launcher loads `section-zero/muse-polish/system/compiler/v2/live.js` from this branch at its newest commit, and that adapter
loads this branch's own `engine/` and `video.json` from the same commit (`section-zero/muse-polish/system/scenes/quadrillion.json`
only names them). So the page always plays exactly what is on the branch; nothing is copied.

Locally:
```
python3 -m http.server 8000 --bind 127.0.0.1
```
Open `http://127.0.0.1:8000/engine/index.html`. The player (`engine/player.js`, video-agnostic) loads the JSON and assets, mixes the sound in the browser, and plays with play/pause, seek and full screen (space, arrows, F). `?from=SECONDS` starts elsewhere.

## Check and render
```
python3 tools/assets/manifest.py                                   # after any asset change
python3 tools/qa/preflight.py                                      # must pass: hashes, why fields, ids, times, nothing private
node tools/render.mjs --quiet --qa qa/text.json --every 0.25       # log every readable text at every quarter second
python3 tools/qa/text_check.py qa/text.json --out reviews/r4-text.md   # size, title-safe, overlaps
node tools/render.mjs --sound renders/mix.wav                      # the mix and its loudness report
node tools/render.mjs --out renders/quadrillion-claude-scale.mp4   # the film (about 35 minutes on 4 CPU cores)
python3 tools/qa/contrast.py renders/quadrillion-claude-scale.mp4 --out reviews/r4-contrast.md
python3 tools/qa/gate_frames.py renders/quadrillion-claude-scale.mp4 reviews/r4-evidence
python3 tools/qa/audio_report.py renders/quadrillion-claude-scale.mp4 --out reviews/r4-audio.md   # loudness on the MP4, separation per line, frame and effect
```

## Read first
- `plan/DIRECTOR.md`: the idea, the style and the arc, and where each decision is recorded.
- `plan/facts.md`: every number and example on screen, and its source.
- `reviews/r4-weaknesses.md`: the 100 weaknesses of round 3 and how each was fixed.
- `reviews/r4-gate.md`: the review gate for this cut.
- `AGENTS.md`: how agents work on this branch, and the HQ.json conversation.
