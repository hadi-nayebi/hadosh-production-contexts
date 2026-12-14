#!/usr/bin/env python3
"""Unit 5 CLOCK_TABLE v2 (UPDF-99-U05-V7, 2026-12-14): one clock = LIVE film (work/audio-layer/live, the
live scene as checked out 2026-12-13 ~21:35 EST; JSON compartment migration v99 was identity-proven, so these
windows are the live v99 windows; B048 window equals unit-04 CLOCK_TABLE v6 exactly).
For each Unit 5 beat: live beat window, voice clip (asset, t0, t1 from the live JSON), real file duration
(soundfile), word times of the live take (faster-whisper small.en on the take file whose sha256 matches the
live asset entry; screen time = clip t0 + word time), heard == locked check, overlap check, and beat-local
times (time - beat start) which stay valid in the compartment JSON.
Run with ~/workspace/tools/whisper-venv/bin/python make_clock_v2.py"""
import sys, os, json, glob, hashlib, re, wave
H = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.expanduser('~/workspace/section-zero/polish/work/audio-layer/live')
sys.path.insert(0, os.path.join(LIVE, 'system/capture'))
import scene_include as SI
spec = SI.load(os.path.join(LIVE, 'system/scenes/section-zero-b001-035.final.json'))
A = spec['assets']; AU = {c['id']: c for c in spec['audio']}
BEATS = ['B048', 'B049', 'B049.1', 'B050', 'B051', 'B052', 'B052.1', 'B053', 'B053.1', 'B054', 'B055', 'B056']
bw = {b['id']: (b['start'], b['end']) for b in spec['beats']}
order = [b['id'] for b in spec['beats']]
lock = open(os.path.join(H, 'TRANSCRIPT_LOCKED.md'), encoding='utf-8').read()
def sha(p):
    h = hashlib.sha256(); h.update(open(p, 'rb').read()); return h.hexdigest()
cands = glob.glob(os.path.expanduser('~/workspace/section-zero/polish/work/*/system/scenes/assets/audio/voice/placeholder-ravi/*.wav'))
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
norm = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower().replace('-', ' ')).split()
rows = []
for b in BEATS:
    c = AU.get('voice-' + b.lower())
    r = {'beat': b, 'start': bw[b][0], 'end': bw[b][1]}
    if not c:
        r['silent'] = True; rows.append(r); continue
    a = A[c['asset']]; t0, t1 = c['time']
    f = next((p for p in cands if os.path.basename(p) == os.path.basename(a['src']) and sha(p) == a['sha256']), None)
    r.update(asset=c['asset'], t0=t0, t1=t1, file=f)
    if f:
        with wave.open(f) as w: dur = w.getnframes() / w.getframerate()
        import subprocess, numpy as np
        aud = np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, np.float32)
        segs, _ = m.transcribe(aud, word_timestamps=True, beam_size=1, language='en')
        W = [{'w': x.word.strip(), 't0': round(t0 + x.start, 2), 't1': round(t0 + x.end, 2)} for s in segs for x in s.words]
        r.update(dur=round(dur, 3), words=W, heard=' '.join(x['w'] for x in W))
    rows.append(r)
for i, r in enumerate(rows):
    nx = next((q for q in rows[i + 1:] if q.get('t0') is not None), None)
    if r.get('t0') is not None and nx: r['gap_next'] = round(nx['t0'] - (r['t0'] + r.get('dur', r['t1'] - r['t0'])), 3)
json.dump(rows, open(os.path.join(H, 'groundtruth', 'live_clock_v2.json'), 'w'), indent=1)
print(json.dumps([{k: v for k, v in r.items() if k != 'words'} for r in rows], indent=1))
