# Round 4 · Architecture audit of the round 3 build, and the target

Spec (Hadi, Dec 13 and the Section Zero rules): a video-agnostic HTML compiler; a video-specific JSON layer that
holds every decision; an asset layer (visual, audio, anything else) the JSON pulls in. Every change is either an
asset change or a JSON field change. The JSON is as complete as possible, so nothing is left to chance.

## Verdict on round 3: partly compliant

| Requirement | Round 3 | Gap |
|---|---|---|
| Video-agnostic compiler | `engine/player.js` is generic (no film names) | Vocabulary too small to express the film without generators (W010) |
| Every decision in JSON | `units/*/direction.json` existed, but was **generated** by `tools/author/u1–u4.py` | Decisions lived in Python; a JSON edit would be overwritten (W001) |
| Edits are JSON or asset changes | Changing a beat meant editing Python and regenerating | Violated (W001, W002) |
| Times | Baked seconds | Any voice change broke all keys (W002) |
| Sound | `tools/audio/mix.py` (numpy, ffmpeg) wrote `mix.wav`; the compiler only played it | The mix was outside the compiler (W003) |
| Labels on moving objects | Screen positions computed at authoring time | Drifted with the camera (W004) |
| Style | Literals repeated in four scripts | No style tokens (W005) |
| Decisions documented | `plan/DIRECTOR.md` apart from the data | No `why` per decision, no beats in data (W006, W007) |
| Asset provenance | Blender scripts only | No manifest with parameters and hashes (W008) |
| Depth when the camera moves | Flat 2D plates panned and zoomed | No generic 3D layer (W009) |

## Target (round 4), built before any shot work

1. **One source.** `video.json` + `units/*/direction.json` + `cues.json` are written by hand and are the only
   place a decision lives. `tools/author/` is deleted. Tools only measure (QA) or make assets (Blender, voice cuts).
2. **Word-anchored time.** Any string that starts with `@` is a time: `@L17.physical-0.1`, `@L17.end+0.3`,
   `@N29.post.start`. The compiler resolves it from `cues.json` at load. Lines are placed by a chain
   (`after`, `gap`, `why`), so moving one pause moves every key after it.
3. **Style tokens.** `style.palette` (`$amber`), `style.type` tiers (`"type": "title"`), `style.motion`
   (signature ease, the three durations, stagger, spring). Nodes reference names, not literals.
4. **Beats.** `video.json.beats[]`: id, lines, idea, what the viewer sees, the transformation into the next beat,
   energy, `why`. QA fails a beat without its fields.
5. **Generic 3D.** `space3d`: a perspective camera from JSON tracks, depth fog and focus, and entities placed in
   3D: `swarm` (instanced sprites that move between formations: cube, grid, stream along a path, text, ring,
   scatter), `panel` (any 2D node tree placed on a camera-facing card in 3D), `label3d` (type anchored to a 3D
   point, projected every frame), `line3d` (draw-on paths). Labels can no longer drift.
6. **Animation vocabulary.** Generic 2D nodes: `counter`, `typewriter`, `flap` (split-flap), `bars`,
   `waveform`, `arcs` (weighted connections), `gear`, plus `stagger` and `spring` on any track.
7. **Sound in the compiler.** `engine/audio.js` mixes with an OfflineAudioContext from `video.json.audio`:
   voice clips placed by the cue chain and loudness-matched; score stems with bar-line edits; ducking from the
   voice schedule; automation; effects; ITU BS.1770 loudness to −14 LUFS with a true-peak limiter at −1 dBTP.
   The MP4 render takes picture and sound from the same compile.
8. **Asset manifest.** `assets/manifest.json`: every file, its source (script + parameters, or delivery),
   sha256, and why it exists. QA checks hashes and that every asset the JSON names is in the manifest.
