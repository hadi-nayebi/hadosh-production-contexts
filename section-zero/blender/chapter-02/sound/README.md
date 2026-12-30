# Chapter 2 · sound and clock

Run from the project directory with Python 3.11+, NumPy and FFmpeg. The Blender file reads one portable stereo WAV. Each picture at 30 fps spans 1,600 stereo sample frames at 48 kHz. Picture 1 begins at local sample zero, program sample 16,240,000. Picture 11,608 ends at local 18,572,800 exclusive.

* Run `python3 sound/mix.py` before opening the scene if the WAV is absent. Reload the sound or reopen the file after editing. Rebuild the scene for a fresh audio receipt or marker changes.
* Edit `sound/gain.json`. Each edit specifies a named event or integer start and exclusive stop samples. Use disjoint windows. Example
  ```json
  [{"track":"mix","start_sample":6689603,"stop_sample":6713597,"gain_db":-2,"fade_samples":480}]
  ```
* Run `python3 sound/mix.py --plan`, then `python3 sound/mix.py`. The first run reads the lossless approved program excerpt. Later edits replace only the affected ranges. Reset to `[]` and repeat for the original mix. No picture work is needed.
* `cues.csv` distinguishes 45 original timing records from 52 listening estimates. Use waveform inspection before relying on an estimated speech boundary. Edit `markers.csv` for navigation, independently of sample edits. Scene markers never bind a camera.
* `stems.json` identifies recovered voice and score windows and prior processing. `mix` is available throughout. `voice` and `score` use additive level changes from the separate sources within verified windows. Earlier narration and music are combined except for the purpose pickup. Mastering and codec residue remain. This is unsuitable for fully isolating a speaker.
* `sources.json` inventories source material. `media/Approved.flac` holds the signed 16-bit continuous decode of the supplied R8 program, samples [16240000,34812800). No additional cuts or crossfades apply. Original approved AAC packets in `media/Listening.m4a` are usable only for the unchanged mix. Their decoder state differs slightly at playback. Use ALAC from the generated WAV for exact PCM.
* Run `python3 sound/verify.py` for independent regeneration, edits, undo, corruption checks and AAC comparison. Run `python3 sound/packet_audio.py --verify film.mp4 --exact` against a lossless delivery. Omit `--exact` when measuring AAC differences. The archived test result is in `checks.json`.
