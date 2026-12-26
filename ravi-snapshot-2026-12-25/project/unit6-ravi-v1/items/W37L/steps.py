# Largest one-frame brightness step on a leader line's first appearance, measured in the DELIVERED movie.
# Metric = Unit 5 W12L 'line_only': mean |luma(f)-luma(f-1)| over pixels within 1.5 px of the line part covered in every frame.
import sys, json, subprocess as sp, numpy as np
mv=sys.argv[1]; out=sys.argv[2]
L={ # name: (first output frame -1, last, (x0,y0),(x1,y1) common part in px)
 'houseboat':(52,66,(470,568.7),(655,560.0)),
 'cutter':(71,85,(710,550.6),(890,568.6)),
 'house':(1916,1930,(260,107.6),(300,107.6)),
}
def frames(a,b):
    r=sp.run(['ffmpeg','-v','error','-threads','1','-i',mv,'-vf',f'select=between(n\\,{a-1}\\,{b-1})','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,720,1280).astype(float)
res={}
for k,(a,b,p,q) in L.items():
    F=frames(a,b); yy,xx=np.mgrid[0:720,0:1280]
    p=np.array(p);q=np.array(q);d=q-p;t=np.clip(((xx-p[0])*d[0]+(yy-p[1])*d[1])/(d@d),0,1)
    dist=np.hypot(xx-(p[0]+t*d[0]),yy-(p[1]+t*d[1])); m=dist<=1.5
    st=[[a+i+1, round(float(np.abs(F[i+1][m]-F[i][m]).mean()),1), round(float(F[i+1][m].mean()),1)] for i in range(len(F)-1)]
    res[k]=dict(mask_px=int(m.sum()),steps=st,max_step=max(s[1] for s in st))
json.dump(res,open(out,'w'),indent=0)
for k,v in res.items(): print(k,v['mask_px'],'max',v['max_step'],[s[1] for s in v['steps']])
