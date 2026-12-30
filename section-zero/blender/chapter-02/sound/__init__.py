"""Direction Chapter 2. One native sound strip, cues and optional navigation."""
from __future__ import annotations

import csv
import hashlib
import json
import os
from pathlib import Path
import wave

HERE = Path(__file__).resolve().parent
LABEL = 'Concept Space · continuous mix'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    return json.loads((HERE / name).read_text(encoding='utf8'))


def clock():
    spec = read('../chapter.json')
    rate, fps = spec['rate'], spec['fps']
    require(rate % fps == 0, 'Fractional audio block')
    block = rate // fps
    count = spec['frames'] * block
    require((rate, fps, spec['channels'], count, spec['program_offset']) ==
            (48000, 30, 2, 18572800, 10150), 'Re-conform source before changing chapter time')
    return spec, block, count


def wav_hash(path):
    spec, _, count = clock()
    h = hashlib.sha256()
    with wave.open(str(path), 'rb') as file:
        require(file.getparams()[:4] == (2, 2, spec['rate'], count), 'Unexpected mix format or length')
        remaining = count
        while remaining:
            block = min(remaining, spec['rate'] * 4)
            data = file.readframes(block)
            require(len(data) == block * 4, 'Truncated PCM')
            h.update(data)
            remaining -= block
    return h.hexdigest()


def navigation():
    with (HERE / 'markers.csv').open(encoding='utf8', newline='') as fp:
        return [(int(row['frame']), row['label']) for row in csv.DictReader(fp)]


def cues():
    with (HERE / 'cues.csv').open(encoding='utf8', newline='') as fp:
        rows = list(csv.DictReader(fp))
    for row in rows:
        for key in ('start_sample', 'stop_sample'):
            row[key] = int(row[key])
    return sorted(rows, key=lambda row: (row['start_sample'], row['event']))


def build(scene, blend_path=None, markers=None):
    """Bind the generated WAV to the saved scene. No picture strips or camera switches.

    Supply the final .blend path when exporting outside the chapter root.
    When creating a new file use save_as_mainfile(..., relative_remap=False).
    """
    import bpy
    spec, block, count = clock()
    require(scene.frame_start == 1 and scene.frame_end == spec['frames']
            and scene.render.fps == spec['fps'] and scene.render.fps_base == 1,
            'Set the full chapter clock before binding sound')
    audio = HERE / 'Chapter2.wav'
    digest = wav_hash(audio)
    receipt = read('mix.json')
    require(receipt['pcm_sha256'] == digest, 'Mix receipt mismatch. Run python3 sound/mix.py')
    require(receipt['edits'] == read('gain.json'), 'Gain changes pending. Run python3 sound/mix.py')
    base = Path(blend_path).resolve().parent if blend_path else HERE.parent
    path = '//' + Path(os.path.relpath(audio, base)).as_posix()
    sequences = scene.sequence_editor_create().sequences
    require(len(sequences) == 0, 'Sound must bind once to an empty sequence editor')
    strip = sequences.new_sound(LABEL, str(audio), 1, 1)
    strip.sound.filepath = path
    strip.show_waveform = True
    strip.volume = 1.0
    require(strip.frame_final_start == 1 and strip.frame_final_end == spec['frames'] + 1,
            'Sound must exactly cover the chapter')
    scene.render.ffmpeg.audio_mixrate = spec['rate']
    scene.render.ffmpeg.audio_channels = 'STEREO'
    scene.render.ffmpeg.audio_codec = 'AAC'
    scene.render.ffmpeg.audio_bitrate = 192
    scene.render.use_sequencer = False
    scene['audio_pcm_sha256'] = digest
    scene['samples_per_picture'] = block
    scene['audio_samples_per_channel'] = count
    scene['audio_program_start_sample'] = spec['program_offset'] * block
    scene['audio_cue_count'] = len(cues())
    if markers is None:
        markers = spec.get('markers', True)
    if markers:
        for frame, label in navigation():
            scene.timeline_markers.new(label, frame=frame)
    return strip
