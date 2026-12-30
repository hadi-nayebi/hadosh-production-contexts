# Chapter 2 · continuous sound

Blender reads one file, `sound/Chapter2.wav`. Each of the 11,608 pictures at 30 fps spans 1,600 stereo samples at 48 kHz. Sample zero corresponds to program sample 16,240,000. The end is sample 18,572,800 exclusive.

## What changed

The earlier program carried two music edits under the narration. Its recording skipped forward 128,000 samples around 0:08.4 and another 556,800 around 1:24.4. The pickup near 1:26 also changed gain. The incoming music near 2:51.8 had faded down against a different tail. Preserving those packets in one file preserved the problems.

The new bed follows samples 3,534,662 through 22,107,462 exclusive of the supplied workshop recording in one pass. It uses slow level automation independent of speech, edit points and former unit boundaries. Chapter 1's outgoing sound carries over the first 2.45 seconds. A short stereo reverb return supports the original recording's quiet release around 3:06 without stopping the source. The end follows the recording into the next part of the original program. There is no fade to silence at the chapter boundary.

The dry purpose pickup and the dry narration from 2:51.8 onward remain at the recorded sample positions. For the other early speech, the original project contained a combined mix. The recovered narration uses the known recording to suppress the previous score in overlapping spectral windows. Quiet traces of the old mix or codec may remain. No words were generated or retimed.

## Edit the levels

Use Python 3.11 or later, NumPy, FFmpeg and FFprobe. Run commands from the project root. Keep the source recordings private.

1. Edit `sound/gain.json`. Each record targets `voice`, `score` or `mix`. Choose an event from `sound/cues.csv` or supply integer `start_sample` and exclusive `stop_sample`. Use disjoint windows.
2. Run `python3 sound/mix.py --plan` and inspect the affected intervals. Run `python3 sound/mix.py` to apply them. A missing WAV is built from the lossless master. Subsequent changes touch only the affected samples.
3. Reopen the scene or reload the sound. Rebuild the scene for an updated receipt or new markers. Use lossless export after editing audio. Reset the edits to `[]` and run the mixer to restore the supplied revision.

For example, this attenuates the music under one line.

```json
[{"track":"score","event":"B056/01","gain_db":-2,"fade_samples":4800}]
```

The 97 cues include 45 original timing records and 52 listening estimates. Check the waveform before cutting close to an estimated syllable. The 100 navigation markers are independent of audio timing.

## Verify the revision

* `python3 sound/verify.py` tests regeneration from the lossless baseline, sample edits on all three tracks, undo, recovery and the encoded listening copy. See `sound/checks.json`.
* `python3 sound/continuity.py` checks the unedited master against both stems, all 95 speech events against the previous mix, the music against the recording and the decoded AAC around 15 transitions. See `sound/continuity.json`. It checks the entire chapter for dropouts. Direct phase comparisons exclude the opening carry and the reverb return.
* `python3 sound/rebuild.py` independently regenerates the stems and master into temporary storage and compares all samples, including both effects. This additional check uses SciPy. The reference environment used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and FFmpeg 7.1.6. Decoder and numerical differences on another platform may change low bits.
* `python3 sound/packet_audio.py --verify film.mp4` checks the muxed listening version against its expected AAC payload, packet timestamps and WAV. Append `--exact` for ALAC. The AAC decoder can expose 512 padding samples after the declared duration. The movie timescale is 48,000 and excludes that padding.
* `python3 sound/packet_audio.py --encode` generates a new listening copy and packet receipt from the unchanged WAV. Use this only when deliberately replacing the listening copy. A different encoder may change the packet hashes.

## Source and review notes

`media/Workshop.mp3` is the project recording `workshop-underscore.mp3`. Its SHA-256 matches the reference in the original sphere mix. `media/Approved.flac` preserves the previous R8 program excerpt. `media/Narration.flac`, `media/Bed.flac` and `media/Continuous.flac` are the two new full-length stems and their exact 16-bit sum. `stems.json` gives hashes and provenance. `sources.json` inventories the earlier archives. `editorial.md` describes the earlier picture and audio review.

The listening review covered the encoded soundtrack in overlapping excerpts, the solo bed and speech at the repaired joins, and four seconds on each side of both outer boundaries using the adjoining program sources. The level stayed at −14.9 LUFS integrated. The new WAV and AAC reached −1.4 dBTP. In an independent mux check, ALAC matched every WAV sample. The viewing copy had 43.65 dB signal-to-error ratio. Music remains audible alone in the two designated score passages.
