import argparse
import json
from pathlib import Path
import subprocess as sp

from faster_whisper import WhisperModel
import numpy as np

parser=argparse.ArgumentParser()
parser.add_argument('beats',nargs='*',type=int)
parser.add_argument('--encoded',type=Path)
parser.add_argument('--before',action='store_true')
args=parser.parse_args()
root=Path(__file__).parent
model=WhisperModel('/tmp/pc-asr-model',device='cpu',compute_type='int8',cpu_threads=4)
def audio(path,cut=()):
    raw=sp.check_output(['ffmpeg','-v','error',*cut,'-i',str(path),
                         '-vn','-ac','1','-ar','16000','-f','f32le','-'])
    return np.frombuffer(raw,dtype='<f4')
def review(sound):
    segments,_=model.transcribe(sound,language='en',beam_size=5,word_timestamps=True,
                                condition_on_previous_text=False)
    return [dict(word=w.word.strip(),start=float(w.start),end=float(w.end),conf=float(w.probability))
            for s in segments for w in s.words]
if args.before:
    source=Path('/workspace/scratch/5ab3a3ccfdc9/Section-Zero-Computer-Refined.mp4')
    for t in (258.,267.,274.,281.,291.):
        print(t,' '.join(w['word'] for w in review(audio(source,('-ss',str(t),'-t','8.4')))),flush=True)
    raise SystemExit(0)
timing_path=root/('encoded-speech.json' if args.encoded else 'voice-timing.json')
d=json.loads(timing_path.read_text()) if timing_path.exists() else {}
plan=(json.loads(args.encoded.with_suffix('.timing.json').read_text()) if args.encoded else None)
patch_keys={57:'57',64:'64',65:'65',167:'67b',68:'68'}
patches=json.loads((root/'prefix-patches.json').read_text()) if args.encoded else {}
for k in args.beats or ([*patch_keys,*range(74,94)] if args.encoded else range(74,94)):
    if args.encoded:
        if k in patch_keys:
            p=patches[patch_keys[k]]
            onset,length=p['start'],p['duration']
        else:
            p=plan[str(k)]
            onset,length=8029/30+p['offset'],p['seconds']
        source=audio(args.encoded,('-ss',str(onset),'-t',str(length)))
    else:
        source=audio(root/'takes'/f'voice{k}.wav')
    words=review(source)
    d[str(k)]=words
    print(k,' '.join(w['word'] for w in words),flush=True)
    timing_path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
