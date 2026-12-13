#!/usr/bin/env python3
"""Unit 4 ASR word times on the SCREEN clock: staging mix (u04-staging = staging root + fragments blob-exact to
state.json head 92fbad7, mixed voice) rendered by capture2 --audio-only --audio-range 248 336; faster-whisper small.en
word timestamps; screen time = 248 + word time. Output groundtruth/words.json."""
import json, subprocess, numpy as np, os
from faster_whisper import WhisperModel
H = os.path.dirname(os.path.abspath(__file__))
raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', '/tmp/u04/mix.wav', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.float32)
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
segs, _ = m.transcribe(a, word_timestamps=True, beam_size=1, language='en')
W = [{'w': w.word.strip(), 't0': round(248 + w.start, 2), 't1': round(248 + w.end, 2)} for s in segs for w in s.words]
json.dump(W, open(os.path.join(H, 'groundtruth', 'words.json'), 'w'), indent=0)
for w in W: print(w['t0'], w['w'])
