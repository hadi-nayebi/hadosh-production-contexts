"""Word timings for the delivered unit audio (free local faster-whisper base.en, word timestamps).
  python words.py /tmp/gt/u5.wav out.json
Frames at 30 fps (frame = round(t*30)+1, film frames are 1-based)."""
import sys, json
from faster_whisper import WhisperModel
m = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=2)
import wave, numpy as np
w_=wave.open(sys.argv[1]); a=np.frombuffer(w_.readframes(w_.getnframes()),'<i2').astype('float32')/32768
segs, _ = m.transcribe(a, beam_size=5, word_timestamps=True, vad_filter=False, language='en')
out = []
for s in segs:
    for w in s.words:
        out.append(dict(w=w.word.strip(), t0=round(w.start, 3), t1=round(w.end, 3),
                        f0=int(round(w.start * 30)) + 1, f1=int(round(w.end * 30)) + 1))
json.dump(out, open(sys.argv[2], 'w'), indent=0)
print(len(out), 'words')
