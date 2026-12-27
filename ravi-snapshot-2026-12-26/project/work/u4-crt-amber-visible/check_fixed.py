#!/usr/bin/env python3
"""Proof: dump spans (amber + 8 shell) and full-res still centre/blob."""
import json, numpy as np, os, sys
from PIL import Image
W=os.path.dirname(os.path.abspath(__file__))
g=json.load(open(os.path.join(W,'dump-fixed/gen.json'))); k=g['keys']; n=g['n_frames']; f0=g['frames'][0]
P=np.fromfile(os.path.join(W,'dump-fixed/gen.pres.u8'),dtype=np.uint8).reshape(n,-1)
def runs(name):
 col=P[:,k.index(name)]; r=[];s=None
 for i,v in enumerate(col):
  f=f0+i
  if v and s is None:s=f
  if not v and s is not None:r.append([s,f-1]);s=None
 if s:r.append([s,f0+n-1])
 return r
ok=True
def check(name,cond,detail=''):
 global ok; print(('PASS ' if cond else 'FAIL ')+name+' '+detail); ok=ok and cond
check('amber drawn 1950-1962 in dump range',runs('Amber \u2022 CRT phosphor')==[[1950,1962]],str(runs('Amber \u2022 CRT phosphor')))
tail=['CRT | tapered rear hood','CRT | shell gasket','CRT | cream housing','CRT | shadow recess','CRT | bevel lip','CRT | screen surround','CRT | face gasket','CRT | glass']
for name in tail:
 r=runs(name); check(f'{name} hidden 1950-1962',r==[[1900,1949]],str(r))
check('interior drawn 1950-1962',runs('B048 | Interior')==[[1950,1962]],str(runs('B048 | Interior')))
for f in (1950,1962):
 im=np.array(Image.open(os.path.join(W,f'u4-amber-fixed-f{f:04d}.png')).convert('RGB')).astype(int)
 h,w,_=im.shape; centre=tuple(im[h//2,w//2])
 mask=(im[:,:,0]>200)&(im[:,:,1]>120)
 ys,xs=np.where(mask)
 print(f'still f{f} size {w}x{h} centre {centre} bright_px {int(mask.sum())} '
       f'x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()} blob_w {xs.max()-xs.min()+1} blob_h {ys.max()-ys.min()+1} '
       f'blob_centre {(xs.min()+xs.max())/2:.1f},{(ys.min()+ys.max())/2:.1f}')
 check(f'still f{f} centre amber',centre[0]>200 and centre[1]>120,str(centre))
 check(f'still f{f} blob centred',abs((xs.min()+xs.max())/2-w/2)<=2 and abs((ys.min()+ys.max())/2-h/2)<=2)
print('CHECK', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
