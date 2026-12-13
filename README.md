# 3.2 Quadrillion Tokens · Claude "scale" cut

A new cut of the published Quadrillion explainer, built as a system rather than a single video file:

| Layer | Where | What it holds |
|---|---|---|
| Player (video-agnostic) | `engine/player.js`, `engine/index.html` | Draws any film described in JSON: plates, stages with a camera, text, paths, token flocks. Knows nothing about this film. |
| Decisions (video-specific) | `video.json`, `units/*/direction.json`, `cues.json`, `assets/audio/cues.json` | Every timing, position, word, camera move and mix decision. |
| Assets (video-specific) | `assets/` | Blender renders (plates and sequences), sprites, fonts, narration, score stems. |

Iterate by changing the JSON (or the authoring scripts that write it) and the assets, then re-render.

## Watch it in a browser
```
python3 -m http.server 8000 --bind 127.0.0.1
```
Open `http://127.0.0.1:8000/engine/index.html` and click the film to play it from the start with sound.

## Rebuild
```
python3 tools/author/u1.py && python3 tools/author/u2.py && python3 tools/author/u3.py && python3 tools/author/u4.py
python3 tools/qa/layout.py u1 && python3 tools/qa/load.py u1      # and u2, u3, u4
python3 tools/qa/drift.py u1 u2 u3 u4                             # text printed on objects stays safe and large through every camera frame
python3 tools/audio/mix.py                                         # writes assets/audio/mix.wav and reviews/audio-table.md
python3 tools/qa/contrast.py                                       # WCAG contrast of every label, measured on rendered frames
python3 tools/qa/preflight.py                                      # must pass: no placeholders, no missing or stale files, nothing private
node tools/render.mjs --out renders/quadrillion-claude-scale.mp4   # frames, then the MP4 with the mix (about an hour on 4 CPU cores)
python3 tools/qa/gate_frames.py renders/quadrillion-claude-scale.mp4 reviews/r3-evidence   # contact sheets, phone view, seams, still stretches
```
Blender scripts that make every plate and sequence are in `tools/blender/` (Blender 5.3, Cycles).

## Read first
- `plan/DIRECTOR.md`: the idea, the style, the beat sheet and the reasons behind each choice.
- `plan/facts.md`: every number in the film and its source.
- `reviews/`: the review gate, the measured audio table and the evidence frames.
- `AGENTS.md`: how agents work on this branch, and the HQ.json conversation.
