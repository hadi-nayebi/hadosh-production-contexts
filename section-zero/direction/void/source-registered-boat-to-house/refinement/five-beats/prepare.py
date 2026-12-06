"""Check the new readings and align their word cues without changing picture durations."""
import json, re, difflib, subprocess
import numpy as np
from pathlib import Path
from faster_whisper import WhisperModel

D=Path(__file__).resolve().parent
REMAP={'053':None,'090':'77','092':'79','098':'85','103':'89'}
lines=json.loads((D/'lines.json').read_text())
plan=json.loads((D.parent/'rel/timeline.json').read_text())
earliest=json.loads((D.parent/'ground/prefix-audit.json').read_text())['49']
m=WhisperModel('base.en',device='cpu',compute_type='int8',download_root='/tmp/sz-doc-asr',local_files_only=True,cpu_threads=4)

def simple(x):
    return re.sub('[^a-z]','',x.lower()).replace('bothness','boatness')

patches={}
for id,target in REMAP.items():
    file=D/'assets'/f'{id}.wav'
    raw_audio=subprocess.check_output(["ffmpeg","-v","error","-i",str(file),"-ar","16000","-ac","1","-f","f32le","-"])
    seg,_=m.transcribe(np.frombuffer(raw_audio,"<f4"),word_timestamps=True,language='en',beam_size=5,condition_on_previous_text=False)
    heard=[w for s in seg for w in s.words]
    got=''.join(w.word for w in heard).strip()
    print(id,heard[0].start,heard[-1].end,got,flush=True)
    want=lines[id].split()
    match=difflib.SequenceMatcher(None,[simple(w) for w in want],[simple(w.word) for w in heard],autojunk=False)
    mapping={a+i:b+i for a,b,k in match.get_matching_blocks() for i in range(k)}
    assert len(mapping)>=.79*len(want) and (len(want)-1 in mapping),(id,got)
    first=heard[mapping[min(mapping)]]; last=heard[mapping[len(want)-1]]
    raw=max(0.,first.start-.08)
    candidate=plan.get(target)
    duration=candidate['seconds'] if candidate else earliest['duration']
    voice=.52
    end=last.end+.12
    assert voice+end-raw<=duration-.26,(id,voice+end-raw,duration)
    start=round((8029/30+candidate['offset'] if candidate else earliest['start'])*30)/30
    patch={'line':lines[id],'beat':target,'start':start,'seconds':duration,'voice_start':voice,
           'source_start':raw,'source_end':end,'recognized':got}
    if candidate:
        words=[{'word':t,'start':heard[mapping[i]].start-raw+voice,
                 'end':heard[mapping[i]].end-raw+voice} for i,t in enumerate(want) if i in mapping]
        candidate.update({k:patch[k] for k in ('line','voice_start','source_start','source_end')},words=words)
    patches[id]=patch
(D/'patches.json').write_text(json.dumps(patches,indent=2)+'\n')
(D/'timeline.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False)+'\n')
