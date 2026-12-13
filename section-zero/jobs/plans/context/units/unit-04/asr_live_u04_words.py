#!/usr/bin/env python3
"""Unit 4 v6: word-timed ASR (faster-whisper small.en, word_timestamps) of the LIVE v97 default-mode takes B035.1-B048,
placed on the live clock from work/u234-99/liveclock.json (t0 + word time). Writes live_words_u04.json next to this file.
Used for: sentence split times inside multi-panel beats (P1/P2, P3/P4, P5/P6, P11/P12, P13, P14/P15, P17) and the
heard-vs-locked wording check. usage: ~/workspace/tools/whisper-venv/bin/python asr_live_u04_words.py"""
import json, os, subprocess, numpy as np
from faster_whisper import WhisperModel
H = os.path.dirname(os.path.abspath(__file__))
W = os.path.expanduser('~/workspace/section-zero/polish/work')
L = W + '/audio-layer/live/system/scenes'
rows = [r for r in json.load(open(W + '/u234-99/liveclock.json')) if r['clip'] in (
    'voice-035-1', 'voice-b036', 'voice-b037', 'voice-b038', 'voice-b039', 'voice-b040', 'voice-b041', 'voice-b042',
    'voice-b043', 'voice-b044', 'voice-b045', 'voice-b046', 'voice-b047', 'voice-b048')]
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
out = []
for r in rows:
    p = os.path.join(L, r['src'])
    a = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(a, np.float32)
    segs, _ = m.transcribe(x, beam_size=5, language='en', word_timestamps=True)
    words = [dict(w=w.word.strip(), s=round(r['t0'] + w.start, 3), e=round(r['t0'] + w.end, 3)) for s in segs for w in s.words]
    beat = r['beat'] or 'B0' + r['clip'][-2:]
    o = dict(beat=beat, clip=r['clip'], voice=r['default_voice'], src=r['src'], t0=r['t0'], t1=r['t1'], dur=round(len(x) / 16000, 3),
             asr=' '.join(w['w'] for w in words), words=words)
    out.append(o); print(beat, o['dur'], words[0]['s'] if words else None, words[-1]['e'] if words else None, '|', o['asr'], flush=True)
json.dump(out, open(H + '/live_words_u04.json', 'w'), indent=1)
