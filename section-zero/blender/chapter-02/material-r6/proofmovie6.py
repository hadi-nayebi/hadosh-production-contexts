"""Compare the listening excerpt with its window from the issued chapter."""
import numpy as np, json,subprocess as sp
from pathlib import Path as P
from join6 import MOVIE,QA,digest
f=P('out6/Direction-Chapter-02-R6-Brick.mp4')
def extract(p,video):
 cmd=['ffmpeg','-threads','2','-v','error','-nostdin','-xerror']
 if p==MOVIE:cmd+=['-ss','161']
 cmd+=['-i',str(p),'-t','115']
 args=['-an','-filter_threads','1','-vf','scale=320:180:flags=area,format=gray','-f','rawvideo']if video else ['-vn','-ac','1','-ar','16000','-f','s16le']
 return np.frombuffer(sp.check_output(cmd+args+['-']),np.uint8 if video else '<i2')
a,b=extract(MOVIE,False),extract(f,False)
assert len(a)==len(b)==16000*115
def corr(u,v):
 return np.corrcoef(u,v)[0,1]
cc=min(corr(u,v)for u,v in zip(a.reshape(-1,16000),b.reshape(-1,16000)))
assert cc>.97
x,y=extract(MOVIE,True),extract(f,True)
assert len(x)==len(y)==320*180*115*30
err=max(np.abs(p.astype('f')-q).mean(1).max()for p,q in zip(np.array_split(x.reshape(-1,320*180),115),np.array_split(y.reshape(-1,320*180),115)))
assert err<1.0
report=dict(first_frame=4831,frames=3450,seconds=115,min_audio_corr=float(cc),max_frame_mean_luma_error_320x180=float(err),source=digest(MOVIE),file=digest(f))
(QA/'excerpt.json').write_text(json.dumps(report,indent=2));print(report)
