"""Composite the J0069 tags at their boxes onto J0065 after3 frames, then measure with J0065 contrast.py's formula
(WCAG relative luminance; median ink px alpha>0.85 vs median bg px alpha<0.02 inside the box)."""
import json,glob,os,hashlib,numpy as np
from PIL import Image
B=json.load(open('ink_boxes_J0069.json'))
def lum(a):
    a=a/255.0; a=np.where(a<=0.04045,a/12.92,((a+0.055)/1.055)**2.4); return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
os.makedirs('comp',exist_ok=True); res={b['id']:[] for b in B}
for f in sorted(glob.glob('after3/*.png')):
    im=Image.open(f).convert('RGBA')
    for b in B:
        x,y,w,h=b['box']; A=Image.open(b['file']).resize((int(round(w)),int(round(h))),Image.LANCZOS)
        im.alpha_composite(A,(int(round(x)),int(round(y))))
    im.convert('RGB').save('comp/'+os.path.basename(f))
    arr=np.asarray(im.convert('RGB')).astype(float)
    for b in B:
        x,y,w,h=b['box']; A=Image.open(b['file']).resize((int(round(w)),int(round(h))),Image.LANCZOS)
        al=np.asarray(A)[...,3]/255.0; x0,y0=int(round(x)),int(round(y))
        L=lum(arr[y0:y0+al.shape[0],x0:x0+al.shape[1]]); li=np.percentile(L[al>0.85],50); lb=np.median(L[al<0.02])
        res[b['id']].append((os.path.basename(f),round((lb+0.05)/(li+0.05),2)))
for k,v in res.items(): print(k,v)
# glyph heights from alpha (display px): ascender (l/h/b/t) top to baseline, x-height
info={}
for b in B:
    A=Image.open(b['file']); a=np.asarray(A)[...,3]>128
    rows=np.where(a.any(1))[0]
    info[b['id']]=dict(file=b['file'],w=A.width,h=A.height,display_box_film_px=b['box'],
      sha256=hashlib.sha256(open(b['file'],'rb').read()).hexdigest(),cap_px_target=b['cap_target'],
      contrast_min=min(c for _,c in res[b['id']]),contrast_median=float(np.median([c for _,c in res[b['id']]])),
      contrast_frames=dict(res[b['id']]))
json.dump(info,open('contrast_tmp.json','w'),indent=1)
