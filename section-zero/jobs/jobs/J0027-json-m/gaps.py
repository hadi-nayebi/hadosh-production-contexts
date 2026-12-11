import numpy as np, sys
from PIL import Image
from scipy import ndimage
chips={'galleon':[906,309,122,42],'yacht':[952,515,96,42],'runabout':[330,517,148,42],'kayak':[347,361,101,42],'canoe':[488,355,104,42],'coracle':[306,311,119,42],'longship':[558,291,139,41],'trireme':[709,295,123,42],'carrack':[794,257,121,42],'houseboat':[744,573,166,39],'hovercraft':[930,561,160,42],'speedboat':[556,529,164,42]}
def plaques(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(int)
    m=(np.abs(a-np.array([243,241,218])).max(2)<9); m=ndimage.binary_closing(m,iterations=3)
    lab,n=ndimage.label(m); out=[]
    for i,sl in enumerate(ndimage.find_objects(lab),1):
        b=(sl[1].start,sl[1].stop,sl[0].start,sl[0].stop)
        if (lab[sl]==i).sum()>2500 and b[1]-b[0]<600 and b[0]<1000: out.append(b)
    return out
def gap(b,c):
    x0,x1,y0,y1=b; cx0,cy0=c[0],c[1]; cx1,cy1=c[0]+c[2],c[1]+c[3]
    dx=max(cx0-x1,x0-cx1,0); dy=max(cy0-y1,y0-cy1,0)
    if dx==0 and dy==0: return -1
    return round(max(dx,dy) if (dx==0 or dy==0) else (dx*dx+dy*dy)**.5,1)
worst={}; d=sys.argv[1]
for fr in range(5940,7201,6):
    t=fr/30
    if 210.7<t<221.5: continue
    for b in plaques('%s/%05d.png'%(d,fr)):
        name='LH' if b[2]<400 else 'MR'
        for k,c in chips.items():
            if k=='speedboat' and t>235.5: continue
            g=gap(b,c); key=(name,k)
            if key not in worst or g<worst[key][0]: worst[key]=(g,fr,b)
for k,v in sorted(worst.items(),key=lambda kv:kv[1][0])[:7]: print(k,v)
