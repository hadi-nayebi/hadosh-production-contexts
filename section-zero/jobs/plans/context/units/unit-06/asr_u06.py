#!/usr/bin/env python3
"""Unit 6 ASR word times on the SCREEN clock. Staging fragments b056-060/b061-065 (blob-exact to muse/sz-next fc85c6d per stage
state.json) place each Ravi placeholder take from its file start at audio_runs time[0]; so screen time = clip start + word time in
the take. faster-whisper small.en word timestamps on each take (assets/audio/voice/placeholder-ravi/B0NN_ravi.wav, staging copy
work/u04-staging). Output groundtruth/words.json (each word carries its beat)."""
import json, subprocess, numpy as np, os
H = os.path.dirname(os.path.abspath(__file__))
S = os.path.expanduser('~/workspace/section-zero/polish/work/u04-staging/system/scenes/')
CLIPS = {}
for f in ('b056-060.json', 'b061-065.json'):
    d = json.load(open(S + 'section-zero/' + f))
    for v in d['audio_runs'].values():
        for a in v: CLIPS[a['id'][6:].upper()] = (a['time'][0], S + d['assets'][a['asset']]['src'])
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
W = []
for b in sorted(CLIPS):
    if b < 'B057': continue
    t0, wav = CLIPS[b]
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(raw, np.float32), word_timestamps=True, beam_size=1, language='en')
    for s in segs:
        for w in s.words: W.append({'beat': b, 'w': w.word.strip(), 't0': round(t0 + w.start, 2), 't1': round(t0 + w.end, 2)})
    print(b, ' '.join(f"{w['t0']}:{w['w']}" for w in W if w['beat'] == b))
json.dump(W, open(os.path.join(H, 'groundtruth', 'words.json'), 'w'), indent=0)
