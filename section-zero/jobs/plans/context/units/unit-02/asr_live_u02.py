#!/usr/bin/env python3
"""Unit 2 ASR word timings on the LIVE v97 clock (UPDF-99-U02-1600, 2026-12-13).
Clips = work/u234-99/liveclock.json (default MIXED voice, B009..B021). Screen time of a word =
clip t0 + word time - sourceStart. Clips whose file is byte-identical to the one in
groundtruth/ASR_WORDS.json reuse those word times (shifted to the live t0); changed files
(B015 ravi-b015, B019 ravi-b019) are transcribed fresh with faster-whisper small.en word timestamps.
Also records real file duration and overlap with the next clip (t0 + dur - sourceStart > next t0).
Output groundtruth/ASR_WORDS_LIVE.json."""
import json, os, hashlib, subprocess, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); PO = os.path.expanduser('~/workspace/section-zero/polish')
LC = json.load(open(PO + '/work/u234-99/liveclock.json'))
S = PO + '/work/audio-layer/live/system/scenes/'
OLD = {a['clip']: a for a in json.load(open(H + '/groundtruth/ASR_WORDS.json'))}
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
def pcm(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'quiet', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                        capture_output=True).stdout, np.float32)
rows = [r for r in LC if r['beat'] and 'B009' <= r['beat'] <= 'B021']
m = None; out = []
for r in rows:
    p = S + r['src']; a = pcm(p); dur = len(a) / 16000; ss = r.get('sourceStart', 0) or 0
    o = OLD.get(r['default']); reuse = o and os.path.exists(PO + '/' + o['src']) and sha(PO + '/' + o['src']) == sha(p)
    if reuse:   # old words were clip_start + file time (no sourceStart in alt-wt) -> file time -> live screen
        words = [{'w': w['w'], 's': round(r['t0'] + (w['s'] - o['clip_start']) - ss, 3),
                  'e': round(r['t0'] + (w['e'] - o['clip_start']) - ss, 3)} for w in o['words']]
        how = 'reused groundtruth/ASR_WORDS.json (same file sha1), shifted to live t0'
    else:
        if m is None:
            from faster_whisper import WhisperModel
            m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
        segs, _ = m.transcribe(a, word_timestamps=True, beam_size=5, language='en')
        words = [{'w': w.word.strip(), 's': round(r['t0'] + w.start - ss, 3), 'e': round(r['t0'] + w.end - ss, 3)} for s in segs for w in s.words]
        how = 'fresh faster-whisper small.en word timestamps (file changed since v3)'
    out.append(dict(beat=r['beat'], clip=r['clip'], asset=r['default'], voice=r['default_voice'], src=r['src'], t0=r['t0'],
                    t1=r['t1'], sourceStart=ss, dur=round(dur, 3), real_end=round(r['t0'] + dur - ss, 3), how=how, words=words))
    print(r['beat'], r['default'], round(dur, 3), '|', ' '.join(w['w'] for w in words), flush=True)
for a, b in zip(out, out[1:]):
    a['next_t0'] = b['t0']; a['overlap_s'] = round(max(0.0, a['real_end'] - b['t0']), 3)
json.dump(out, open(H + '/groundtruth/ASR_WORDS_LIVE.json', 'w'), indent=1)
