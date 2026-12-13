import json, os, subprocess, numpy as np
from faster_whisper import WhisperModel
L = os.path.expanduser('~/workspace/section-zero/polish/work/audio-layer/live/system/scenes')
rows = json.load(open(os.path.expanduser('~/workspace/section-zero/polish/work/u234-99/liveclock.json')))
rows = [r for r in rows if 122 < r['t0'] < 265]
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=1)
out = []
for r in rows:
    p = os.path.join(L, r['src'])
    if not os.path.exists(p): p = os.path.join(os.path.dirname(L), r['src'])
    a = subprocess.run(['ffmpeg','-v','quiet','-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    x = np.frombuffer(a, np.float32)
    segs, _ = m.transcribe(x, beam_size=5, language='en', word_timestamps=True)
    words = []
    for s in segs:
        for w in s.words: words.append([w.word.strip(), round(w.start,3), round(w.end,3)])
    r2 = dict(r, file=p, dur=len(x)/16000, asr=' '.join(w[0] for w in words), words=words)
    out.append(r2); print(r['clip'], round(r2['dur'],3), r2['asr'], flush=True)
    json.dump(out, open('/tmp/u03v5/asr_words.json','w'), indent=1)
