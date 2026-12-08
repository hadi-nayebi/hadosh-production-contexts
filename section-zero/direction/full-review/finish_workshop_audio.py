"""Repair the workshop score join and restore the original final phoneme of 'way'."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.io import wavfile

from continue_direction_audio import commit_audio
from dryfit import read_audio
from finish_workshop_cues import PICTURE, ROOT
from repair_848 import AAC, RATE, ff, pcm

OUT = ROOT / 'Section-Zero-Direction-Workshop-Clean.mp4'
SCORE = ROOT / 'scopes-0' / 'score.mp3'
DRY = ROOT / 'cont-takes' / '30.wav'

def ramp(t, start, end):
    return .5-.5*np.cos(np.pi*np.clip((t-start)/(end-start),0,1))

def window(t, start, full, end, stop):
    return ramp(t,start,full)*(1-ramp(t,end,stop))

def cover_score(raw,t,score,offsets,transition,envelope,gain):
    # Both sides of these inherited edits match the same instrumental stem.
    # Bridge the two positions inside the pauses between narration lines.
    old_position,new_position=[np.rint((t+offset)*RATE).astype(int) for offset in offsets]
    blend=ramp(t,*transition)[:,None]
    bed=gain*((1-blend)*score[old_position]+blend*score[new_position])
    w=window(t,*envelope)[:,None]
    return raw*(1-w)+bed*w

def restore_ending(raw,t,score):
    dry=read_audio(DRY).mean(1)
    source_sample=np.rint((t-186.37)*RATE).astype(int)
    anchor=(t>192.16)&(t<192.282)
    reference=dry[source_sample[anchor]]
    narration_gain=float(np.dot(raw[anchor].mean(1),reference)/np.dot(reference,reference))
    assert .68<narration_gain<1.16
    existing=ramp(t,192.30-220/RATE,192.30)
    extension=(1-ramp(t,192.438,192.50))*existing
    continuation=dry[np.clip(source_sample,0,len(dry)-1)]*(source_sample<len(dry))
    # Restore decay from the exact existing take. Blend the quiet interval
    # to the incoming score so the edit cannot leave an old-take fragment.
    raw=raw+continuation[:,None]*extension[:,None]*narration_gain
    w=window(t,192.49,192.64,193.61,193.795)[:,None]
    source_position=np.rint((t+1.56675)*RATE).astype(int)
    bed=score[source_position]*.0248
    out=raw*(1-w)+bed*w
    print('Tail gain',round(narration_gain,4))
    return out

def make_patch(score,folder,span,repair):
    start,stop=[round(t*RATE/AAC)*AAC for t in span]
    t=(np.arange(stop-start)+start)/RATE
    raw=pcm(PICTURE,start,stop)
    fixed=repair(raw,t,score).astype(np.float32)
    assert np.array_equal(raw[:128],fixed[:128]) and np.array_equal(raw[-128:],fixed[-128:])
    assert abs(fixed).max()<.85
    wave=folder/f'workshop-{start}.wav'
    wavfile.write(wave,RATE,fixed)
    encoded=wave.with_suffix('.m4a')
    ff('-i',wave,'-c:a','aac','-b:a','256k',encoded)
    return start,stop,encoded

if __name__=='__main__':
    score=read_audio(SCORE)
    with TemporaryDirectory() as working:
        folder=Path(working)
        repairs=[
            ((119.88,121.40), lambda raw,t,stem:cover_score(raw,t,stem,
                (2.2,2.9),(120.24,120.93),(120.02,120.30,120.89,121.23),.0248)),
            ((135.98,137.18), lambda raw,t,stem:cover_score(raw,t,stem,
                (2.9,3.5),(136.26,136.84),(136.08,136.27,136.81,137.12),.0253)),
            ((192.12,193.85), restore_ending),
        ]
        patches=[make_patch(score,folder,span,repair) for span,repair in repairs]
        commit_audio(PICTURE,patches,OUT)
        print([(a/RATE,b/RATE) for a,b,_ in patches])
