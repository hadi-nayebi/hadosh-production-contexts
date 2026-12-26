"""GG7 review: v4c vs v4. Contrast curve (u4_contrast method), edges, ghost, pops, audio."""
import subprocess, json, sys, hashlib, numpy as np
from scipy.ndimage import uniform_filter, median_filter
V4='unit4-ravi-v2/deliver/Unit-04-Ravi-v4.mp4'; V4C=sys.argv[1] if len(sys.argv)>1 else 'unit4-ravi-v2/deliver/Unit-04-Ravi-v4c.mp4'
W,H=1280,720
def frames(v,f0,f1):
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',v,'-vf',f'select=between(n\\,{f0-1}\\,{f1-1})','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    f=f0
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield f,np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32); f+=1
    p.wait()
def stats(a):
    R,G,B=a[...,0],a[...,1],a[...,2]; c=G-R; r=c-uniform_filter(c,15); m=r>6
    peak=float(np.percentile(r[m],95)) if m.sum()>50 else 0.
    light=float(r[m].sum()) if m.sum() else 0.
    # review-v4 edge: luminance outer 12px minus 41-row running median
    lum=a.mean(2); edges={}
    for name,cols in (('L',lum[:,:12].mean(1)),('R',lum[:,-12:].mean(1)),('T',lum[:12,:].mean(0)),('Bo',lum[-12:,:].mean(0))):
        med=median_filter(cols,41,mode='nearest'); edges[name]=round(float((cols-med).max()),2)
    return round(peak,1),round(light),edges
rows={}
for f,a in frames(V4C,77,1962):
    if f<=620 or f%30==0 or f>=1790: rows[f]=stats(a)
json.dump(rows,open('origin-grid/grammar/gg7/review-v4c.json','w'))
def seg(f0,f1):
    v=[rows[f][0] for f in rows if f0<=f<=f1]; return f"n={len(v)} mean={np.mean(v):.1f} sd={np.std(v):.1f} min={min(v)} max={max(v)}"
print('contrast 176-202',seg(176,202)); print('contrast 182-202',seg(182,202))
print('contrast hold 202-504',seg(202,504)); print('contrast 460-504',seg(460,504))
print('fade 504-560',[(f,rows[f][0],rows[f][1]//1000) for f in range(500,561,4) if f in rows])
print('ghost light k 600/900/1200/1500/1780/1801/1802/1900',[(f,rows[f][1]//1000) for f in (600,900,1200,1500,1780,1801,1802,1900) if f in rows])
mx={e:max((rows[f][2][e],f) for f in rows if f<=560) for e in 'LRTBo'.split() if False}
for e in ('L','R','T','Bo'):
    v,f=max((rows[f][2][e],f) for f in rows if f<=560); print('edge max <=560',e,v,'at',f)
for f in (155,176,184,202,470,491,504,697):
    if f in rows: print('f',f,'peak',rows[f][0],'lightk',rows[f][1]//1000,'edges',rows[f][2])
def ahash(v): return hashlib.sha256(subprocess.run(['ffmpeg','-v','error','-i',v,'-map','0:a','-c','copy','-f','data','-'],stdout=subprocess.PIPE,check=True).stdout).hexdigest()
print('audio identical v4:',ahash(V4)==ahash(V4C))
def probe(v): return json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_packets','-show_entries','stream=nb_read_packets','-of','json',v]))['streams'][0]['nb_read_packets']
print('frames v4c',probe(V4C),'v4',probe(V4))
