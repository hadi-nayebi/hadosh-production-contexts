#!/usr/bin/env python3
"""Unit 2 ASR word timings on the SCREEN clock: each voice clip the scene plays (work/alt-wt fragments
b006-010/b011-015/b016-020/b021-025, audio[] time[0]) transcribed with faster-whisper small.en word timestamps,
screen time = clip start + word time. Output groundtruth/ASR_WORDS.json. Clip sources: /tmp/u2voices.json."""
import json, subprocess, numpy as np, os
from faster_whisper import WhisperModel
H = os.path.dirname(os.path.abspath(__file__))
V = json.load(open('/tmp/u2voices.json'))
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
out = []
for cid, t0, path, ok in V:
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', path, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    segs, _ = m.transcribe(a, word_timestamps=True, beam_size=1, language='en')
    words = [{'w': w.word.strip(), 's': round(t0 + w.start, 3), 'e': round(t0 + w.end, 3)} for s in segs for w in s.words]
    out.append({'clip': cid, 'clip_start': t0, 'src': os.path.relpath(path, os.path.expanduser('~/workspace/section-zero/polish')), 'dur': round(len(a) / 16000, 3), 'words': words})
    print(cid, ' '.join(w['w'] for w in words), flush=True)
json.dump(out, open(os.path.join(H, 'groundtruth', 'ASR_WORDS.json'), 'w'), indent=1)
