# Editing this film

The source of truth is the project on the current branch. For film edits, the entire diff must be limited to these two locations within this project.

- A named file under `assets/` for sound, a still, a mesh, a pose or an effect.
- `video.json` or a scene JSON file referenced by its units, including layer fragments. Use these for text, narration selection, captions, coordinates, camera, animation, speed, colors, sound cues, variants and timing.

If a film request cannot fit those locations, leave the compiler unchanged. Explain the limitation before considering a separate generic compiler change. Do not generate a new timeline from scripts, modify rendered pixels, serve a movie file as a layer or input, flatten a shot into a sequence, or keep another edit list that can override the active JSON. Never change the Pages adapter for a shot. The web and local players both consume this directory.

Check the actual file diff against the parent, the project dependency graph, the relevant motion and adjacent beats, and any changed sound. Verify the selected revision on the branch. Review from the branch URL in README.md. An offline copy, successful decode, screenshot or completed job count alone does not establish that the public player or the full performance works.
