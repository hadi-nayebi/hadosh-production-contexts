---
name: align-beat-narration
description: Add or replace Section Zero narration in unit JSON, extract word timings from the recorded take, and synchronize graphics in every voice mode.
---

# Align beat narration

Work from `section-zero/muse-polish/system/`. Use an approved existing take that matches the authorized words. Preserve the voice hold. Keep the compiler, unrelated units and source recording unchanged.

## Measure the recording

Use the WAV referenced by the asset, relative to the root scene. For example, verify B042 with these commands.

```sh
take=scenes/assets/audio/voice/placeholder-ravi/B042_ravi.wav
sha256sum "$take"
ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate,channels,duration -of default=nw=1 "$take"
ffmpeg -hide_banner -nostats -i "$take" -af silencedetect=noise=-35dB:d=0.05 -f null -
```

For output such as `silence_end: 0.085` at the head and `silence_start: 5.17` at the tail, use those edges as estimates. If speech reaches a file boundary, use that boundary. Register the unit asset with `src`, `sha256`, `dur_s` and `speech_s` (first speech onset and last speech end in file seconds). B042 is 48 kHz mono, 2.240917 s. Silence detection suggests outer limits only. Inspect quiet consonants on the waveform and listen. Preserve internal pauses. For B042 the stored speech interval is `[0.07,2.08]`. Use the project's audio metadata tool when available and review its diff. Keep approved measurements unless the take or evidence changes.

## Extract word times

Open the exact take in a waveform editor. Set selection units to samples, zoom in, loop the word, and place a label at its audible onset. Divide the sample index by the sample rate. Repeat for each spoken token in transcript order. For a first pass with locally installed faster-whisper and local model weights, set `MODEL_DIR` to the model directory and run the following.

```sh
python3 - "$take" "$MODEL_DIR" <<'PY'
import sys
from faster_whisper import WhisperModel
model = WhisperModel(sys.argv[2], device="cpu", compute_type="int8", local_files_only=True)
segments, _ = model.transcribe(sys.argv[1], language="en", word_timestamps=True, vad_filter=False)
for segment in segments:
    for word in segment.words or []:
        print(f"{word.start:.4f}\t{word.end:.4f}\t{word.word.strip()}")
PY
```

Match repeated words by occurrence. Resolve mismatches by listening. Keep the approved transcript and stable word IDs. Recheck stressed syllables by ear even when automatic text matches.

## Bind the voice and motion

1. Add or update the clip in the owning unit's `audio_runs`. Reuse an included run or mount the new run once in root `audio`. Set `beat` to the beat ID. Example from U04, omitting notes.

   ```json
   {"id":"voice-b042","beat":"B042","asset":"ravi-b042","at":0.06,"gain":0.7236,"voices":{"hadi":null,"ravi":"ravi-b042","previous":null}}
   ```

2. For an untrimmed take under `timing.src`, `at` is the first speech onset in beat seconds. For a trimmed segment see [the B047 split](../edit-video-beats/SKILL.md#worked-split-of-b047). Check the actual take fits the picture window. For `timing.lead_s` and `tail_s`, omit `at`. The compiler derives onset from the default take and sizes the beat for the longest mode. Preserve native speed. When splitting a take, give both independent clips their own source windows. Verify `sourceStart` and `len` on **each** voice override. A bare variant ID can play past a base clip's `len`. Use separate, measured per-beat takes when available.
3. Convert file seconds to beat seconds. For the selected clip after applying the voice mode, use `word.onset_s = clip.time[0] - beat.start + file_word_s - sourceStart` with absent `sourceStart` equal to zero. Store `{id,word,onset_s}` in the beat's `words` array. Recompute after changing the audio. A shared first onset does not guarantee identical internal pacing.
4. For an existing pulse, point its `at` to the word. On B042 the word table places “houseboat” at 0.46 s. The desired peak is 0.605013 s, so the offset is +0.145013 s. With a 0.15 s attack the pulse begins at 0.455013 s. The compiler subtracts attack once.

   ```json
   {"type":"pulse","at":{"beat":"B042","word_id":"B042.w04","offset_s":0.145013},"amount":0.1,"attack":0.15,"release":0.2}
   ```

   Place the pulse in the included unit signals map as `pulse-houseboat-b042` for this example. For example, a legacy picture track can read `{"scale":{"base":1,"add":[{"signal":"pulse-houseboat-b042","out":"scale","gain":1}]}}` when that signal and node share the legacy source clock. A beat-local node receives local seconds, so use local keys for that node. Retain the existing target track on B042. Legacy pulses use the source clock at `timing.src[0]`. For a beat-local `space3d` camera key, use `"at":{"word":"B042.w04","off":0.145013}` in `visual.camera.keys` and verify the ID resolves. For ordinary local keyframes, derive their seconds from the selected word and document the offset. A word table alone animates nothing.

## Check the joins

Resolve both `mixed` and `ravi` through `MuseAudio.applyVoiceMode`. Inspect the actual selected asset, fallbacks, trim, speech edges, gap to the next line and peak frame. A replacement may move later starts by its intended duration change only. Listen and watch through both joins at normal speed, then seek back. Report any missing playback evidence. Follow [verify-video-edits](../verify-video-edits/SKILL.md) for the full comparison.
