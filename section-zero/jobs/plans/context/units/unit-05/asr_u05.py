#!/usr/bin/env python3
"""Unit 5 ASR word times on the SCREEN clock: staging measurement copy work/u04-staging (muse/sz-next 92fbad7 for B049-B056
fragments except LAYER-B055-4 pulse e27f304), capture2 --audio-only --audio-range 312 372; faster-whisper small.en word
timestamps; screen time = 312 + word time. Output groundtruth/words.json."""
import json, subprocess, numpy as np, os
H = os.path.dirname(os.path.abspath(__file__))
MIX = os.path.expanduser('~/workspace/section-zero/polish/work/u05-pdf/mix.wav')
raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', MIX, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.float32)
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
segs, _ = m.transcribe(a, word_timestamps=True, beam_size=1, language='en')
W = [{'w': w.word.strip(), 't0': round(312 + w.start, 2), 't1': round(312 + w.end, 2)} for s in segs for w in s.words]
json.dump(W, open(os.path.join(H, 'groundtruth', 'words.json'), 'w'), indent=0)
print(' '.join(f"{w['t0']}:{w['w']}" for w in W))
