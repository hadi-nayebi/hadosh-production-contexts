import argparse
import json
from pathlib import Path

import numpy as np
from scipy.signal import correlate

from continue_direction import level, pcm, soften, RATE
from render_revision import BASE_FRAMES

parser=argparse.ArgumentParser(description='Check each dry voice against its actual encoded cue.')
parser.add_argument('render',type=Path)
parser.add_argument('master',type=Path)
args=parser.parse_args()
path=args.render
master=args.master
root=Path(__file__).parent
plan=json.loads(path.with_suffix('.timing.json').read_text())
reference=level(pcm(master,297.9,300.9))
patch=BASE_FRAMES/30
result={}
for beat,p in plan.items():
    dry=pcm(root/'takes'/f'voice{beat}.wav',p['source_start'],p['source_end']).copy()
    soften(dry,round(.021*RATE))
    gain=min(.77/max(.001, abs(dry).max()),reference/max(.001,level(dry)))
    dry=dry.mean(axis=1)*gain
    onset=patch+p['offset']+p['voice_start']
    search=.045
    window=pcm(path,onset-search,onset+len(dry)/RATE+search).mean(axis=1)
    corr=correlate(window,dry,mode='valid',method='fft')
    offset=int(np.argmax(corr))
    actual=window[offset:offset+len(dry)]
    assert len(actual)==len(dry)
    lag=(offset-round(search*RATE))/RATE
    similarity=float(np.corrcoef(actual,dry)[0,1])
    result[beat]={'cue_lag_milliseconds':round(lag*1000,2),'dry_vs_render_voice_corr':round(similarity,5)}
assert all(abs(x['cue_lag_milliseconds'])<7 and x['dry_vs_render_voice_corr']>.88 for x in result.values()),result
print(json.dumps(result,indent=2))
