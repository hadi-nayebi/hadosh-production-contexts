"""Compare encoded narration positions with the source stems without using their transcript."""
import json
import numpy as np
import subprocess
import sys
from scipy import signal
from pathlib import Path
rows=json.load(open('review-word-timing.json'))[1:]
rate=12000
def wave(path):
    fresh=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ar',str(rate),'-ac','1','-f','f32le','-'])
    return np.frombuffer(fresh,dtype='<f4')
track=wave(sys.argv[1])
reports=[]
for b in rows:
    k=b['beat']
    stem=wave(f'voice{k}.wav')
    i=round((b['start']-.15)*rate)
    chunk=track[i:i+len(stem)+round(.30*rate)]
    c=signal.correlate(chunk,stem,method='fft',mode='valid')
    pos=c.argmax()
    cc=np.corrcoef(stem,chunk[pos:pos+len(stem)])[0,1]
    offset=(pos/rate)-.15
    reports.append({'beat':k,'lag_ms':round(offset*1000,1),'corr':round(cc,5)})
assert max(abs(r['lag_ms']) for r in reports)<5,reports
assert min(r['corr'] for r in reports)>.92,reports
print(f"{len(reports)} final narration stems correlated with encoded mix. Maximum delay {max(abs(r['lag_ms']) for r in reports):.1f} ms; minimum correlation {min(r['corr'] for r in reports):.4f}.")
if len(sys.argv)>2:
    Path(sys.argv[2]).write_text(json.dumps(reports,indent=2))
