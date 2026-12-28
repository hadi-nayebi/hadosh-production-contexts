import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
def lum(p):
    a=np.asarray(Image.open(p).convert('RGB'),float)/255; a=np.where(a<=0.04045,a/12.92,((a+0.055)/1.055)**2.4)
    return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
F='/home/claude/q4/wt/studio/04-style/frames/'
for tag,box in [('sf6_0025',(0,200,1920,900)),('sf1_0003',(0,0,1920,500)),('sf2_0112',(0,500,1920,1080)),('sf4_0205',(400,620,1750,860)),('sf3_0120',(0,0,1920,500))]:
    L=lum(F+tag+'.png')[box[1]:box[3],box[0]:box[2]]
    # band-pass: blur sigma 13 minus blur sigma 40 (approx 40-120 px features), relative to local mean
    b1=ndi.gaussian_filter(L,13); b2=ndi.gaussian_filter(L,40)
    rel=(b1-b2)/np.maximum(b2,1e-3)
    print(tag,'mean L %.3f'%L.mean(),'bandpass rel p5..p95 %.3f..%.3f'%tuple(np.percentile(rel,[5,95])),'std %.3f'%rel.std())
