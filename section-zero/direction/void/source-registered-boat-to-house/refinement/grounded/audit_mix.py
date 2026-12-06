"""Match the selected dry voices to the actual early and late audio cues."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.signal import correlate

from continue_direction import level, pcm, soften, RATE
from render_revision import BASE_FRAMES
from prefix_audio import SPEECH_START,STEMS,find_word_tail

parser=argparse.ArgumentParser()
parser.add_argument('render',type=Path)
parser.add_argument('master',type=Path)
args=parser.parse_args()
root=Path(__file__).parent
plan=json.loads(args.render.with_suffix('.timing.json').read_text())
before=json.loads((root/'prefix-patches.json').read_text())
voice=json.loads((root/'voice-timing.json').read_text())
reference=level(pcm(args.master,297.9,300.9))
patch=BASE_FRAMES/30
result={}

def track(key,index,source_start,source_end,onset,short_fade):
    dry=pcm(root/'takes'/f'voice{index}.wav',source_start,source_end).copy()
    soften(dry,round(short_fade*RATE))
    gain=min(.77/max(.001,abs(dry).max()),reference/max(.001,level(dry)))
    dry=dry.mean(axis=1)*gain
    radius=.060
    window=pcm(args.render,onset-radius,onset+len(dry)/RATE+radius).mean(axis=1)
    corr=correlate(window,dry,mode='valid',method='fft')
    offset=int(np.argmax(corr))
    actual=window[offset:offset+len(dry)]
    lag=(offset-round(radius*RATE))/RATE
    similarity=float(np.corrcoef(actual,dry)[0,1])
    assert abs(lag)<.009 and similarity>.90,(key,lag,similarity)
    result[key]={'cue_lag_milliseconds':round(lag*1000,2),
                 'dry_vs_render_voice_corr':round(similarity,5)}

for k,p in before.items():
    index=STEMS[k]
    recognized=voice[str(index)]
    end=find_word_tail(recognized,p['line'])
    track(k,index,max(0.,recognized[0]['start']-.12),min(end+.23,p.get('manual_end',100.0)),
          p['start']+SPEECH_START[k],.019)
for k,p in plan.items():
    track(k,k,p['source_start'],p['source_end'],patch+p['offset']+p['voice_start'],.021)
print(json.dumps(result,indent=2))
