import json, os, sys, wave, numpy as np
os.environ['HF_HOME'] = os.path.expanduser('~/workspace/tools/hf')
from faster_whisper import WhisperModel
V = os.path.expanduser('~/workspace/section-zero/polish/pipeline/wt/system/scenes/assets/audio/voice/placeholder-ravi/')
m = WhisperModel('small.en', device='cpu', compute_type='int8')
out = {}
for b in ['B036', 'B037', 'B038', 'B039', 'B040']:
    p = V + b + '_voice.wav'
    import subprocess
    a = np.frombuffer(subprocess.run(['ffmpeg','-v','quiet','-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout, np.float32)
    segs, _ = m.transcribe(a, word_timestamps=True, language='en')
    words = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]
    x, sr = a.astype(float), 16000
    hop = int(sr * 0.005); win = int(sr * 0.02)
    env = [float(np.sqrt(np.mean(x[i:i + win] ** 2))) for i in range(0, len(x) - win, hop)]
    out[b] = {'words': words, 'env': env, 'dur': len(x) / sr}
    print(b, words)
json.dump(out, open(os.path.dirname(__file__) + '/align.json', 'w'))
