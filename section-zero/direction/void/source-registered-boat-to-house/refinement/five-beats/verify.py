"""Verify the revised export against the exact preceding cut."""
import json, hashlib, subprocess, sys
from pathlib import Path
import numpy as np
from verify_recut import frames, packets, streams, aud
from assemble_recut import new_time
from scipy.signal import correlate
from continue_direction import RATE, pcm
from build import D, END, PATCHES

original, revised=map(Path, sys.argv[1:3])
subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(revised),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
v,a=streams(revised)
n=round(END*30)
assert v['r_frame_rate']=='30/1' and int(v['nb_frames'])==n
assert abs(float(a['duration'])-END)<.003
assert sorted(int(q['pts']) for q in packets(revised,'v:0'))==list(range(0,512*n,512))
protected=[(0.,new_time(77)),(new_time(82),new_time(85)),(new_time(87),new_time(89))]
kept=0
for x,y in protected:
    count=round((y-x)*30)
    assert frames(original,x,count)==frames(revised,x,count),(x,y)
    kept+=count
audio=json.loads((D/'audio-verify.json').read_text())
p=packets(original,'a:0');q=packets(revised,'a:0')
assert len(p)==len(q),(len(p),len(q))
changed=set()
for row in audio.values():changed.update(range(row['packet_start'],row['packet_end_exclusive']))
for i,(left,right) in enumerate(zip(p,q)):
    assert left['pts']==right['pts'],i
    if i not in changed:assert left['data_hash']==right['data_hash'],i
for id,r in PATCHES.items():
    start=r['source_start']+.28
    dt=min(3.,r['source_end']-start-.12)
    dry=pcm(D/'assets'/f'{id}.wav',start,start+dt).mean(axis=1)[::6]
    cue=r['start']+r['voice_start']+.28
    actual=aud(revised,cue-.1,dt+.2).mean(axis=1)[::6]
    lag=int(np.argmax(correlate(actual,dry,mode='valid',method='fft')))
    fitted=actual[lag:lag+len(dry)]
    match=float(np.corrcoef(fitted,dry)[0,1])
    assert match>.79 and abs(lag/(RATE/6)-.1)<.03,(id,match,lag)
    audio[id]['voice_correlation']=round(match,4)
    audio[id]['voice_offset_seconds']=round(lag/(RATE/6)-.1,5)

print(json.dumps((out:={'decoded':True,'section_seconds':END,'unchanged_picture_frames':kept,
                       'unchanged_audio_packets':len(p)-len(changed),'patches':audio,
                       'sha256':hashlib.file_digest(revised.open('rb'),'sha256').hexdigest()}),indent=2))
(D/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
