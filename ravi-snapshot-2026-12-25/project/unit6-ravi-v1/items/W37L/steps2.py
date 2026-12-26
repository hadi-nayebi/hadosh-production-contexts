import sys, json, subprocess as sp, numpy as np
mv=sys.argv[1]
L={'houseboat':(52,63,(354.6,569.0),(660,559.8)),'cutter':(71,82,(705,550.3),(979.5,569.0)),'house':(1916,1928,(258.3,107.6),(383,107.6))}
def frames(a,b):
    r=sp.run(['ffmpeg','-v','error','-threads','1','-i',mv,'-vf',f'select=between(n\\,{a-1}\\,{b-1})','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,720,1280).astype(float)
yy,xx=np.mgrid[0:720,0:1280]
for k,(a,b,p,q) in L.items():
    F=frames(a,b);p=np.array(p);q=np.array(q);d=q-p;t=np.clip(((xx-p[0])*d[0]+(yy-p[1])*d[1])/(d@d),0,1)
    m=np.hypot(xx-(p[0]+t*d[0]),yy-(p[1]+t*d[1]))<=1.5
    print(k,'union-mask mean step',[round(float(np.abs(F[i+1][m]-F[i][m]).mean()),1) for i in range(len(F)-1)],'max px step',[int(np.abs(F[i+1][m]-F[i][m]).max()) for i in range(len(F)-1)])
