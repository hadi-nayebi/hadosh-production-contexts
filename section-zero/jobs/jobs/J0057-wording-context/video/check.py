#!/usr/bin/env python3
# J0057 check: ASR every master/new segment of the FINAL mp4 vs expected words; gaps; loudness
import os, sys, json, re, subprocess, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spec import *
os.environ['HF_HOME'] = '/home/hatch/workspace/tools/hf'
from faster_whisper import WhisperModel
import numpy as np
OUT = os.path.dirname(os.path.abspath(__file__))
F = f'{OUT}/J0057_wording_review_in_context_720p.mp4'
TL = json.load(open(f'{OUT}/timeline.json'))
aud = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', F, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'],
                                   capture_output=True).stdout, np.float32)
m = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=1)
norm = lambda s: re.sub(r"[^a-z0-9' ]", " ", s.lower().replace('’', "'").replace('-', ' ')).split()
rows = []
for b in TL:
    B = BLOCKS[b['block']]
    for s, si in zip(B['segs'], b['segs']):
        if s['t'] == 'master':
            exp = ' '.join(BEATS[k]['narr'] for k in sorted(BEATS) if s['a'] <= k <= s['z'] and BEATS[k]['s'] is not None)
            kind = 'cut ' + s['a'] + '-' + s['z']
        elif s['t'] == 'new':
            exp = s['text']; kind = 'new ' + s['beat'] + ' ' + s['src']
        else:
            continue
        a, z = si['start'] / 30, (si['start'] + si['frames']) / 30
        segs, _ = m.transcribe(aud[int(a * 16000):int(z * 16000)], beam_size=5, language='en')
        got = ' '.join(x.text.strip() for x in segs)
        e, g = norm(exp), norm(got)
        sm = difflib.SequenceMatcher(None, e, g)
        match = sum(bl.size for bl in sm.get_matching_blocks()) / max(1, len(e))
        miss = [w for op, i1, i2, j1, j2 in sm.get_opcodes() if op in ('replace', 'delete') for w in e[i1:i2]]
        rows.append(dict(block=b['block'], seg=kind, at=f"{int(a // 60)}:{a % 60:05.2f}", match=round(match, 3),
                         missing=miss[:12], asr=got))
        print(b['block'], kind, rows[-1]['at'], rows[-1]['match'], miss[:12], flush=True)
json.dump(rows, open(f'{OUT}/check_asr.json', 'w'), indent=1)
