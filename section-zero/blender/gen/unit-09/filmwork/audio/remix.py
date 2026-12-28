#!/usr/bin/env python3
"""Rebuild the Unit 9 stereo dialogue mix from its relative per-cue WAV files.
Run python3 remix.py to verify the supplied mix. For a new mix, use
python3 remix.py --write rebuilt.wav. Existing outputs are protected.
The 30 fps frame count, 48 kHz clock and cue placement live in timing.json.
"""
from pathlib import Path
import argparse, hashlib, json, wave
HERE = Path(__file__).resolve().parent


def require(ok, why):
    if not ok:
        raise ValueError(why)


def prepare(doc):
    hz, n, fps = (doc[k] for k in ('sample_rate', 'samples', 'fps'))
    require(hz == 48000 and fps == 30 and n == doc['frames'] * 1600, 'timeline sample count')
    require(abs(doc['duration']*hz - n) < .001, 'duration')
    mix = bytearray(n * 6)
    previous_end, previous_pcm = 0, 0
    for cue in doc['cues']:
        key = cue['id']
        require(previous_end <= cue['start'] < cue['end'] <= doc['duration'], key + ' overlapping speech')
        previous_end = cue['end']
        words = cue['words']
        if cue['text'] is None:
            require(not words, key + ' silent cue carries words')
            continue
        require(' '.join(w['word'] for w in words) == cue['text'], key + ' transcript mismatch')
        past = cue['start']
        for word in words:
            require(past <= word['start'] <= word['end'] <= cue['end'], key + ' invalid word order')
            past = word['end']
        source = (HERE / cue['file']).resolve()
        require(source.is_relative_to(HERE), key + ' sound must be local')
        with wave.open(str(source), 'rb') as audio:
            require(audio.getframerate() == hz and audio.getnchannels() == 1 and audio.getsampwidth() == 3, key + ' expected 48 kHz 24-bit mono')
            data = audio.readframes(audio.getnframes())
        start = cue['file_start_sample']
        end = start + len(data) // 3
        require(previous_pcm <= start < end <= n, key + ' file overrun or collision')
        require(start <= round(cue['start']*hz) < round(cue['end']*hz) <= end, key + ' speech outside sound')
        previous_pcm = end
        for byte in range(3):
            # Copy the same three bytes into both channels without requantization.
            mix[start*6+byte:end*6:6] = data[byte::3]
            mix[start*6+byte+3:end*6:6] = data[byte::3]
    for cue in doc['cues']:
        if cue['text'] is None:
            first, end = round(cue['start']*hz), round(cue['end']*hz)
            require(not any(mix[6*first:6*end]), cue['id'] + ' silence overwritten')
    return mix


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', type=Path, help='Write a new stereo WAV instead of checking Dialogue.wav.')
    args = parser.parse_args()
    doc = json.loads((HERE / 'timing.json').read_text())
    mix = prepare(doc)
    if args.write:
        with args.write.open('xb') as output, wave.open(output, 'wb') as w:
            w.setparams((2, 3, 48000, 0, 'NONE', 'not compressed'))
            w.writeframes(mix)
    else:
        with wave.open(str(HERE/'Dialogue.wav'), 'rb') as w:
            require(w.getparams()[:4] == (2, 3, 48000, doc['samples']), 'master format')
            require(w.readframes(w.getnframes()) == mix, 'master audio differs from local takes')
    print('Verified', len(doc['cues']), 'cues,', doc['frames'], 'frames,', doc['samples'], 'samples per channel')
    print('PCM SHA-256', hashlib.sha256(mix).hexdigest())


if __name__ == '__main__':
    main()
